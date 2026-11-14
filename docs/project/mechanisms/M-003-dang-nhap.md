---
id: M-003
kind: mechanism
title: Đăng nhập và tài khoản
summary: Tài khoản tạo bằng lệnh trên máy chủ; mọi trang cần đăng nhập; phiên đăng nhập kéo dài 30 ngày và tự gia hạn khi còn dùng.
level: owner
status: accepted
area: web
links: [F-006, D-005, D-007]
updated: 2026-11-14
---
- Không có trang đăng ký. Tạo tài khoản, hoặc đặt lại mật khẩu, bằng lệnh `pnpm user:create <tên>`; đặt lại mật khẩu thì mọi phiên cũ bị đăng xuất.
- Chưa đăng nhập thì mọi trang đều chuyển về trang đăng nhập, rồi quay lại đúng trang đang muốn mở.
- Phiên đăng nhập giữ 30 ngày, tự gia hạn nếu bạn vẫn dùng; nút "Log out" kết thúc phiên ngay.
- Mỗi tài khoản chỉ thấy bài nộp của chính mình.
- Sai mật khẩu 10 lần trong 15 phút từ cùng một địa chỉ thì địa chỉ đó bị chặn đăng nhập đến hết 15 phút.
- Mật khẩu chỉ lưu dạng đã băm. Cookie đăng nhập chạy được cả khi Pi phục vụ HTTP trong mạng nhà.
