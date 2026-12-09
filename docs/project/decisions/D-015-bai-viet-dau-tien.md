---
id: D-015
kind: decision
title: Bài viết đầu tiên chấm bằng AI nằm ở đâu
summary: Chấm bằng AI (D-012) đã chạy được; cần chọn checkpoint bài viết thật đầu tiên, vì mỗi kiểu nộp chỉ đưa vào kho khi có đề cần đến (D-011).
level: owner
status: accepted
area: problems
links: [D-012, D-011, I-001, M-008]
updated: 2026-12-10
---
**Problem**: Kiểu nộp "bài viết" và bộ chấm AI đã xong và thử được với mô hình giả. Chưa đề nào dùng nó. Cần chọn chỗ đầu tiên để soạn, rồi thử với key thật.

**Story**: hiểu vì sao người ta thiết kế như vậy; nộp là biết đạt hay chưa, kể cả với câu hỏi "vì sao".

**Options**:
- A. Thêm một checkpoint "vì sao" vào cuối **một** bài tầng 3 có sẵn (ví dụ `unet-segmentation`: vì sao skip connection giữ được dây mảnh). Tính vào AC của lượt làm như checkpoint khác. Nhỏ, thử được chất lượng chấm ngay; nếu ổn thì thêm cho các bài khác.
- B. Một bài mới chuyên **phân tích lỗi**: bạn xem các ảnh model đoán sai rồi viết nhận xét. Hay hơn nhưng phải qua bước đề xuất ý tưởng và soạn đề.
- C. Câu hỏi "vì sao" **không tính vào AC** (theo I-001), hiện sau khi đạt bài. Không ảnh hưởng tiến độ, nhưng dễ bị bỏ qua.

**Recommendation**: A, với `unet-segmentation`. Rẻ nhất để kiểm AI chấm có đáng tin không trước khi dùng rộng. Bài này cũng có sẵn câu hỏi "vì sao" rõ ràng.

**Owner chọn**: A (2026-12-10).
