---
id: D-012
kind: decision
title: Dùng AI chấm phần không chấm được bằng logic
summary: Phần bài không có đáp án cứng (bài viết, phân tích lỗi, thiết kế) được chấm bằng mô hình AI qua OpenRouter theo rubric công khai, có kiểm chứng trước khi đăng đề.
level: owner
status: accepted
area: judge
links: [D-011, I-004, F-009]
updated: 2026-12-10
---
**Problem**: Một số checkpoint không có đáp án cứng, ví dụ giải thích vì sao model sai, chọn kiến trúc, viết báo cáo. AI chấm được, nhưng điểm có thể dao động giữa các lần chấm, tốn phí API, và dễ chấm sai mà không ai biết.

**Story**: nộp là biết; điểm của mình phải hợp lý và kiểm chứng được (như khi bạn chọn F-009).

**Options**:
- A. Chỉ dùng AI cho phần không chấm được bằng logic. Mỗi phần có rubric công khai trên đề. AI chấm từng tiêu chí, kèm nhận xét và trích đúng đoạn trong bài của bạn. Trước khi đăng đề, bộ kiểm đề chấm thử bài mẫu tốt và bài mẫu kém vài lần: AI phải phân biệt được hai loại, và điểm dao động ít. Bạn bấm "chấm lại" được; key nằm trong `.env`, có giới hạn chi tiêu.
- B. Dùng AI tự do ở mọi chỗ AI giúp được, không cần kiểm chứng. Nhanh, nhưng điểm khó tin.
- C. Không dùng AI; phần mở thì bạn tự chấm. Chắc chắn, nhưng mất phản hồi tức thì.

**Recommendation**: A. Giữ được cảm giác "nộp là biết" cho bài mở, và vẫn kiểm chứng được như các bài khác.

**Owner chọn**: A (2026-11-26), thêm: gọi AI qua RouteAPI là mặc định; khi request lỗi (hết hạn mức, quá tải, hết thời gian chờ) thì chuyển sang OpenRouter. Key của cả hai nằm trong `.env`, bạn tự điền.
Bổ sung 2026-12-10: chọn người chấm trên trang nộp: Sonnet 5.5 (Anthropic → RouteAPI → OpenRouter) hoặc Gemini 4 Hydrogen (RouteAPI → OpenRouter), effort high.
