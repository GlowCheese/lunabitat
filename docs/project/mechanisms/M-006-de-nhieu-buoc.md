---
id: M-006
kind: mechanism
title: Đề nhiều checkpoint
summary: Một đề có thể gồm nhiều checkpoint, làm trong một lượt như bộ slide; đạt checkpoint trước thì checkpoint sau mới mở, mỗi checkpoint có kiểu nộp và cách chấm riêng.
level: owner
status: accepted
area: problems
links: [D-011, D-014, M-005]
updated: 2026-12-10
---
- Trang đề chỉ là tổng quan. "Start an attempt" mở một **lượt làm** (mỗi bài tối đa một lượt đang làm): chuỗi trang có thanh tiến trình.
- Mỗi checkpoint có trang yêu cầu (kèm test mẫu), trang nộp, trang kết quả, rồi trang tổng kết khi đạt. Chưa AC thì không qua được.
- Checkpoint cuối AC thì lượt là AC; "Finish attempt" sớm cho verdict như "Wrong answer on checkpoint 2" hoặc "Unfinished · 1/2".
- Kiểu nộp: **code** (hàm `solve`), **file dự đoán** (`.npy`), **bài viết** chấm bằng AI (M-008), hoặc **điền số, vector, ma trận** vào ô (D-018). Bài có biến thể (F-011): mỗi lượt làm nhận một biến thể chưa làm. Checkpoint có thể có **ngân sách thời gian cố định** và **cần GPU**: khi đó chỉ desktop chấm (M-005).
- Bài một bước vẫn nộp như cũ.
