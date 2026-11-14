---
id: IS-001
kind: issue
title: Máy dev và Pi đang dùng chung một database
summary: Web chạy thử trên máy bạn và web thật trên Pi cùng ghi vào database lunabitat, nên bài nộp thử và dữ liệu thử lẫn vào dữ liệu thật.
level: owner
status: open
severity: low
area: ops
links: [D-007, D-005]
asks: Tạo database lunabitat_dev cho máy dev rồi đổi DATABASE_URL ở máy bạn, hoặc báo là chấp nhận dùng chung.
updated: 2026-11-14
---
Cách tách, chạy trên Pi:

```sh
sudo -u postgres createdb -O lunabitat lunabitat_dev
```

Rồi trên máy bạn sửa `web/.env` thành `…/lunabitat_dev`, chạy `pnpm migrate` và `pnpm user:create <tên>`. Từ đó thử nghiệm (kể cả migration mới) không đụng vào dữ liệu thật trên Pi.
