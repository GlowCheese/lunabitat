---
id: F-008
kind: feature
title: Xem ảnh input, đáp án và kết quả của từng test
summary: Trang bài nộp vẽ input, đáp án và output của bạn cạnh nhau, kèm ảnh chênh lệch, để thấy sai ở đâu chứ không chỉ một chữ WA.
level: owner
status: shipped
version: v1
area: judge
links: [F-007, M-001]
updated: 2026-11-25
---
**Problem**: Nộp xong chỉ biết AC/WA và một dòng lý do; không thấy output của mình khác đáp án ra sao.

**Story**: phản hồi rõ hơn, góp ý của bạn (2026-11-24).

**Options**:
- A. Vẽ cho các test mẫu và test sai đầu tiên, kể cả khi đó là test ẩn. Ảnh lớn được thu nhỏ.
- B. Như Codeforces: chỉ vẽ test mẫu; test ẩn chỉ có dòng lý do.
- C. Vẽ mọi test.

**Recommendation**: A. Chỉ mình bạn dùng nên không cần giấu test ẩn; thấy đúng test sai mới học được. C tốn dung lượng trên Pi mà ít thêm thông tin.

**Owner chọn**: B (2026-11-24): chỉ vẽ test mẫu; test ẩn không xem được, kể cả khi sai ở đó.
