---
id: F-002
kind: feature
title: Nộp bài là biết kết quả ngay
summary: Mỗi bài có bộ chấm tự động trả về AC, WA, TLE, RTE, hoặc metric so với ngưỡng đạt, kèm lý do chưa đạt.
level: owner
status: shipped
area: judge
links: [D-001, D-010]
version: v0
updated: 2026-11-15
---
**Problem**: Học CV thiếu phản hồi: làm xong không biết mình đúng hay sai.

**Story**: đúng phần "nộp là biết đạt hay chưa" của axis.

**Options**:
- A. Chấm theo loại bài: bài cài đặt thuật toán so test ẩn với sai số cho phép (AC/WA/TLE/RTE như CP); bài pipeline hay huấn luyện thì AC khi metric (accuracy, IoU, mAP…) vượt ngưỡng ghi trong đề, quá giới hạn thời gian hoặc compute là TLE.
- B. Chỉ chấm bằng điểm số, không có AC.

**Recommendation**: A. Có ranh giới AC rõ ràng mới giữ được cảm giác Codeforces.

**Owner chọn**: A (2026-11-14).
