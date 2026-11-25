---
id: D-006
kind: decision
title: Lời giải được dùng thư viện nào
summary: Mỗi đề tự liệt kê thư viện được dùng; bài nộp chạy trong môi trường chỉ có đúng các thư viện đó, nên import thư viện khác là lỗi.
level: owner
status: accepted
area: judge
links: [D-001, M-001]
updated: 2026-11-14
---
**Problem**: Máy chấm hiện chỉ có numpy. Bài tầng 2 (đếm đồng xu, tìm góc tài liệu…) ngoài đời ai cũng dùng OpenCV; bắt tự cài connected components hay threshold mỗi lần thì chậm và lệch khỏi kỹ năng thật. Nhưng tầng 1 là để tự hiểu thuật toán, dùng `cv2.Canny` là mất ý nghĩa.

**Story**: "đọc paper thì hiểu vì sao" cần tự cài ở tầng 1; "làm được CV thật" cần quen OpenCV ở tầng 2.

**Options**:
- A. Chỉ numpy cho mọi tầng.
- B. Tầng 1 chỉ numpy (tự giác, máy chấm không cấm); tầng 2 trở lên dùng thêm OpenCV. Thêm `opencv-python-headless` vào môi trường chấm.
- C. Như B nhưng máy chấm chặn `import cv2` ở bài tầng 1.

**Recommendation**: B. Lời giải mẫu tầng 2 hiện vẫn chỉ dùng numpy nên đề nào cũng giải được bằng numpy; C tốn công mà chỉ để chặn chính bạn.
**Owner chọn** (2026-11-14): phương án khác, theo từng đề. Mỗi đề ghi danh sách thư viện được phép; bài nộp chạy trong một môi trường Python (uv) chỉ cài đúng các thư viện đó, nên không cần code chặn import. Notebook Colab/Kaggle tính sau (I-003).
