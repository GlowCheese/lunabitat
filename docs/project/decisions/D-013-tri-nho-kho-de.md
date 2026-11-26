---
id: D-013
kind: decision
title: Claude biết kho đề có gì mà không phải đọc hết
summary: Mỗi đề tự khai báo kỹ năng và một câu tóm tắt; một lệnh sinh ra mục lục gọn và bản đồ độ phủ, cùng một lộ trình chủ đề, để Claude soạn đề mới không trùng và lấp đúng chỗ trống.
level: owner
status: proposed
area: problems
links: [F-003, F-001, F-005]
updated: 2026-11-26
---
**Problem**: Hiện Claude soạn đề bằng cách xem danh sách đề cũ (tên, tag, độ khó) và đọc vài đề gần nhất. Tag thì quá thô ("filtering" có 9 bài), không có chỗ nào ghi mỗi bài luyện kiến thức gì, chủ đề nào đã dày, chủ đề nào còn trống. Kho lớn dần thì dễ ra đề trùng ý, và mỗi phiên lại phải dò lại từ đầu.

**Story**: "không biết học gì tiếp", "kiến thức cũ được dùng lại đủ thường để không quên".

**Options**:
- A. Mỗi đề thêm `skills:` (kỹ năng cụ thể, theo một danh sách thống nhất) và `gist:` (một câu: bài tính gì). Một lệnh sinh **mục lục** (mỗi đề một dòng; 500 đề vẫn chỉ vài chục KB) và **bản đồ độ phủ** (mỗi kỹ năng bao nhiêu bài, ở độ khó nào). Một file **lộ trình** liệt kê các chủ đề muốn có và trạng thái của chúng. Claude đọc lộ trình và mục lục, chọn chỗ trống, đọc kỹ 2–3 đề gần nhất, rồi viết. Một agent riêng soát đề mới để bắt trùng và lộ đáp án. Mục lục luôn sinh từ chính các đề nên không bị lệch.
- B. Claude tự ghi sổ tay sau mỗi lần soạn. Nhanh, nhưng dễ lệch với kho thật.
- C. Mỗi lần soạn, cho một agent đọc toàn bộ kho. Chắc, nhưng tốn và chậm dần theo kho.

**Recommendation**: A. Cách này cũng giúp tìm bài theo kỹ năng (F-001), gợi ý bài tương tự chính xác hơn tag, và làm nền cho lịch ôn (F-005).
