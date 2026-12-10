---
id: M-008
kind: mechanism
title: Chấm bài viết bằng AI
summary: Checkpoint kiểu bài viết được AI chấm theo rubric công khai (chọn Claude Sonnet 5.5 hoặc Gemini 4 Hydrogen), từng tiêu chí có điểm, nhận xét và trích dẫn; có trần chi tiêu mỗi tháng.
level: owner
status: accepted
area: judge
links: [D-012, M-006, M-007]
updated: 2026-12-10
---

- Checkpoint `text` hỏi một câu trả lời bằng chữ. Trang nộp hiện **rubric**: tiêu chí, điểm, và phần trăm điểm cần để đạt.
- AI chấm từng tiêu chí: điểm, nhận xét ngắn, và **trích đúng đoạn** trong bài; trích sai thì trang kết quả cảnh báo. Lời nhắn gửi AI trong bài bị bỏ qua.
- Người chấm chọn trong `.env`: **Sonnet 5.5** (Anthropic → RouteAPI → OpenRouter) hoặc **Gemini 4 Hydrogen** (RouteAPI → OpenRouter); effort mỗi model đặt riêng. Trang kết quả ghi model đã chấm. Tất cả lỗi: lỗi chấm, không phải WA.
- **Trần chi tiêu** mỗi tháng (`.env`); chạm trần thì ngừng chấm đến tháng sau.
- Điểm vô lý thì bấm **Grade again**.
- Trước khi đăng đề: bài mẫu tốt và các bài mẫu kém, mỗi bài chấm 3 lần, lần nào cũng đúng kết luận, điểm dao động không quá 1/5.
