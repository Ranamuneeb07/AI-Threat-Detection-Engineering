"""Check reachable Git objects for common disclosure risks without logging matches."""
from io import BytesIO
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "token": rb"gh[pors]_[a-z0-9]{20,}|github_pat_[a-z0-9_]{15,}|(?:AKIA|ASIA)[A-Z0-9]{16}|"
             rb"xox[baprs]-[a-z0-9-]{18,}|AIza[a-z0-9_-]{35}|Bearer\s+[\w.-]{20,}|eyJ[\w-]{16,}\.",
    "key": rb"-----BEGIN [A-Z ]*PRIVATE KEY|[?&]sig=[a-z0-9%+/]{20,}|"
           rb"""(?:client[_-]?secret|password|api[_-]?key|accountkey|sharedaccesssignature)["']?\s*[:=]\s*["']?[\w+/-]{12,}""",
    "path": rb"[a-z]:\\+Users\\+|file:/{3}|/(?:Users|home)/(?!runner/)[\w.-]+/",
    "contact": rb"[\w.+-]+@(?!(?:[\w.-]+\.)?invalid\b|(?:[\w.-]+\.)?example\.(?:org|net|com)\b|"
               rb"(?:[\w.-]+\.)?noreply\.github\.com\b|github\.com\b)[a-z0-9.-]+\.[a-z]{2,}\b",
}


def git(*args, payload=None):
    return subprocess.check_output(["git", *args], cwd=ROOT, input=payload)


def inspect_text(raw):
    return {label for label, pattern in RULES.items() if re.search(pattern, raw, re.I)}


def inspect_doc(raw):
    hits = set()
    with ZipFile(BytesIO(raw)) as doc:
        if sum(info.file_size for info in doc.infolist()) > 8_000_000:
            return {"document size"}
        for part in doc.namelist():
            if part.startswith(("word/comments", "word/embeddings")) or "vbaProject" in part:
                hits.add("embedded content")
            if part.endswith((".xml", ".rels")):
                data = doc.read(part)
                root = ElementTree.fromstring(data)
                hits.update(inspect_text(data))
                hits.update(inspect_text("".join(root.itertext()).encode()))
                if part == "docProps/core.xml":
                    for item in root:
                        if item.tag.endswith(("}creator", "}lastModifiedBy")) and item.text not in (None, "SOC Engineering"):
                            hits.add("document author")
    return hits


def main():
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise SystemExit("Use a full clone for the history check.")
    ids = git("rev-list", "--objects", "--all", "--no-object-names")
    if not ids:
        raise SystemExit("No Git history found.")
    listing = [line.split() for line in git("cat-file", "--batch-check", payload=ids).splitlines()]
    if sum(int(size) for _, _, size in listing) > 64_000_000:
        raise SystemExit("History exceeds the review budget. Inspect separately.")
    objects = BytesIO(git("cat-file", "--batch", payload=ids))
    failures = docs = 0
    for oid, kind, size in listing:
        if objects.readline().split() != [oid, kind, size]:
            raise SystemExit("Unexpected Git object header.")
        raw = objects.read(int(size))
        if objects.read(1) != b"\n":
            raise SystemExit("Truncated Git object.")
        if kind == b"blob" and raw.startswith(b"PK"):
            docs += 1
            hits = inspect_doc(raw)
        elif kind == b"blob" and b"\0" in raw:
            hits = {"unreviewed binary"}
        elif kind == b"tree":
            # Each filename ends with a NUL and a raw object ID.
            hits = set()
            while raw:
                entry, raw = raw.split(b"\0", 1)
                hits.update(inspect_text(entry))
                raw = raw[len(oid) // 2:]
        else:
            hits = inspect_text(raw)
        if hits:
            failures += 1
            print("Review", oid.decode()[:12], sorted(hits))
    print(f"Scanned {len(listing)} Git objects including {docs} document versions. Flags: {failures}.")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
