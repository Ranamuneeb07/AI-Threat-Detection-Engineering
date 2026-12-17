# Reviewing a change

Describe the observed behavior, the gap it addresses and the primary source for any new telemetry field. Use synthetic evidence only. Report confidential issues through [SECURITY.md](SECURITY.md).

1. Add a failing input and an independently reasoned expected value. Include an ordinary negative and a boundary. Update the separate Python model only when the intended behavior changes.
2. Change the native query and matching preview rule together. Review D07 and D08 together. Update the package README, validation notes and catalog.
3. Rebuild with `python -B tools/replay.py`. Inspect the resulting KQL and compare any new Python output with the reviewed expectation. Regenerate the offline snapshot only after that comparison.

```sh
python -B -c "import sys; sys.path.insert(0,'tools'); import check; (check.DOCS/'offline-results.csv').write_text(check.compare_models(),encoding='utf-8',newline=chr(10))"
python -B tools/check.py
```

4. Run the [binding and lab checks](docs/implementation.md). Include affected IDs, changes in counts, analyst cost, deployment impact and rollback. Record untested or blocked checks explicitly. Keep exported results out of Git.
