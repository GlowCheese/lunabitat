---
id: M-004
kind: mechanism
title: Sao lưu dữ liệu sang laptop
summary: Laptop mỗi lần bật và cứ 6 giờ một lần tự kéo bản sao database và ảnh bài nộp từ Pi về; Pi giữ log trong RAM để thẻ nhớ ít bị ghi.
level: owner
status: accepted
area: ops
links: [D-009]
updated: 2026-11-25
---
- Laptop bật lên được 3 phút thì kéo một bản sao, sau đó cứ 6 giờ kéo một lần. Laptop tắt thì không sao lưu; lần bật sau sẽ kéo bù.
- Bản sao gồm toàn bộ database (tài khoản, bài nộp, code đã nộp) và thư mục ảnh của bài nộp. Đề và code của web đã có trên GitHub.
- Laptop giữ 28 bản database gần nhất, khoảng một tuần nếu laptop bật cả ngày.
- Việc sao lưu không ghi gì lên thẻ nhớ của Pi.
- Log hệ thống của Pi nằm trong RAM nên mất khi khởi động lại; đổi lại, thẻ nhớ bớt bị ghi.
- Cách cài và khôi phục: `DEPLOY.md`.
