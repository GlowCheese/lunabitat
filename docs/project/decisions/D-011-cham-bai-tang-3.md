---
id: D-011
kind: decision
title: Bài tầng 3 nộp gì và chấm thế nào
summary: Bài huấn luyện mô hình nhỏ: nộp code để máy GPU tự train trong ngân sách thời gian cố định rồi đo metric trên test ẩn, hay nộp file dự đoán.
level: owner
status: proposed
area: judge
links: [D-001, D-010, I-003, I-004]
updated: 2026-11-25
---
**Problem**: Tầng 3 là huấn luyện mô hình nhỏ (D-001). Kết quả train dao động giữa các lần chạy, và có thể "train mãi cho tới khi đạt" nếu không giới hạn compute.
**Story**: nộp là biết đạt hay chưa; hiểu vì sao một thiết kế mạng hợp lý, chứ không phải chạy theo SOTA.
**Options**:
- A. Nộp code train và dự đoán. Máy GPU train trong ngân sách cố định (ví dụ 5 phút trên 5060 Ti), sau đó đo metric trên test ẩn và hiện điểm như F-009. Ngưỡng đặt dưới điểm thấp nhất của lời giải mẫu qua 3 lần train với seed khác nhau, nên kiểm chứng được. Công bằng và đúng tinh thần "nộp là biết", nhưng mỗi lần nộp phải chờ vài phút và chỉ chấm được khi desktop bật.
- B. Nộp file dự đoán trên tập test (kiểu Kaggle); train ở đâu cũng được. Chấm ngay trên Pi, nhưng không có giới hạn compute và dễ dò ngưỡng bằng cách nộp nhiều lần.
- C. A là đường chính; bài lớn vượt ngân sách thì đi đường notebook (I-003).
**Recommendation**: A. Ngân sách compute cố định chính là thứ buộc bạn phải hiểu vì sao kiến trúc hay cách train nào hiệu quả. Làm thêm C khi thực sự có bài lớn.
