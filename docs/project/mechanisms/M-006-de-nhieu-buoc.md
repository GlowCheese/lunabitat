---
id: M-006
kind: mechanism
title: Đề nhiều checkpoint
summary: Một đề có thể gồm nhiều checkpoint, làm trong một lượt như bộ slide; đạt checkpoint trước thì checkpoint sau mới mở, mỗi checkpoint có kiểu nộp và cách chấm riêng.
level: owner
status: accepted
area: problems
links: [D-011, D-014, M-005]
updated: 2026-11-26
---
- Trang đề chỉ là tổng quan. "Start an attempt" mở một **lượt làm** (mỗi bài tối đa một lượt đang làm): chuỗi trang có nút trước/sau, thanh tiến trình.
- Mỗi checkpoint có trang yêu cầu (kèm test mẫu), trang nộp, trang kết quả, rồi trang tổng kết khi đạt. Chưa AC thì không qua được; chỉ checkpoint đang làm nhận bài.
- Checkpoint cuối AC thì lượt là AC; "Finish attempt" sớm cho verdict như "Wrong answer on checkpoint 2" hoặc "Unfinished · 1/2".
- Kiểu nộp: **code** (hàm `solve`) hoặc **file dự đoán** (`.npy`). Checkpoint có thể có **ngân sách thời gian cố định** và **cần GPU**: khi đó chỉ desktop chấm (M-005); Pi vẫn cho xem và tải test mẫu.
- Bài một bước vẫn nộp như cũ. Kiểu nộp khác làm khi có đề cần.
