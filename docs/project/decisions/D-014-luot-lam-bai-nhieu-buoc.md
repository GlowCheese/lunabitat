---
id: D-014
kind: decision
title: Bài nhiều nấc làm trong một lượt, như một bộ slide
summary: Đề chỉ còn tổng quan; mỗi lượt làm là một chuỗi trang (yêu cầu, chỗ nộp, kết quả, câu dẫn), qua nấc mới sang trang sau, nộp sớm thì lượt nhận verdict như "WA ở checkpoint 2".
level: owner
status: accepted
area: web
links: [D-011, M-006, F-002]
updated: 2026-11-26
---
**Problem**: Bài nhiều nấc (D-011) coi mỗi checkpoint là một lần nộp riêng, và phần giới thiệu kể trước cái mới của nấc sau. Lịch sử không cho biết một lượt làm tới đâu.

**Story**: "nộp là biết đạt hay chưa" ở từng nấc; câu dẫn giữa nấc giúp "hiểu vì sao người ta thiết kế như vậy".

**Options**:
- A. Như bạn tả. Đề chỉ còn tổng quan: bối cảnh, mục tiêu, mỗi nấc nộp gì. "Bắt đầu" mở một **lượt làm** (mỗi bài tối đa một lượt đang làm): chuỗi trang có nút trước/sau, thanh tiến trình. Mỗi nấc có trang yêu cầu (cái mới chỉ lộ ra ở đây), chỗ nộp, kết quả; giữa các nấc có thể chèn trang dẫn dắt. Chưa AC thì không sang trang sau. Nấc hiện tại nộp lại tuỳ ý, nấc đã qua chỉ xem. Nấc cuối AC thì lượt là AC; bấm "Nộp bài" sớm thì thành "WA ở checkpoint 2" (lần chấm cuối trượt) hoặc "Chưa xong 1/2". Bài một nấc vẫn như cũ.
- B. Giữ mỗi nấc một lần nộp, chỉ giấu phần nấc sau và thêm trang dẫn. Ít việc, nhưng không có verdict cho cả lượt.
- C. Gộp linear-to-cnn như hiện tại, làm A sau: có bài sớm hơn, nhưng phải chuyển dữ liệu.

**Recommendation**: A, làm trước khi gộp linear-to-cnn. Production chưa có bài nộp nhiều nấc nào nên đổi cách lưu lúc này là rẻ nhất; linear-to-cnn viết lại theo dạng mới.

**Owner chọn**: A (2026-11-26).
