---
id: D-010
kind: decision
title: Ba máy cùng chấm bài, máy tự nhận việc
summary: Pi5, desktop RTX 5060 Ti và laptop cùng chấm; máy nào đang bật thì tự lấy bài nộp đang chờ mà nó chạy được, ưu tiên máy mạnh, Pi5 làm chốt cuối.
level: owner
status: proposed
area: compute
links: [D-002, D-001]
updated: 2026-11-25
---
**Problem**: Bài tầng 3 cần GPU, và theo D-002 máy RTX sẽ nhận việc nặng. Desktop và laptop chỉ bật lúc bạn học hoặc làm việc; Pi5 luôn bật nhưng yếu. GPU 830M của laptop quá cũ, các bản PyTorch mới không còn hỗ trợ.
**Story**: nộp là biết; bài nặng cũng không được kẹt.
**Options**:
- A. Máy nào bật thì tự lấy bài đang chờ mà nó chạy được: desktop nhận trước, laptop (chỉ CPU) sau, Pi5 nhận bài nhẹ nếu sau vài giây chưa máy nào lấy. Bài cần GPU sẽ chờ tới khi desktop bật, và web ghi rõ "chờ máy GPU". Không cần theo dõi uptime: máy tắt thì đơn giản là không lấy việc.
- B. Chia cứng theo tầng: Pi5 chấm tầng 1–2, desktop chấm tầng 3, laptop không chấm. Đơn giản nhất, nhưng bài nhẹ không được chấm nhanh hơn khi desktop đang bật.
- C. Một bộ lập lịch trung tâm chọn máy theo độ nặng của đề và tải hiện tại. Linh hoạt nhất nhưng phức tạp, chỉ có lợi khi nhiều người cùng nộp.
**Recommendation**: A. Làm A thì cũng xong luôn B, chỉ thêm thứ tự ưu tiên. Giới hạn thời gian vẫn công bằng vì luôn đo bằng lời giải mẫu chạy trên chính máy chấm (M-001). Trên desktop, việc chấm chạy dưới một user riêng, có giới hạn CPU và RAM để không làm giật máy khi bạn đang dùng.
