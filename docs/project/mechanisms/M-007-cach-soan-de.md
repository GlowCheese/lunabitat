---
id: M-007
kind: mechanism
title: Cách Claude soạn một đề mới
summary: Claude xem lộ trình và bản đồ độ phủ để chọn chỗ trống, giao một agent soạn đề, một agent khác soát trùng và lộ đáp án, rồi mới đưa đề vào kho.
level: owner
status: accepted
area: problems
links: [D-013, F-003, M-002]
updated: 2026-12-10
---
- Mỗi đề khai báo các kỹ năng nó luyện (theo một danh sách thống nhất trong lộ trình) và một câu tóm tắt. Đề thiếu hai thứ này thì không qua bước kiểm đề.
- Từ đó sinh ra **mục lục** (mỗi đề một dòng) và **bản đồ độ phủ** (mỗi kỹ năng bao nhiêu bài, ở tầng và độ khó nào, kỹ năng nào chưa có bài).
- Một agent Fable đề xuất ý tưởng theo version đang làm và chỗ trống; Claude xem lại, báo bạn; bạn chọn mới soạn.
- Agent soạn viết đề, test, lời giải mẫu và lời giải sai cố ý, rồi chạy kiểm đề (M-002).
- Agent soát đọc với con mắt mới: trùng đề cũ, lộ đáp án, đề nói một đằng code làm một nẻo, test sót lỗi hay gặp.
- Quy trình chi tiết: `problems/AUTHORING.md`; lộ trình: `problems/SYLLABUS.md` và `problems/syllabus/`.
