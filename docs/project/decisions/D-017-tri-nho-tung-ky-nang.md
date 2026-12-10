---
id: D-017
kind: decision
title: Cách tính kỹ năng nào sắp quên (cho F-005)
summary: Theo dõi trí nhớ của từng kỹ năng theo kiểu FSRS; bài khó hơn được tính là ôn ngầm kỹ năng nền; trang "Hôm nay" chọn bài ôn phủ được nhiều kỹ năng đến hạn nhất.
level: owner
status: accepted
area: problems
links: [F-005, F-010, F-011, D-013]
updated: 2026-12-10
---
**Problem**: F-005 hoãn để chờ kho đủ bài; bài biến thể (F-011) gỡ được chỗ này. Còn thiếu cách tính: bạn giải nhiều bài nhưng không trúng kỹ năng đang phai, cũng không biết kỹ năng nào đang phai.

**Story**: "kiến thức cũ được dùng lại đủ thường để không quên", "không phải nghĩ hôm nay làm gì".

**Options**:
- A. **Trí nhớ theo từng kỹ năng, kiểu FSRS.** Mỗi kỹ năng có độ bền (số ngày để khả năng nhớ còn 90%) và độ khó. Mỗi lần chấm là một lần ôn kỹ năng của bài: AC ngay là tốt, AC sau vài lần sai là khó, bỏ dở là quên. Bài khó hơn tính là ôn ngầm một phần kỹ năng nền. Trang **Hôm nay**: vài bài ôn đến hạn (ưu tiên bài phủ nhiều kỹ năng đến hạn) và khối tiếp theo trên lộ trình, nơi khối "đang phai" có màu riêng.
- B. **Lịch giãn dần theo chủ đề** như F-005 viết: AC thì giãn gấp đôi, sai thì rút ngắn. Đơn giản nhưng thô.
- C. **Theo từng bài** như thẻ Anki: làm lại bài cũ dễ thành nhớ đáp án.

**Recommendation**: A. Tham số FSRS đo trên flashcard nên lúc đầu chỉ là ước lượng; có vài tháng lịch sử thì khớp lại. Trạng thái tính lại được từ bài nộp (có từ v0), đổi tham số không mất gì. Chọn A là đưa F-005 vào v3, thôi hoãn.

**Owner chọn**: A (2026-12-10).
