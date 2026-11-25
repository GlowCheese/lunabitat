---
id: F-009
kind: feature
title: Bài heuristic hiện điểm số, không chỉ AC/WA
summary: Bài chấm theo tỉ lệ (tầng 2) hiện điểm của bạn so với ngưỡng đạt, ví dụ 27/30 ảnh đúng (90%, cần 95%), và sai số của từng ảnh.
level: owner
status: shipped
version: v1
area: judge
links: [F-002, I-004, F-008]
updated: 2026-11-25
---
**Problem**: Ở `find-red-dot`, WA không cho biết mình sai 1 ảnh hay 20 ảnh, nên không biết đang tiến bộ hay không.

**Story**: phản hồi đo được, góp ý của bạn (2026-11-24).

**Options**:
- A. Mọi bài chấm theo tỉ lệ trả về điểm từng test và tổng điểm; AC vẫn là đạt ngưỡng trong đề. Trang bài nộp và lịch sử nộp hiện điểm; với F-008, ảnh sai nhiều nhất được vẽ trước.
- B. Như A, và bỏ hẳn AC/WA với các bài này, chỉ giữ điểm (phần còn lại của I-004).

**Recommendation**: A. Giữ được mốc AC để biết khi nào xong bài; bỏ AC hẳn là việc của I-004 ở v2.

**Owner chọn**: A (2026-11-24); ngưỡng phải hợp lý và kiểm chứng được: bộ kiểm đề đo điểm lời giải mẫu (dưới ngưỡng thì từ chối đề) và lời giải sai; trang đề hiện điểm lời giải mẫu cạnh ngưỡng. Do F-008 chọn B, chỉ test mẫu được vẽ.
