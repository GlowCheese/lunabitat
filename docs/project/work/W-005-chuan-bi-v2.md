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
**Next (D-009 A, can start now)**: journald volatile on the Pi; a backup puller on the laptop (systemd timer + on boot: `pg_dump` over LAN and rsync of `data/`), keeping N copies; DEPLOY.md section. Needs sudo on both machines: prepare scripts, owner runs them.
**After picks**: worker protocol (LISTEN/NOTIFY, atomic claim with lease + fencing token, heartbeat, capabilities, per-machine token in `.env`); `needs:` frontmatter; worker setup for desktop/laptop; stage-based problem format; first tier-3 problems with PyTorch (cu13 wheels for sm_120).
**Traps**: the 5060 Ti needs PyTorch built for Blackwell; the laptop GPU (Maxwell) gets no PyTorch past 2.14, so the laptop is CPU-only; training is nondeterministic, so thresholds need seed runs; AI grading needs a spend cap.
