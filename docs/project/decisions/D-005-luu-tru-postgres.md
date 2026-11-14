---
id: D-005
kind: decision
title: Store users, sessions and submissions in PostgreSQL
summary: The PostgreSQL server already on the Pi holds users, login sessions and submissions; passwords are hashed with scrypt; sessions are random tokens in an httpOnly cookie.
level: tech
status: accepted
area: web
links: [F-006, D-002]
updated: 2026-11-14
---
- Submissions move from `data/submissions/` files to the database, since each now belongs to a user and the list needs per-user queries. Existing file submissions are test data and are not migrated. The submitted code stays in the database too (small, ≤ 256 KB each).
- Passwords: Node's built-in `crypto.scrypt` with a per-user salt, so no native package to build on the Pi.
- Sessions: 32 random bytes in a cookie; only their SHA-256 is stored, so a leaked table gives no usable session. The cookie is `secure` only when the request is HTTPS, because the Pi serves plain HTTP on the LAN.
- Client: the `postgres` npm package; schema changes are plain SQL files applied in order by a small script.
- Connection string in `web/.env` as `DATABASE_URL`, filled by the owner.
