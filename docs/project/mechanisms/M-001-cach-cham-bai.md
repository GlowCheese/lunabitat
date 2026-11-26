---
id: M-001
kind: mechanism
title: Cách bộ chấm chạy một bài nộp
summary: Bài nộp chạy lần lượt qua các test, dừng ở test sai đầu tiên (bài có điểm thì chạy hết); giới hạn thời gian tính theo thời gian của lời giải mẫu trên chính máy đó.
level: owner
status: accepted
area: judge
links: [F-002, D-010, D-006, F-007, F-008, F-009]
updated: 2026-11-26
---
- Bạn viết hàm `solve` bằng Python; mỗi test gọi hàm một lần với dữ liệu ẩn. Chỉ dùng được numpy và thư viện đề cho phép (D-006).
- Kết quả như Codeforces (AC, WA, TLE, RTE, MLE), kèm test sai đầu tiên và lý do.
- **Thời gian**: mỗi test được 5 lần thời gian lời giải mẫu (tối thiểu 0,5 giây), đo trên chính máy chấm, nên Pi5 vẫn công bằng.
- Bài tầng 2 chấm theo tỉ lệ đúng so với đáp án thật, không lộ cho lời giải. Có **điểm**: chạy hết test, báo số mục đúng; AC khi mọi test đạt ngưỡng (F-009).
- **Test mẫu** hiện trên đề bằng ảnh, tải được `.npz` (F-007); sau khi nộp chỉ test mẫu được vẽ, test ẩn không hiện (F-008). Vẽ bằng `judge/visual.py`.
- **Bộ nhớ**: đỉnh RAM thực dùng, mặc định 1 GB.
- Mỗi máy chấm lần lượt từng bài, thư viện tính toán chạy một luồng, để đo không nhiễu. Bài được chấm ở máy nào: M-005.
- Code nằm ở `judge/judge.py`.
