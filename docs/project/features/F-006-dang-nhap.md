---
id: F-006
kind: feature
title: Đăng nhập cơ bản
summary: Đăng nhập bằng tên và mật khẩu; bài nộp gắn với tài khoản đã nộp.
level: owner
status: proposed
version: v0
area: web
links: [D-005]
updated: 2026-11-14
---
**Problem**: Web hiện ai vào cũng nộp bài và xem bài nộp được. Cần biết ai đang dùng, và chặn người lạ nếu web được mở ra ngoài mạng nhà.
**Story**: giữ lịch sử luyện tập của bạn tách bạch; trước mắt chỉ có một người dùng.
**Options**:
- A. Tài khoản tạo bằng một lệnh chạy trên Pi, không có trang đăng ký. Mọi trang đều phải đăng nhập.
- B. Như A, nhưng chưa đăng nhập vẫn xem được danh sách bài và đề; chỉ nộp bài và xem bài nộp mới cần đăng nhập.
- C. Có trang đăng ký mở cho bất kỳ ai.
**Recommendation**: A. Đúng với giai đoạn một người dùng, ít chỗ hở nhất. C kéo theo chống spam, quên mật khẩu, và đi ngược "không phải nền tảng công khai".
**Lưu ý**: nếu sau này mở web ra internet (ví dụ để tải notebook từ Colab, I-003), cần chạy qua HTTPS, nếu không mật khẩu đi trên đường truyền dưới dạng chữ thường.
