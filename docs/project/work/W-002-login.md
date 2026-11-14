---
id: W-002
kind: work
title: Basic login with PostgreSQL
summary: Accounts, sessions and DB-backed submissions per F-006 and D-005.
level: tech
status: blocked
links: [F-006, D-005]
updated: 2026-11-14
---
**Waits for**: the owner's pick in F-006, and `DATABASE_URL` in `web/.env` (database `lunabitat` created on the Pi).

**Plan**: SQL migrations (`users`, `sessions`, `submissions`) + runner; `hooks.server.ts` resolves the session; `/login`, logout; a CLI to create users; submissions read and written through the DB; route guards per the F-006 option.

**Done**: —

**Traps**: no PostgreSQL or npm access in the cloud session; the owner runs migrations and tests.
