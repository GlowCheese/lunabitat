---
id: D-009
kind: decision
title: Giữ dữ liệu an toàn khi Pi5 chỉ có thẻ nhớ
summary: Pi5 chạy trên thẻ nhớ và không có SSD; chọn chỗ đặt database, ảnh và cache chấm bài sao cho thẻ ít bị ghi và hỏng thẻ không mất dữ liệu.
level: owner
status: accepted
area: ops
links: [D-005, D-010]
updated: 2026-11-25
---
**Problem**: Mọi thứ đang ghi lên thẻ nhớ của Pi5: database, ảnh bài nộp, cache test (khoảng 1,8 GB, ghi lại mỗi khi đề đổi), log và mỗi lần deploy. Thẻ nhớ dễ hỏng khi bị ghi nhiều hoặc mất điện đột ngột, mà hiện chưa có bản sao lưu nào. Laptop thì không bật 24/7.

**Story**: nộp là biết kết quả, nên web và lịch sử bài nộp phải luôn còn.

**Options**:
- A. Vẫn để mọi thứ trên Pi nhưng bớt ghi: log giữ trong RAM, cache chấm bài chủ yếu nằm ở các máy chấm khác (D-010). Thêm vào đó, mỗi lần laptop bật thì nó tự kéo bản sao database và ảnh từ Pi về. Hỏng thẻ thì mất tối đa phần chưa kịp sao lưu. Không tốn tiền.
- B. Laptop bật 24/7 và giữ database cùng file; Pi chỉ chạy web. Thẻ gần như không bị ghi, nhưng laptop 2015 thành điểm yếu: laptop tắt là web hỏng.
- C. Mua SSD cho Pi5 (qua cổng USB 3 hoặc M.2 HAT): giải quyết tận gốc, tốn tiền mua ổ.

**Recommendation**: A ngay bây giờ; C khi tiện mua ổ. Lượng ghi thật ra không lớn với một người dùng; rủi ro lớn nhất là chưa có bản sao lưu, và A giải quyết đúng chỗ đó.

**Owner chọn**: A (2026-11-25).
