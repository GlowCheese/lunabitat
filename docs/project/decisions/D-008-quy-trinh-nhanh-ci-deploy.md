---
id: D-008
kind: decision
title: Quy trình nhánh, kiểm tra tự động và tự deploy lên Pi
summary: Mỗi PR vào main được GitHub Actions kiểm (pnpm check, build, verify đề); main chỉ nhận PR đã qua kiểm; runner tự host trên Pi deploy ngay khi main đổi và CI xanh.
level: owner
status: accepted
area: ops
links: [D-007]
updated: 2026-11-17
---
**Problem**: Lỗi chỉ lộ ra khi bạn tự chạy `pnpm check` hoặc lúc deploy (lỗi kiểu `JsonWebKey`, bài `integral-image` trên Pi), và mỗi lần deploy phải SSH vào Pi chạy tay.

**Story**: bớt ma sát để bạn dành thời gian luyện, không phải lo vận hành.

**Options**:
- A. GitHub Actions chạy `pnpm check`, `pnpm build` và `judge.py verify` trên mỗi PR; bật bảo vệ `main` (chỉ gộp qua PR đã qua kiểm). Trên Pi, một timer systemd 5 phút một lần thấy `main` có commit mới thì chạy `update.sh`. Pi không mở cổng nào, GitHub không giữ khoá nào vào Pi.
- B. Như A, nhưng deploy bằng GitHub Actions runner tự host trên Pi, chạy ngay khi `main` đổi. Nhanh hơn vài phút, đổi lại phải cài runner và cho nó quyền restart service.
- C. Như A, thêm nhánh `dev`: nhánh tính năng → `dev` → `main`. Chỉ đáng khi có môi trường staging chạy riêng từ `dev`.
- D. Giữ như hiện tại, deploy tay.

**Recommendation**: A. Một người dùng, một máy chủ: nhánh `dev` chỉ thêm một bước gộp mà không thêm lớp an toàn nào, vì CI trên PR đã làm việc đó. Deploy theo kiểu Pi tự kéo là cách ít bộ phận nhất.

**Owner chọn**: B (2026-11-17), sau khi so sánh timer systemd với runner: muốn thấy trạng thái deploy ngay trên GitHub và được báo khi hỏng.
