---
id: D-016
kind: decision
title: Mở rộng sang toán, ML và tín hiệu, với CV là đích
summary: Lunabitat luyện thêm giải tích, đại số tuyến tính, xác suất thống kê, ML, tín hiệu và hệ thống; cần chọn các môn này đứng ở đâu so với CV.
level: owner
status: accepted
area: problems
links: [D-001, D-013]
updated: 2026-12-10
---
**Problem**: Bạn muốn luyện hằng ngày cả giải tích, đại số tuyến tính, xác suất thống kê, ML, tín hiệu và hệ thống. Kho, syllabus, các tầng (D-001) và axis STORY chỉ nói về CV. Mở rộng không có trục thì môn nào cũng chỉ vài bài, không đủ dày để luyện hằng ngày.

**Story**: phục vụ "đến lúc đọc paper thì hiểu được vì sao người ta thiết kế như vậy", vì paper CV viết bằng chính các môn này. Axis đang ghi "Computer Vision" nên STORY cần viết lại; bạn xác nhận bản nháp trước.

**Options**:
- A. **CV là đích, các môn kia là nền.** Một bản đồ kỹ năng chung; kỹ năng toán, ML, tín hiệu nối vào kỹ năng CV cần nó (SVD → homography, chain rule → backprop, Fourier → lọc tần số). Môn nào cũng luyện riêng được; phần CV cần trước được soạn trước. Tầng 1–4 chỉ dành cho bài CV; môn khác dùng độ khó và vị trí trên lộ trình.
- B. **Các môn ngang hàng**, mỗi môn phủ đủ như giáo trình. Rộng nhất, nhưng mỗi môn cần hàng trăm bài mới đủ dày; CV chậm lại.
- C. **Chỉ CV**: toán chỉ nằm trong bài CV. Ít việc nhất, nhưng không luyện toán có hệ thống, vẫn hổng nền.

**Recommendation**: A. Giữ được trục dự án; bài toán nào cũng có chỗ dùng trong CV; kho dày đúng chỗ cần trước.

**Owner chọn**: A (2026-12-10): CV là đích.
