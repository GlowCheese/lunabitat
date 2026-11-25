---
id: W-005
kind: work
title: Prepare v2 (tiers 3–4)
summary: v2 started; D-009 accepted, D-010 accepted; D-011/D-012 wait for the owner.
level: tech
status: blocked
links: [v2, D-009, D-010, D-011, D-012]
updated: 2026-11-25
---
**Waiting for**: owner picks on D-011, D-012 (D-010 A accepted 2026-11-25).

**Done**: v1 released, v2 active, F-005 deferred, F-007/8/9 shipped (deployed 2026-11-24); D-009 A accepted.

**D-009 A**: scripts done (`deploy/pi-quiet-logs.sh`, `deploy/backup/`, DEPLOY.md, M-004); the owner runs them (sudo).

**Next**: D-010 worker, after the D-011 pick (a job may be one checkpoint of a multi-step problem, so the job format depends on it). Design notes: workers connect to Postgres on the Pi over LAN (pg_hba entry per machine, owner adds), LISTEN/NOTIFY instead of polling, claim = one UPDATE … SKIP LOCKED setting worker + lease + attempt token, heartbeat extends the lease, results accepted only with the current token; pictures go into a table instead of `data/` so any machine can write them and pg_dump backs them up; sample drawing (`judge.py samples`) also moves to workers so the Pi stops caching 1.8 GB of tests on the card. Test against a local Postgres before merging: merging deploys.

**After picks**: worker protocol (LISTEN/NOTIFY, atomic claim with lease + fencing token, heartbeat, capabilities, per-machine token in `.env`); `needs:` frontmatter; worker setup for desktop/laptop; stage-based problem format; first tier-3 problems with PyTorch (cu13 wheels for sm_120).

**Traps**: the 5060 Ti needs PyTorch built for Blackwell; the laptop GPU (Maxwell) gets no PyTorch past 2.14, so the laptop is CPU-only; training is nondeterministic, so thresholds need seed runs; AI grading needs a spend cap.
