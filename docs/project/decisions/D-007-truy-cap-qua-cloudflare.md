---
id: D-007
kind: decision
title: Mở web qua lunabitat.glowo.io.vn bằng Cloudflare Tunnel
summary: Web chạy trên Pi ở cổng 9293, chỉ nghe trong máy; ra ngoài qua Cloudflare Tunnel tại lunabitat.glowo.io.vn, có HTTPS, bắt buộc qua Cloudflare Access.
level: owner
status: accepted
area: ops
links: [F-006, D-002]
updated: 2026-11-14
---
**Owner chọn** (2026-11-14, trong chat): chạy bằng user `glowcheese`, repo ở `~/Programming/lunabitat`, cổng 9293, tên miền `lunabitat.glowo.io.vn` cấu hình trong cloudflared.
**Hệ quả**: web giờ vào được từ internet, không chỉ mạng nhà. Vẫn chỉ tài khoản tạo bằng lệnh mới đăng nhập được (F-006); có HTTPS nên mật khẩu không đi dạng đọc được. Đăng nhập sai nhiều lần bị chặn tạm thời. Cổng 9293 chỉ mở cho chính Pi, mọi truy cập phải qua tunnel.
**Owner chọn thêm** (2026-11-14): phải bật Cloudflare Access trước domain. Web tự kiểm tra chữ ký Access trên mỗi request và từ chối request không đi qua Access, kể cả khi cấu hình tunnel sai.
