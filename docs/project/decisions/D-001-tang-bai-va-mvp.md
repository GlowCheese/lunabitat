---
id: D-001
kind: decision
title: Chia bài thành 4 tầng, bắt đầu từ tầng 1–2
summary: Bài chia theo mức gần CP: cài đặt thuật toán, pipeline cổ điển, huấn luyện mô hình nhỏ, bài data thật; bản đầu chỉ làm tầng 1–2.
level: owner
status: accepted
updated: 2026-11-14
---
**Problem**: CV không phải bài nào cũng chấm AC/WA tuyệt đối được, và làm hết mọi loại ngay từ đầu thì lâu mới có thứ để luyện.

**Story**: axis cần phản hồi rõ; tầng càng thấp càng giống Codeforces.
Các tầng: (1) tự cài thuật toán bằng numpy: convolution, Canny, Harris, homography, NMS, IoU; (2) pipeline cổ điển: đếm vật, nắn ảnh tài liệu, ghép panorama; (3) huấn luyện mô hình nhỏ, chấm bằng metric và giới hạn compute; (4) bài data thật bạn tự chụp (F-004).

**Options**:
- A. Dùng 4 tầng; bản đầu làm tầng 1–2 với khoảng 30–50 bài, tầng 3–4 sau.
- B. Làm cả 4 tầng ngay.
- C. Chỉ tầng 1.

**Recommendation**: A. Tầng 1–2 chạy không cần GPU, chấm rõ ràng, và có bài để luyện sớm nhất.

**Owner chọn**: A (2026-11-14). Tầng 1–2 với khoảng 30–50 bài là v0; v1 là dùng thử và cải thiện nhỏ, khoảng 1 tuần; tầng 3–4 bắt đầu từ v2.
