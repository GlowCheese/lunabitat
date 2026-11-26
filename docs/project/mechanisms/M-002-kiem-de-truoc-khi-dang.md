---
id: M-002
kind: mechanism
title: Đề được kiểm trước khi vào kho
summary: Một đề chỉ được đăng khi lời giải mẫu AC, và các lời giải sai cố ý trong thư mục wrong/ nhận đúng kết quả sai đã định.
level: owner
status: accepted
area: problems
links: [F-003]
updated: 2026-11-26
---
- Mỗi đề kèm lời giải mẫu và vài lời giải sai cố ý, đặt tên theo lỗi mong đợi: quên kẹp phần giao (WA), dùng vòng lặp Python (TLE), lật kernel (WA)…
- Lệnh kiểm đề chạy tất cả; đề chỉ đạt khi lời giải mẫu AC và mỗi lời giải sai bị bắt đúng lỗi. Cách này đảm bảo test thật sự bắt được những sai lầm hay gặp, không chỉ "chạy được".
- Lệnh kiểm đề cũng đòi mỗi đề khai báo kỹ năng và câu tóm tắt (M-007).
- Code nằm ở `judge/judge.py` (lệnh `verify`).
