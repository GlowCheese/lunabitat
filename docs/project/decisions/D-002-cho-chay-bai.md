---
id: D-002
kind: decision
title: Code nộp lên được chạy ở đâu
summary: Chấm ngay trên Pi5 cho tầng 1–2; máy RTX 5060 Ti trong mạng nội bộ nhận việc nặng khi làm tầng 3.
level: owner
status: superseded
links: [F-002, D-001]
updated: 2026-11-25
---
**Problem**: Bộ chấm cần chỗ chạy code của bạn. Có Pi5 (luôn bật, chạy web), máy RTX 5060 Ti 16 GB cùng mạng, và Colab/Kaggle.

**Story**: nộp là biết kết quả, không phải chuẩn bị gì thêm.

**Options**:
- A. Pi5 vừa chạy web vừa chấm tầng 1–2 (numpy, OpenCV đủ nhẹ); khi làm tầng 3, máy RTX làm worker nhận bài nặng. Giới hạn thời gian phải đo trên chính Pi5.
- B. Tải đề và test về máy, chạy local, chỉ gửi kết quả lên web. Dựng nhanh nhất nhưng mất cảm giác "nộp bài".
- C. Mở notebook Colab/Kaggle làm chỗ chạy chính. GPU miễn phí, nhưng notebook phải gửi kết quả về Pi5 qua internet.

**Recommendation**: A. Không phụ thuộc dịch vụ ngoài, PC chỉ cần bật khi làm bài nặng; C giữ làm đường phụ cho tầng 3 (I-003).

**Owner chọn**: A (2026-11-14). Với đường phụ qua notebook, kết quả không nhất thiết gửi thẳng về Pi5; một cách là bạn tải notebook đã làm xong lên web để chấm (I-003).
