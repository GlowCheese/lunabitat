---
id: M-001
kind: mechanism
title: Cách bộ chấm chạy một bài nộp
summary: Bài nộp chạy lần lượt qua các test ẩn, dừng ở test sai đầu tiên; giới hạn thời gian tính theo thời gian của lời giải mẫu trên chính máy đó.
level: owner
status: accepted
area: judge
links: [F-002, D-002, D-006]
updated: 2026-11-14
---
- Bạn viết hàm `solve` bằng Python; mỗi test gọi hàm một lần với dữ liệu ẩn. Chỉ dùng được numpy và thư viện đề cho phép (D-006).
- Kết quả giống Codeforces (AC, WA, TLE, RTE, MLE), kèm test sai đầu tiên và lý do. Mỗi test được so đáp án ngay khi chạy xong.
- **Thời gian**: mỗi test được 5 lần thời gian lời giải mẫu (tối thiểu 0,5 giây), đo trên chính máy chấm, nên Pi5 vẫn công bằng.
- Bài tầng 2 chấm theo tỉ lệ đúng so với đáp án thật (ngưỡng ghi ở mục "Judging" của đề); đáp án thật không lộ ra cho lời giải.
- **Bộ nhớ**: đỉnh RAM thực dùng, mặc định 1 GB.
- Chấm lần lượt từng bài, thư viện tính toán chạy một luồng, để đo không nhiễu.
- Code nằm ở `judge/judge.py`.
