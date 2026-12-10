---
id: F-011
kind: feature
title: Một bài nhiều biến thể, mỗi lần giải lại là một bài khác
summary: Bài có bộ sinh biến thể (đổi số liệu, dữ kiện, thứ tự hoặc tập yêu cầu, độ dẫn dắt); mỗi lượt làm nhận một biến thể chưa gặp, nên giải lại phải đi lại chuỗi suy luận chứ không chép đáp án cũ.
level: owner
status: accepted
version: v3
area: problems
links: [F-005, F-010, D-014, M-002]
updated: 2026-12-10
---
**Problem**: Ôn tập và bài chốt cần bài "mới" cho cùng kỹ năng; soạn bài khác mỗi lần thì tốn, làm lại bài cũ thì chỉ nhớ đáp án.

**Story**: "kiến thức cũ được dùng lại đủ thường để không quên".

**Cách làm**: Bộ sinh biến thể đổi số liệu; đổi dữ kiện (cho A tìm B, rồi cho B tìm A); đổi thứ tự hoặc tập yêu cầu; bớt dẫn dắt qua các lần làm lại (lần đầu chia nhỏ, sau gộp lại). Mỗi bài sinh sẵn khoảng 30 biến thể; verify chạy lời giải mẫu và lời giải sai trên từng biến thể, nên biến thể nào cũng đã được kiểm. Bạn nhận biến thể chưa làm hoặc làm lâu nhất. Trang lấy kết quả trang trước thì sinh tại chỗ (D-018).

**Owner chọn**: A (2026-12-10), thay vì sinh tại chỗ (B) hay không có biến thể (C).
