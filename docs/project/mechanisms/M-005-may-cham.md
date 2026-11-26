---
id: M-005
kind: mechanism
title: Máy nào chấm bài nộp
summary: Máy nào đang bật thì tự nhận bài đang chờ mà nó chạy được; desktop trước, Pi5 chờ 5 giây rồi mới nhận; bài cần GPU chờ desktop; mỗi bài chỉ một máy chấm.
level: owner
status: accepted
area: compute
links: [D-010, M-001]
updated: 2026-11-26
---
- Bài nộp vào hàng chờ. Máy nào đang bật và chạy được bài đó thì nhận ngay,, vì database báo ngay cho các máy (và mỗi máy tự xem lại 30 giây một lần).
- Pi5 chấm được bài thường nhưng đợi 5 giây cho desktop nhận trước. Đề có `needs: [gpu]` chỉ máy có GPU nhận; trang bài nộp ghi "Waiting for a machine with: gpu" khi chưa có máy đó.
- Lúc desktop đang bận việc của bạn, nó chỉ nhận bài cần GPU, để thời gian đo không bị chậm oan.
- Một bài chỉ thuộc về một máy. Máy tắt giữa chừng thì sau khoảng một phút bài về hàng chờ; máy tắt đúng cách thì trả bài ngay.
- Máy chỉ chấm khi chạy cùng phiên bản với Pi, và tự cập nhật khi Pi deploy.
- Trang bài nộp ghi máy đã chấm; cài máy: `DEPLOY.md`.
