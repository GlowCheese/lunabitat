---
id: M-005
kind: mechanism
title: Máy nào chấm bài nộp
summary: Máy nào đang bật thì tự nhận bài đang chờ mà nó chạy được; bài thường laptop nhận trước, desktop sau 2 giây, Pi5 sau 5 giây; bài cần GPU desktop nhận ngay; mỗi bài chỉ một máy chấm.
level: owner
status: accepted
area: compute
links: [D-010, M-001]
updated: 2026-11-26
---
- Bài nộp vào hàng chờ. Máy nào đang bật và chạy được bài đó thì nhận ngay,, vì database báo ngay cho các máy (và mỗi máy tự xem lại 30 giây một lần).
- Bài thường: laptop nhận ngay, desktop đợi 2 giây, Pi5 đợi 5 giây (máy nào tắt thì máy sau nhận). Bài cần GPU: desktop nhận ngay. Đề có `needs: [gpu]` chỉ máy có GPU nhận; trang bài nộp ghi "Waiting for a machine with: gpu" khi chưa có máy đó.
- Lúc desktop đang bận việc của bạn, nó chỉ nhận bài cần GPU, để thời gian đo không bị chậm oan.
- Một bài chỉ thuộc về một máy. Máy tắt giữa chừng thì sau khoảng một phút bài về hàng chờ; máy tắt đúng cách thì trả bài ngay.
- Máy chỉ chấm khi chạy cùng phiên bản với Pi, và tự cập nhật khi Pi deploy.
- Trang bài nộp ghi máy đã chấm; cài máy: `DEPLOY.md`.
