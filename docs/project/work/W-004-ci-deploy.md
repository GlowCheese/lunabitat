---
id: W-004
kind: work
title: CI on pull requests and deploys from a self-hosted runner on the Pi
summary: GitHub Actions workflow (web check/build, judge verify, deploy job on the Pi runner), atomic build swap, setup steps in DEPLOY.md.
level: tech
status: blocked
links: [D-008, D-007]
updated: 2026-11-17
---
**Plan**: `.github/workflows/ci.yml` with jobs `web` (pnpm check + build), `judge` (uv sync + verify), `deploy` (runs-on self-hosted `pi5`, only on push to main, after both pass); `update.sh` builds into `build.new` and swaps, so a failed build leaves the running site alone; `install-service.sh` resolves node to its real path (the fnm multishell path does not survive a reboot); sudoers rule for the restart; DEPLOY.md section for the runner and branch protection.

**Done**: workflow, atomic build swap in `update.sh` (`LUNABITAT_BUILD_OUT`), `sudo -n` restart, real node path in `install-service.sh`, DEPLOY.md "Automatic deploys".

**Next**: owner does the one-time setup in DEPLOY.md; first run of the workflow on GitHub; then delete this item.

**Traps**: no network in the cloud session: the workflow is only syntax-checked here; the first real run is on GitHub.
