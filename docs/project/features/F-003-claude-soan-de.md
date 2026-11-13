---
id: F-003
kind: feature
title: Claude soạn đề mới theo yêu cầu
summary: Claude research và viết đề mới theo chủ đề, độ khó hoặc tương tự bài cũ; đề chỉ vào kho khi lời giải mẫu chạy qua bộ chấm.
level: owner
status: accepted
area: problems
links: [F-002, I-004]
version: v0
updated: 2026-11-14
---
**Problem**: Kho cần nhiều bài để luyện đều, nhưng đề do AI viết có thể sai (test lỗi, ngưỡng vô lý).
**Story**: giữ kho đủ lớn để luyện mỗi ngày.
**Options**:
- A. Mỗi đề kèm lời giải mẫu; đề chỉ được đăng khi lời giải mẫu AC trên bộ chấm. Có nút "báo đề lỗi" để Claude sửa sau.
- B. Đăng đề ngay, sửa khi phát hiện lỗi.
**Recommendation**: A. Một đề sai làm mất cả buổi và mất lòng tin vào bộ chấm.
**Owner góp ý (2026-11-14)**: A hợp lý, nhưng không phải bài nào cũng "có thể AC". Có bài heuristic chỉ mô tả cách tính điểm (như đề Huawei trên Codeforces), và nhiều bài toán thực tế mở, không có lời giải chuẩn. Owner muốn cân nhắc thêm, chưa quyết.
**Owner chọn**: A cho v0 (2026-11-14), áp dụng với bài có đáp án xác định. Bài mở, bài heuristic chấm thế nào thì tách riêng (I-004).
