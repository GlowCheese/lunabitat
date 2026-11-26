---
id: D-010
kind: decision
title: Ba máy cùng chấm bài, máy tự nhận việc
summary: Pi5, desktop RTX 5060 Ti và laptop cùng chấm; máy nào đang bật thì tự nhận bài nộp đang chờ mà nó chạy được, ưu tiên máy mạnh, Pi5 làm chốt cuối.
level: owner
status: accepted
area: compute
supersedes: D-002
links: [D-001]
updated: 2026-11-26
---
**Problem**: Bài tầng 3 cần GPU (máy RTX, D-002). Desktop và laptop chỉ bật lúc bạn học hoặc làm; Pi5 luôn bật nhưng yếu; GPU 830M của laptop quá cũ cho PyTorch mới.

**Story**: nộp là biết; bài nặng cũng không được kẹt.

**Options**:
- A. Máy nào bật thì tự nhận bài đang chờ mà nó chạy được. Các máy không phải hỏi Pi vài giây một lần: mỗi máy giữ sẵn một kết nối, và Pi báo ngay khi có bài mới. Nhận bài là một thao tác dứt khoát, nên một bài chỉ thuộc về một máy: desktop đã nhận thì Pi không đụng tới, dù chấm lâu. Trong lúc chấm, máy đó báo "còn sống" vài giây một lần; nếu nó tắt giữa chừng và im quá khoảng 1 phút, bài trở về hàng chờ cho máy khác, còn kết quả muộn của máy cũ sẽ bị bỏ. Pi chỉ nhận bài nhẹ khi sau vài giây chưa máy nào nhận. Bài cần GPU thì chờ desktop, web ghi rõ "chờ máy GPU".
- B. Chia cứng theo tầng: Pi tầng 1–2, desktop tầng 3. Đơn giản nhất.
- C. Bộ lập lịch trung tâm chọn máy theo độ nặng và tải. Phức tạp, chỉ có lợi khi nhiều người nộp.

**Recommendation**: A. Giới hạn thời gian vẫn công bằng vì luôn đo bằng lời giải mẫu trên chính máy chấm (M-001). Trên desktop, việc chấm chạy dưới user riêng và bị giới hạn CPU, RAM.

**Owner chọn**: A (2026-11-25). Thay D-002; đường phụ qua notebook (I-003) vẫn giữ.

**Owner đổi** (2026-11-26): bài không cần GPU ưu tiên laptop, desktop chờ 2 giây rồi mới nhận, Pi5 chờ 5 giây; bài cần GPU desktop vẫn nhận ngay. Để desktop rảnh cho việc của bạn và bài GPU.
