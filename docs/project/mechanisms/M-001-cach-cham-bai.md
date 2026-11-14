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
- Bạn viết hàm `solve` bằng Python; mỗi test gọi hàm một lần với dữ liệu ẩn.
- Kết quả giống Codeforces (AC, WA, TLE, RTE, MLE), kèm test sai đầu tiên và lý do. Mỗi test được so đáp án ngay khi chạy xong.
- **Giới hạn thời gian** mỗi test là `tl_factor` lần thời gian lời giải mẫu (mặc định 5 lần, tối thiểu 0,5 giây), đo trên chính máy chấm, nên chấm trên Pi5 vẫn công bằng. Viết vòng lặp Python thay cho numpy sẽ bị TLE.
- Bài tầng 2 chấm theo tỉ lệ đúng so với đáp án thật (ngưỡng ghi ở mục "Judging" của đề); đáp án thật không lộ ra cho lời giải.
- Mỗi lúc chỉ chấm một bài, để các lần đo thời gian không ảnh hưởng nhau.
- Code nằm ở `judge/judge.py`.
