---
id: D-018
kind: decision
title: Kiểu nộp mới cho toán và tín hiệu; trang nào cũng nêu mục tiêu và ngưỡng
summary: Toán và tín hiệu cần nộp số, biểu thức, ma trận, và cần trang có dữ liệu tương tác hoặc dữ kiện nối từ trang trước; đề xuất thêm dần theo cách của D-011, kèm luật trang nào cũng nêu rõ mục tiêu và ngưỡng đạt.
level: owner
status: accepted
area: judge
links: [D-011, D-012, M-006, F-009]
updated: 2026-12-10
---
**Problem**: Kiểu nộp hiện có: code, file dự đoán, bài viết (D-011, D-012). Bài toán thường cần nộp số, biểu thức, ma trận. Bạn cũng muốn trang sinh và vẽ dữ liệu tương tác, trang sau dùng kết quả trang trước. Càng linh hoạt càng dễ lạc.

**Story**: "nộp là biết đạt hay chưa"; bài thực tế.

**Options**:
- A. **Thêm dần, mỗi kiểu khi có đề cần (như D-011).** Kiểu mới: số (có sai số cho phép); biểu thức (máy kiểm tương đương, hiện công thức khi gõ); ma trận, vector; chọn đáp án (cho câu khái niệm). Chứng minh, giải thích: bài viết chấm AI đã có. Tương tác dùng bộ widget cố định: đồ thị có thanh trượt, rút mẫu trong ngân sách, xem tín hiệu, xem ảnh. Trang nối sinh từ kết quả trang trước của bạn. Luật: trang nào cũng nêu mục tiêu, nộp gì, ngưỡng đạt; verify từ chối trang thiếu; kết quả chỉ ra phần nào sai.
- B. **Mỗi đề tự viết giao diện.** Linh hoạt nhất, nhưng đề nào cũng là app nhỏ phải soát, giao diện lộn xộn.
- C. **Chỉ code và bài viết**, toán làm qua numpy. Không tốn gì, nhưng giải tích, xác suất thành bài lập trình, mất suy luận trên giấy.

**Recommendation**: A. Mỗi kiểu nhỏ, dùng lại được; widget cố định giữ giao diện quen tay; luật mục tiêu và ngưỡng giữ phản hồi rõ dù bài đa dạng.

**Owner chọn**: A (2026-12-10).
