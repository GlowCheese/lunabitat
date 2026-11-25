---
id: F-007
kind: feature
title: Test mẫu hiện trên đề, có ảnh
summary: Mỗi đề có vài test mẫu nhìn thấy được, hiện ngay dưới đề bằng ảnh (input và đáp án), tải về được để chạy thử trên máy.
level: owner
status: shipped
version: v1
area: problems
links: [F-008, F-002]
updated: 2026-11-25
---
**Problem**: Đề chỉ có một ví dụ viết tay; bài nhiều ảnh như `find-red-dot` thì bạn không biết dữ liệu thật trông thế nào trước khi nộp.

**Story**: dùng thử v1, góp ý của bạn (2026-11-24).

**Options**:
- A. Vài test đầu của mỗi đề là test mẫu: hiện trên trang đề dưới dạng ảnh (mảng 2D/3D vẽ thành ảnh, kết quả như hộp hay điểm vẽ chồng lên ảnh, số và mảng nhỏ hiện dạng chữ), kèm nút tải file `.npz` để tự chạy.
- B. Chỉ cho tải `.npz`, không vẽ ảnh trên web.

**Recommendation**: A. Nhìn được dữ liệu là lý do bạn nêu; tải `.npz` là phần phụ dễ làm kèm.

**Owner chọn**: A (2026-11-24). Đề chọn test mẫu bằng `samples:` trong frontmatter; phần lớn đề có thêm một test minh hoạ (cảnh nhà, mặt trời, hàng rào trong `judge/demo.py`) để ảnh dễ nhìn.
