---
id: M-008
kind: mechanism
title: Chấm bài viết bằng AI
summary: Checkpoint kiểu bài viết được Claude Sonnet 5.5 chấm theo rubric công khai, từng tiêu chí có điểm, nhận xét và trích dẫn; Anthropic trước, rồi RouteAPI, rồi OpenRouter; có trần chi tiêu mỗi tháng.
level: owner
status: accepted
area: judge
links: [D-012, M-006, M-007]
updated: 2026-12-10
---

- Checkpoint `text` hỏi một câu trả lời bằng chữ. Trang nộp hiện **rubric**: tiêu chí, điểm, và phần trăm điểm cần để đạt.
- **Claude Sonnet 5.5** (effort high) chấm từng tiêu chí: điểm, nhận xét ngắn, và **trích đúng đoạn** trong bài; trích sai thì trang kết quả cảnh báo. Lời nhắn gửi AI trong bài bị bỏ qua.
- Gọi **Anthropic**, lỗi thì **RouteAPI**, rồi **OpenRouter**. Cả ba lỗi: lỗi chấm, không phải WA.
- **Trần chi tiêu** mỗi tháng (`.env`); chạm trần thì ngừng chấm đến tháng sau.
- Điểm vô lý thì bấm **Grade again**.
- Trước khi đăng đề: bài mẫu tốt và các bài mẫu kém, mỗi bài chấm 3 lần, lần nào cũng đúng kết luận, điểm dao động không quá 1/5.
