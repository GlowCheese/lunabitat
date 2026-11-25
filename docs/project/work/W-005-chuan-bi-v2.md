---
id: W-005
kind: work
title: Prepare v2 (tiers 3–4)
summary: Owner wants to start v2; proposals for storage without SSD, judging machines, tier-3 grading are waiting.
level: tech
status: blocked
links: [v2, D-009, D-010, D-011]
updated: 2026-11-25
---
**Waiting for**: owner picks on D-009, D-010, D-011; release of v1 (only the owner) and where F-005 goes (build in v1, move to v2, defer).
**Planned after picks**: worker protocol (pull from Postgres on the Pi over LAN, capabilities, heartbeat, per-machine token in `.env`); `needs:` frontmatter; worker setup script and systemd unit for desktop/laptop; backups pulled by the laptop; first tier-3 problems with PyTorch (cu13 wheels for sm_120). Then tier 4: I-004 and F-004 turn into proposals (who labels photos, open grading).
**Traps**: the 5060 Ti needs PyTorch built for Blackwell; the laptop GPU (Maxwell) gets no PyTorch support past 2.14, so treat the laptop as CPU-only; training is nondeterministic, so thresholds need seed runs.
