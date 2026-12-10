---
id: F-010
kind: feature
title: Lộ trình gồm các khối kỹ năng nối nhau, mỗi khối có bài chốt
summary: Trang lộ trình vẽ các khối (mỗi khối vài kỹ năng gần nhau) theo thứ tự cần học; mỗi khối có mục tiêu, bài luyện và một bài chốt xác nhận đã vững trước khi đi tiếp.
level: owner
status: proposed
version: v3
area: problems
links: [I-002, D-013, D-014, D-016, F-001]
updated: 2026-12-10
---
**Problem**: Bạn "không biết học gì tiếp" (I-002). Bài đã gắn kỹ năng (D-013) nhưng kỹ năng chưa nối với nhau, và chưa có cách biết bạn đã vững một chủ đề hay chỉ mới làm qua.

**Story**: "không biết học gì tiếp", "thấy rõ mình tiến bộ".

**Options**:
- A. **Khối có bài chốt, khoá mềm.** Mỗi kỹ năng ghi các kỹ năng cần học trước. Một khối gom 3–6 kỹ năng gần nhau, gồm: mục tiêu ("xong khối này bạn làm được…"), link đọc thêm (không bài giảng), bài luyện từ dễ đến khó (bài đầu dẫn từng bước), và một bài chốt. Bài chốt là lượt làm nhiều nấc, mỗi nấc một kỹ năng, với biến thể chưa gặp (F-011). Qua thì khối "vững"; trượt thì biết trượt ở kỹ năng nào, luyện thêm rồi thi lại với biến thể khác. Khối đã biết thì làm thẳng bài chốt để bỏ qua. Khối chưa đủ nền vẫn mở được, chỉ bị đánh dấu.
- B. Như A nhưng **khoá cứng**: chưa qua bài chốt thì khối sau bị khoá.
- C. **Không bài chốt**: AC đủ N bài là "vững".

**Recommendation**: A. Bài chốt dùng biến thể mới nên không qua được nhờ nhớ đáp án. Khoá mềm và thi để bỏ qua hợp với người đã vững nhiều phần (như CV tầng 1–2). Lộ trình là đường đi qua bản đồ kỹ năng chung (D-016), nên một khối dùng chung cho nhiều lộ trình.
