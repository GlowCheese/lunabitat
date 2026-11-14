---
id: M-001
kind: mechanism
title: Cách bộ chấm chạy một bài nộp
summary: Bài nộp chạy lần lượt qua các test ẩn, dừng ở test sai đầu tiên; giới hạn thời gian tính theo thời gian của lời giải mẫu trên chính máy đó.
level: owner
status: accepted
area: judge
links: [F-002, D-002]
updated: 2026-11-14
---
- Bạn viết hàm `solve` bằng Python và numpy; mỗi test gọi hàm một lần với dữ liệu ẩn.
- Kết quả giống Codeforces: Accepted, Wrong answer, Time limit exceeded, Runtime error, Memory limit exceeded, kèm số test sai đầu tiên và lý do (sai ở phần tử nào, lệch bao nhiêu, hay traceback).
- **Giới hạn thời gian** mỗi test là `tl_factor` lần thời gian của lời giải mẫu (mặc định 5 lần, tối thiểu 0,5 giây), đo trên chính máy chấm. Nhờ vậy chấm trên Pi5 vẫn công bằng mà không phải chỉnh tay; lời giải vòng lặp Python thay cho numpy sẽ bị TLE.
- Mỗi lúc chỉ chấm một bài, để các lần đo thời gian không ảnh hưởng nhau.
- Code nằm ở `judge/judge.py`.
