---
id: D-019
kind: decision
title: Thứ tự làm v3, mở đầu bằng một lộ trình đại số tuyến tính
summary: Các phần của v3 (bản đồ kỹ năng, biến thể, kiểu nộp, lộ trình, trí nhớ, tương tác) dựa vào nhau; đề xuất cho một lộ trình thử nghiệm chạy trọn vòng trước, rồi mới mở rộng sang môn khác.
level: owner
status: accepted
links: [D-016, F-010, F-011, D-017, D-018]
updated: 2026-12-10
---
**Problem**: Các phần v3 dựa vào nhau: ôn tập và bài chốt cần biến thể; lộ trình cần bản đồ kỹ năng; môn mới cần kiểu nộp mới. Sai thứ tự thì có tính năng mà không có bài, hoặc ngược lại.

**Story**: có "ngày nào cũng luyện mà không phải nghĩ hôm nay làm gì" sớm nhất.

**Options**:
- A. **Một lộ trình thử chạy trọn vòng, rồi mới mở rộng.** (1) Bản đồ kỹ năng; kiểu nộp số, biểu thức, ma trận; biến thể; vài khối đầu của **đại số tuyến tính** (CV dùng nhiều nhất: biến đổi hình học, homography, SVD, PCA, bình phương tối thiểu). (2) Trang lộ trình, bài chốt; đủ khối đại số tuyến tính; lộ trình CV từ 60 bài có sẵn. (3) Trí nhớ kỹ năng, trang Hôm nay. (4) Widget, trang nối; lộ trình tín hiệu và hệ thống. (5) Đợt đề giải tích, ML, xác suất thống kê.
- B. **Làm hết phần nền trên kho CV trước**, môn mới sau. Nền chạy sớm, nhưng đến cuối mới biết có hợp với toán không.
- C. **Soạn nhiều bài toán trước** bằng kiểu nộp có sẵn. Có bài sớm, nhưng phải sửa khi có biến thể.

**Recommendation**: A, mở đầu bằng đại số tuyến tính. Vòng đầu thử cả nền lẫn kiểu bài mới trên một môn nhỏ, lỗi thiết kế lộ ra sớm khi sửa còn rẻ. v2 vẫn chạy song song.

**Owner chọn**: A (2026-12-10).
