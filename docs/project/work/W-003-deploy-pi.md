---
id: W-003
kind: work
title: Deploy on the Pi5 behind the Cloudflare tunnel
summary: systemd service as the owner's user on port 9293, update script, login rate limit; reached at lunabitat.glowo.io.vn.
level: tech
status: active
links: [D-007, D-002, F-006]
updated: 2026-11-14
---
**Plan**: `deploy/lunabitat.service` (User=glowcheese, HOST=127.0.0.1, PORT=9293, ORIGIN set so CSRF and secure cookies work behind the tunnel, client IP from `cf-connecting-ip`); `deploy/update.sh`; login rate limit; README section with the cloudflared ingress rule.

**Done**: `deploy/lunabitat.service.in`, `deploy/install-service.sh`, `deploy/update.sh`, login throttle (`web/src/lib/server/ratelimit.ts`), README Deploy section. Not run on the Pi yet.

Cloudflare Access JWT check in `web/src/lib/server/cfaccess.ts` (on when `CF_ACCESS_TEAM_DOMAIN` and `CF_ACCESS_AUD` are set), tested with generated keys.

**Next**: owner creates the Access application, fills the two values in the Pi's `web/.env`, follows README Deploy, adds the cloudflared ingress rule.

**Traps**: uv 0.8.17 on the Pi may predate Python 3.14 final: `uv self update`. Node comes from the user's shell, so the unit starts it through a login shell.
