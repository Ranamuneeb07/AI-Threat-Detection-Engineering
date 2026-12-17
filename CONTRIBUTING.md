# Contributing a detection change

Open a pull request with the behavior, owner, ATT&CK rationale, supporting primary source and expected impact on analyst workload. Explain any change to field types, timing, exclusions, entity assignments or license requirements. Keep examples synthetic.

1. Update the native query, applicable Sentinel template, README and validation plan together.
2. Add or revise a positive, a normal negative and a boundary case. Review the expected values separately from the implementation. Keep the machine-readable files synchronized.
3. Rebuild with `python -B tools/replay.py`. Review the diff, update the offline model where needed and run `python -B tools/check.py`. Recheck D08 for shared D07 changes.
4. Run the applicable replay and native preflight in an authorized lab. State exactly which environments were checked, the counts and any blocked steps. Do not commit exported results.
5. Have a second reviewer check permissions, false-positive cost and rollback. Use the [private reporting process](SECURITY.md) for security issues.

Before public release verify sharing rights and the chosen license, enable private reporting, review dependencies and run a secret scan of all staged files and history. Publish only blank scorecards and synthetic evidence.
