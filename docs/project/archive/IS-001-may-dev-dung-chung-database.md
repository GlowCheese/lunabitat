---
id: IS-001
kind: issue
title: Máy dev và Pi đang dùng chung một database
summary: Web chạy thử trên máy bạn và web thật trên Pi cùng ghi vào database lunabitat, nên bài nộp thử và dữ liệu thử lẫn vào dữ liệu thật.
level: owner
status: resolved
severity: low
area: ops
links: [D-007, D-005]
updated: 2026-11-16
---
Cách tách, chạy trên Pi:

```sh
sudo -u postgres createdb -O lunabitat lunabitat_dev
```

Rồi trên máy bạn sửa `web/.env` thành `…/lunabitat_dev`, chạy `pnpm migrate` và `pnpm user:create <tên>`. Từ đó thử nghiệm (kể cả migration mới) không đụng vào dữ liệu thật trên Pi.

**Đã xử lý** (2026-11-16): bạn tạo `lunabitat_dev` trên Pi và chuyển máy dev sang đó; nộp thử trên web dev không còn hiện trên web thật.
