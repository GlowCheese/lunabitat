---
id: D-011
kind: decision
title: Đề nhiều bước, mỗi bước một kiểu nộp bài
summary: Bài tầng 3–4 gồm nhiều checkpoint; mỗi checkpoint có kiểu nộp riêng (code, dự đoán, model, notebook, tương tác, bài viết) và cách chấm riêng; đạt thì mở bước sau với yêu cầu và dữ kiện mới.
level: owner
status: accepted
area: judge
links: [D-001, D-010, D-012, I-003, I-004, F-004]
updated: 2026-11-26
---
**Problem**: Bài thực tế không phải nộp một file rồi nhận AC/WA. Bạn muốn nộp dự đoán, model, notebook, làm nhiều bước, bài tương tác; mỗi checkpoint đạt thì có yêu cầu hoặc dữ kiện mới, như khi chia nhỏ một dự án thật.

**Story**: hiểu vì sao người ta thiết kế như vậy; phản hồi rõ ở từng bước.
Ví dụ một đề: (1) xem data, nộp vài con số thống kê; (2) baseline đạt metric X; (3) dữ kiện mới: model phải chạy dưới Y ms trên Pi5; (4) data mới do bạn chụp, model cũ tụt điểm, sửa lại. Bài tương tác: hỏi nhãn trong ngân sách cho trước (active learning), hoặc nén ảnh dưới N byte rồi giải nén.

**Options**:
- A. Một khung chung: đề là chuỗi checkpoint, mỗi checkpoint khai báo kiểu nộp và cách chấm. Làm dần từng kiểu nộp, bắt đầu từ những kiểu mà đề đầu tiên cần: code train trong ngân sách GPU, file dự đoán, mở khóa bước sau. Tương tác, notebook và chấm bằng AI (D-012) làm sau.
- B. Làm đủ mọi kiểu ngay từ đầu. Lâu mới có bài để làm.
- C. Chỉ một kiểu nộp, mở rộng sau. Nhanh, nhưng sau này phải đập đi làm lại.

**Recommendation**: A. Mỗi kiểu nộp chỉ được làm khi có một đề thật cần đến nó, nên không thừa, mà khung vẫn đủ rộng cho mọi kiểu.

**Owner chọn**: A (2026-11-26).
