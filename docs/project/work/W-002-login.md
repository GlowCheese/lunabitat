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
**Owner**: picked F-006 A (accounts from a CLI, every page behind login); database `lunabitat` created, `DATABASE_URL` in `web/.env`, connection works.

**Plan**: SQL migrations (`users`, `sessions`, `submissions`) + runner; `hooks.server.ts` resolves the session; `/login`, logout; a CLI to create users; submissions read and written through the DB; route guards per the F-006 option.

**Done**: migrations + `pnpm migrate`; `pnpm user:create`; session hook (every page behind login), `/login`, logout; submissions in PostgreSQL per user; README. Syntax-checked and scrypt tested here; never run against PostgreSQL.

**Waits for**: owner runs `pnpm install && pnpm migrate && pnpm user:create <name>`, `pnpm check`, and tries login, submit, logout.

**Traps**: no PostgreSQL or npm access in the cloud session; the owner runs migrations and tests.
