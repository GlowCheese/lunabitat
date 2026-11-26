---
id: M-006
kind: mechanism
title: Đề nhiều checkpoint
summary: Một đề có thể gồm nhiều checkpoint; đạt checkpoint trước thì checkpoint sau mới hiện, mỗi checkpoint có kiểu nộp và cách chấm riêng.
level: owner
status: accepted
area: problems
links: [D-011, M-005]
updated: 2026-11-26
---
- Trang đề hiện phần giới thiệu, rồi lần lượt từng checkpoint. Checkpoint chưa tới chỉ hiện tên; nộp AC thì checkpoint sau mở ra, kèm đề và dữ liệu mới.
- Hai kiểu nộp đã có: **code** (hàm `solve`, chấm như mọi bài) và **file dự đoán** (tải input của tập test về, tự chạy ở đâu cũng được, nộp file `.npy`).
- Checkpoint có thể có **ngân sách thời gian cố định** (ví dụ 120 giây để train) thay cho giới hạn theo lời giải mẫu, và có thể **cần GPU**: khi đó chỉ desktop chấm (M-005) và kiểm đề đó; trên Pi vẫn xem và tải được test mẫu.
- Đề giải xong khi mọi checkpoint đều AC. Các bài một bước hiện có vẫn như cũ.
- Các kiểu nộp khác (model, notebook, tương tác, bài viết chấm bằng AI) làm khi có đề cần đến.
