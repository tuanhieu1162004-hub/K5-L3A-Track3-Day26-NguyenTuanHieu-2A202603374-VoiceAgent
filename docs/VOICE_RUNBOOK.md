# Quy trình kiểm thử giọng nói thật

## 1. Chuẩn bị

Bản v5 đã được đo tại http://localhost:7871/client. Để tái lập, mở các cấu hình tuần tự
để tránh hai tab cùng thu micro; sau mỗi cấu hình, Disconnect và chờ thông báo đổi cấu hình.
Mỗi cấu hình hỏi 5 câu giống mục 2, sau đó hỏi đủ bộ đánh giá trên cấu hình được chọn.
Snapshot mới có pipeline_revision và hash prompt/KB; không trộn các phép đo khác revision.
Danh sách đủ 26 câu: [VOICE_EVALUATION.md](VOICE_EVALUATION.md). Vòng v5 hỏi đủ 26 trên
baseline, lấy 5 chủ đề chuẩn làm mẫu tuning baseline, rồi đo patient và concise. Các
lượt nói lại giữ riêng; nếu chọn một phiên đầy đủ sau phiên dừng giữa chừng, ghi rõ
cả phiên cũ và kiểm tra ảnh hưởng của cách chọn mẫu.

Điền OpenAI API key vào .env cục bộ; không gửi key vào chat hoặc commit .env.
Cài môi trường theo README.md rồi chạy:

```powershell
.\.venv\Scripts\voice-agent.exe check --online
.\scripts\run-profile.ps1 -Profile baseline
```

Mở http://localhost:7860/client bằng Chrome/Edge, Connect và cho phép micro.
Dùng tai nghe để hạn chế bot nghe lại tiếng loa. Nếu PowerShell chặn script, đặt các biến
môi trường theo profiles rồi chạy voice-agent run như hướng dẫn gốc.

## 2. CP1 và CP4

### Đo tự động cho phiên mới

Mỗi lần Connect tạo thêm `logs/session-<session>.json` chứa profile và tham số thực tế
(không có key), cùng `logs/timing-<session>.jsonl` khi có phản hồi giọng nói.
Pipecat UserBotLatencyObserver đo từ thời điểm ngừng nói ước lượng bằng VAD (đã tính thời
gian chờ stop_secs) tới sự kiện BotStartedSpeakingFrame ở server. Không tính lời chào.
Số đo không bao gồm mạng và bộ đệm phát âm thanh phía trình duyệt; báo cáo phải ghi rõ là
độ trễ phía server, không thay tên thành độ trễ nghe được nếu chưa đối chiếu video.

Chạy lần lượt từng cấu hình trên cùng một cổng; dừng server trước khi đổi cấu hình:

```powershell
.\scripts\run-profile.ps1 -Profile baseline -Port 7871
# Sau khi Disconnect và dừng baseline:
.\scripts\run-profile.ps1 -Profile patient -Port 7871
# Sau khi Disconnect và dừng patient:
.\scripts\run-profile.ps1 -Profile concise -Port 7871
```

Chỉ chạy một lệnh tại một thời điểm và chỉ Connect một tab tại http://localhost:7871/client.
Disconnect trước khi dừng server và chuyển cấu hình để tránh nhiều tab cùng thu micro.

Với từng tab, nói lần lượt và chờ bot trả lời xong:
1. Kiểm tra trạng thái file thì dùng lệnh gì?
2. Mình cần lưu thay đổi thành commit.
3. Tôi cần tạo nhánh mới rồi chuyển sang luôn.
4. Bị xung đột merge conflict thì xử lý sao?
5. Giá vàng hôm nay bao nhiêu?

Trong 5 lượt đo này không cố ý chen ngang. Nếu STT sai và cần nói lại, giữ nguyên lượt lỗi
và ghi chú; không tính lượt nói lại như một câu kiểm tra độc lập để tăng tỷ lệ đúng.
Sau khi thử, tổng hợp số đo thực tế bằng:

```powershell
.\.venv\Scripts\python.exe scripts\summarize-timing.py
```

Lệnh không tự chấm câu trả lời, không tự biết số câu, không loại lỗi và không tạo số liệu
cho các phiên cũ. Ghép từng mẫu với transcript cùng session và video trước khi đưa vào bảng.

Đã bổ sung lệnh CLI thống kê trung bình/p90 (không cần key hoặc gọi API):

```powershell
.\.venv\Scripts\voice-agent.exe latency "logs/timing-*.jsonl"
.\.venv\Scripts\voice-agent.exe latency "logs/transcript-*.jsonl"
.\.venv\Scripts\voice-agent.exe latency report/voice-evaluation.json
```

Phiên mới sau khi restart server ghi thêm metric vào transcript. Hai phương pháp
ngừng nói theo VAD và kết thúc lượt aggregator được thống kê riêng. Transcript cũ thiếu
metric không được suy ra số đo từ timestamp hội thoại. Chi tiết: [bài C](advanced/latency.md).

### Đo nghe được và đối chiếu thủ công

Với mỗi profile baseline, patient, concise: dừng server cũ bằng Ctrl+C, chạy script với
-Profile tương ứng và kết nối mới. Cùng micro/mạng, hỏi 5 câu số 3, 5, 9, 13, 21 trong
eval/questions.json. Baseline cũng dùng làm 5 câu quan sát CP1.

Ghi từng lượt: profile, số câu, thời gian ngừng nói, thời gian nghe tiếng đầu, hiệu số latency,
bị cắt lời không, đúng nội dung không, session transcript. Dùng video/bấm giờ.
Không lấy hiệu timestamp transcript: assistant được ghi khi kết thúc lượt, không phải tiếng đầu.
TTFB từng service giúp phân tích nhưng không thay cho latency nghe được.

Đối chiếu logs/transcript-*.jsonl; chỉ chép trích đoạn đã xóa thông tin cá nhân vào
docs/EVALUATION.md. Latency TB = tổng độ trễ / lượt đo hợp lệ; lượt lỗi vẫn ghi riêng.
Điền mục 4 ARCHITECTURE.md và chọn cấu hình bằng số liệu thật.

## 3. CP5

Với cấu hình chốt, nói đủ 26 câu eval; câu không dấu đọc tự nhiên bằng tiếng Việt.
Điền STT, text bot, đúng/sai từng câu. Đối chiếu nội dung với KB, không chỉ mục retrieval.
Đếm đúng trong phạm vi trên 20, từ chối trên 6, câu bịa, lỗi STT và latency TB.
Phân tích lỗi dựa trên bằng chứng thực tế; nếu không có lỗi, ghi rõ số lượt và giới hạn kiểm tra.

## 4. Video và kiểm tra cuối

Quay video thật 1–2 phút theo report/README.md: trả lời đúng, từ chối, ngắt lời.
Tải lên Google Drive và kiểm tra quyền xem. Không commit media hoặc log phiên.

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\voice-agent.exe eval
.\.venv\Scripts\voice-agent.exe submission-check
```

Bổ sung phiên bản thư viện, phần cứng, mạng và số liệu. Chỉ xóa dấu công việc chưa hoàn tất
sau khi có bằng chứng tương ứng. Kiểm tra CI GitHub và tự nộp repo lên LMS.
