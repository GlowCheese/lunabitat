<!-- wayfold 7 -->
# Lunabitat

Lunabitat là kho bài luyện Computer Vision kiểu Codeforces; từ v3 có thêm toán, ML và tín hiệu làm nền cho CV (D-016). Claude research và soạn đề theo chủ đề, độ khó, hoặc tương tự bài cũ. Mỗi bài có bộ chấm tự động: AC, WA, TLE, RTE, hoặc metric vượt ngưỡng. Bài thiếu data thì hệ thống gửi yêu cầu để bạn tự chụp quanh mình.

- **Người dùng**: 1 người (owner).
- **Đang ở**: v0 (2026-11-15) và v1 đã phát hành, chạy tại https://lunabitat.glowo.io.vn; kho có 60 bài; đang làm v2 (tầng 3–4); v3 đã lên kế hoạch (thứ tự: D-019).
- **Mảng (`area`)**: `problems` (kho đề, sinh đề), `judge` (bộ chấm), `web` (chạy trên Pi5), `compute` (máy RTX 5060 Ti, Colab, Kaggle).

## Cách làm việc với owner

- Trả lời owner bằng **tiếng Việt**, xưng "mình", gọi owner là "bạn". Code, commit, mục tầng design/tech viết tiếng Anh; mục tầng owner viết tiếng Việt.
- Secret: thêm chỗ trống vào `.env` rồi nhờ owner điền. Không hỏi secret trong chat, không in file chứa secret.
- Những gì ở tầng owner do owner quyết. Claude đề xuất bằng mục `proposed`, theo mẫu vấn đề, phương án, khuyến nghị.
- Không viết tài liệu bàn giao riêng. Việc dở dang ghi vào `work/`.
- Bước cần root/sudo, hoặc đẩy lên dịch vụ bên ngoài (GitHub…): chuẩn bị sẵn rồi hỏi owner.
- Claude (Opus 5.5) chủ yếu làm việc trực tiếp với bạn để xây Lunabitat (bạn nhắc 2026-12-08). Mở rộng kho đề: một subagent Fable 5.2 (effort high) đề xuất ý tưởng, Claude xem lại rồi báo bạn, bạn chọn thì mới soạn: Fable 5.2 (high) soạn, Opus 5.5 (high) soát; quy trình ở M-007.
- Ít agent chạy cùng lúc (bạn nhắc 2026-11-27): nhiều agent dễ mất kiểm soát, khó fallback, nhanh cạn usage, và Fable đắt. Mặc định tối đa 3 agent cùng lúc; cần nhiều hơn thì hỏi trước. Agent soát chạy lần lượt, không bao giờ 2 agent soát cùng lúc (dễ conflict).

## Thư mục này

Mỗi mục là một file nhỏ: `ideas/`, `features/`, `mechanisms/` (cơ chế phía sau), `decisions/`, `issues/` (vấn đề Claude phát hiện), `versions/`, `work/` (việc đang làm), `reference/` (tài liệu dài, tầng tech), `archive/` (mục đã xong, không còn được đọc).

- **Tầng**: `owner` là phần bạn đọc và duyệt; `design` là giao diện; `tech` là implement.
- **Chờ bạn duyệt**: các mục `status: proposed`; trả lời bằng một chữ cái là đủ.
- **Đổi một quyết định đã duyệt**: Claude xem những gì bị ảnh hưởng và lên kế hoạch; nếu một mục khác bạn đã duyệt bị đổi nghĩa, Claude hỏi trước.
- **Xoá**: Claude chỉ xoá việc đã xong và archive mục đã kết thúc; còn lại đều hỏi; chỉ bạn xoá hẳn.
- **Muốn nhắn Claude** (duyệt, ý tưởng, nhận xét): một dòng bắt đầu bằng `- ` trong `INBOX.md`.

Quy tắc đầy đủ: skill `wayfold`.
