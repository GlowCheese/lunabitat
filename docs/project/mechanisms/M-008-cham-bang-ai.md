---
id: M-008
kind: mechanism
title: Chấm bài viết bằng AI
summary: Checkpoint kiểu bài viết được một mô hình AI chấm theo rubric công khai, từng tiêu chí có điểm, nhận xét và trích dẫn; RouteAPI trước, OpenRouter khi lỗi, có trần chi tiêu mỗi tháng.
level: owner
status: proposed
area: judge
links: [D-012, M-006, M-007]
updated: 2026-12-09
---
- Checkpoint `text` hỏi một câu trả lời bằng chữ (vì sao một thiết kế hợp lý, một lỗi cho thấy gì). Trang nộp hiện **rubric**: các tiêu chí, điểm mỗi tiêu chí, và phần trăm điểm cần để đạt.
- AI chấm từng tiêu chí: điểm, một hai câu nhận xét, và **trích đúng đoạn** trong bài của bạn. Đoạn trích không có trong bài thì trang kết quả cảnh báo. Lời nhắn gửi AI trong bài bị bỏ qua.
- Gọi **RouteAPI** trước; lỗi (hết hạn mức, quá tải, hết thời gian chờ) thì sang **OpenRouter**. Cả hai lỗi: kết quả là lỗi chấm, không phải WA.
- **Trần chi tiêu** mỗi tháng (`.env`): chạm trần thì máy ngừng chấm đến tháng sau.
- Thấy điểm vô lý thì bấm **Grade again** để chấm lại đúng bài đó.
- Trước khi đăng đề, bộ kiểm đề chấm bài mẫu tốt và các bài mẫu kém, mỗi bài 3 lần: lần nào cũng phải đúng kết luận, điểm dao động không quá 1/5.
