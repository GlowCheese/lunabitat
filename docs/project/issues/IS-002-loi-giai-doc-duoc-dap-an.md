---
id: IS-002
kind: issue
title: A solution can read the hidden test data
summary: Solutions run as the judge's own user, so one could open the cached hidden answers instead of computing them; harmless while the owner is the only user.
level: tech
status: open
area: judge
severity: low
updated: 2026-11-26
---
Found by the reviewer of `linear-to-cnn`. The runner (`judge/runner.py`) executes a solution as the same Unix user as the judge, with the problem's cache readable. A solution can therefore open `.cache/judge/<key>/<fingerprint>/<i>.hidden.npz` (or `*.expected.npy`) and return the answer without solving anything. Isolation today covers libraries (D-006) and limits, not files.

It only matters once someone other than the owner submits (STORY.md: not a public platform at this stage). A fix then: run solutions as a separate user, or in a mount namespace that sees only the test inputs.
