# Báo cáo Git Buddy — Day 26 Voice Agent

Nguyễn Tuấn Hiếu — MSSV 2A202603374 — lớp L3A — làm cá nhân.

## Kết quả cuối

Agent tiếng Việt hướng dẫn Git cơ bản, KB gồm 20 mục có nguồn Git chính thức và 26 câu đánh giá, gồm 6 câu ngoài phạm vi. Retrieval offline đạt 26/26; hồi quy API văn bản được báo cáo riêng, không thay điểm micro.

Kết quả cuối sau sửa đạt **26/26**, gồm lượt gitignore nói lại đúng được người thử yêu cầu chọn. Kết quả lần đầu vẫn là **25/26 (96.2%)**: **19/20** trong phạm vi và **6/6** từ chối đúng. Lần đầu gitignore bị STT nhận thành git init; bản ghi sai và điểm lần đầu được lưu riêng. Trước sửa đạt 22/26. Không gọi 26/26 có nói lại là độ đúng ngay lần đầu.

Độ trễ của 26 lượt cuối đã chọn, từ ngừng nói theo VAD → tiếng đầu server: mean **5.041s**, p90 **6.433s**. Observer bài C ghi từ UserStoppedSpeakingFrame → BotStartedSpeakingFrame: mean **3.313s**, p90 **3.922s**. Hai phương pháp khác mốc bắt đầu, không trộn; chưa gồm độ trễ phát tiếng ở trình duyệt. Bộ lần đầu, gồm cả lượt sai: mean VAD **4.991s**, p90 **6.433s**.

Đã đo lại tuần tự ba cấu hình trên cùng pipeline v4; mỗi cấu hình đúng 5/5. Mean VAD → tiếng đầu server: baseline **5.239s**, patient **5.640s**, concise **5.684s**. Chọn baseline. Người thử xác nhận bot không trả lời trước khi họ nói xong: **0/0/0**. Vòng mới dừng server cũ trước khi đổi cấu hình, khắc phục nhiễu hai tab của vòng trước.

Bằng chứng:
- [Đánh giá từng câu và phân tích lỗi](../docs/EVALUATION.md).
- [26 câu sau sửa](voice-evaluation.json), [26 câu trước sửa](voice-evaluation-before.json).
- [Điểm và số đo lần đầu sau sửa](voice-evaluation-first-attempt.json).
- [Ba cấu hình sau sửa](tuning.json), [ba cấu hình trước sửa](tuning-before.json).
- [Các lượt nói lại](voice-retries.json), giữ riêng ngoài mẫu chính.
- [Metric của 26 lượt đã chọn](latency-evaluation.jsonl), chỉ xuất metric thực từ transcript, không chứa audio.
- [Hồi quy OpenAI API bằng văn bản](grounding-regression.json).

## Video demo

Video dài khoảng **1 phút 43 giây**, có tiếng, gồm trả lời git status, từ chối câu giá vàng và ngắt lời phần conflict để chuyển sang lịch sử commit.

[Xem video demo Git Buddy](https://drive.google.com/file/d/1TJmsFjj2AYCbMaF9w8a0kPuDwJfp1ab3/view?usp=drivesdk).

Quyền Drive đã xác nhận anyone: reader. Demo được quay trước bản sửa grounding; không dùng timestamp hội thoại trong demo làm số đo tiếng đầu cho vòng v4. Transcript demo có interrupted=true và câu trả lời git log --oneline sau khi đổi chủ đề. Không commit video.

## Phần nâng cao C

Đã có observer đúng hai frame yêu cầu, ghi metric vào transcript JSONL, CLI latency xuất mean/p90, kiểm tra unit và đối chiếu số liệu thật trước/sau. Hướng dẫn và giới hạn: [bài C](../docs/advanced/latency.md), [kiến trúc](../ARCHITECTURE.md).

Có thể kiểm tra bằng dữ liệu đã chọn trong repo, không cần key:
```powershell
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation.json
```

## Kiểm tra và khai báo AI

Ruff và **91 test** đạt trên máy cục bộ. Đã xác nhận **GitHub CI xanh trên Ubuntu/Python 3.12** cho bản code 78b66b2: 91 test đạt, retrieval 26/26, submission-check và thống kê latency đều thành công. [Lần chạy CI đã kiểm chứng](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions/runs/48970481574). CI không gọi API tính phí; có thể chạy lại bằng Run workflow trong tab Actions. Đối chiếu trạng thái commit được nộp tại [GitHub Actions](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions).

Dùng OpenAI Codex để đọc đề, viết KB có nguồn, persona, code observer/guard/CLI, test và tài liệu, sửa lỗi Windows, tổng hợp transcript người dùng nói thật. OpenAI STT/LLM/TTS chạy trong agent; hồi quy API riêng được người dùng đồng ý. AI không tạo transcript, video hoặc số liệu latency giả. Người nộp cần hiểu pipeline và giới hạn phép đo.

.env, key, log nguyên phiên và media được bỏ qua khi commit. Chỉ trích câu hỏi Git và metric phục vụ chấm bài, không gửi thông tin thiết bị cá nhân vào báo cáo.

## Nộp bài

Repo: [Git Buddy](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent).

Người nộp tự nộp link repo lên LMS theo [SUBMISSION.md](../SUBMISSION.md). Điểm cuối do người chấm quyết định; bonus tối đa 10 và tổng điểm không vượt 100.
