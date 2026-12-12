# Báo cáo Git Buddy — Day 26 Voice Agent

[![quality](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions/workflows/quality.yml/badge.svg)](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions/workflows/quality.yml)

Nguyễn Tuấn Hiếu — MSSV 2A202603374 — lớp L3A — cá nhân.

## Kết quả cuối

Bản **grounded_faq_v5** đã hỏi đủ **26 câu micro trong cùng một phiên**, đạt **26/26 phản
hồi đầu đúng KB/từ chối phù hợp**: 20/20 trong phạm vi, 6/6 ngoài phạm vi. Gitignore
được nhận thành “Git ignore” và trả lời đúng ngay lượt đầu trong vòng mới.
Có một lượt lặp câu phở sau phản hồi từ chối đúng; không thay lượt đầu bằng lượt lặp.

Bộ câu đã được luyện và dùng để sửa chương trình, không phải tập chưa từng gặp.
STT vẫn sai vài chữ; kết quả này không chứng minh mọi giọng nói/câu hỏi đều đạt 100%.
Kết quả trước sửa được giữ riêng: v1 22/26; v4 lần đầu 25/26, có chọn retry gitignore
cho một kết quả cuối v4 26/26. Không dùng kết quả có retry đó thay cho bằng chứng v5.

KB gồm 20 mục có nguồn Git chính thức; eval gồm 26 câu, 6 ngoài phạm vi.
Retrieval offline và hồi quy OpenAI API văn bản v5 đều 26/26, báo cáo riêng với micro.

Độ trễ VAD → tiếng đầu server trên đủ 26 phản hồi đầu v5: mean **5.354s**, p90 **6.191s**.
Observer bài C từ UserStoppedSpeakingFrame → BotStartedSpeakingFrame: mean **3.157s**,
p90 **3.500s**. Hai method khác mốc bắt đầu, không trộn; chưa gồm phát tiếng ở trình duyệt.

Đã đo lại 3 cấu hình cùng v5/hash prompt/KB, mỗi phiên chính 5/5 đúng. Mean VAD:
baseline **5.305s**, patient **6.296s**, concise **5.598s**. Chọn baseline.
Concise có phiên dừng sau 2 câu trước phiên đủ 5; giữ dữ liệu này và kiểm tra thêm
mean lần hỏi đầu theo chủ đề **6.192s**, không thay đổi lựa chọn baseline.
Quan sát bot trả lời khi user chưa nói xong được ghi riêng trong tuning.json.

Bằng chứng:
- [Đánh giá từng câu, lỗi và giới hạn](../docs/EVALUATION.md).
- [26 phản hồi đầu v5](voice-evaluation.json), [metric thực đã chọn](latency-evaluation.jsonl).
- [Ba cấu hình v5](tuning.json), [v4](tuning-v4.json), [v1](tuning-before.json).
- [V4 lần đầu](voice-evaluation-v4-first-attempt.json), [v4 chọn retry](voice-evaluation-v4.json).
- [V1](voice-evaluation-before.json), [lượt lặp v5](voice-retries.json), [lượt lặp v4](voice-retries-v4.json).
- [Hồi quy API v5](grounding-regression.json).

## Video demo

Video dài khoảng **1 phút 43 giây**, có tiếng, gồm đáp git status, từ chối giá vàng và
ngắt phần conflict để chuyển sang lịch sử commit.

[Xem video demo Git Buddy](https://drive.google.com/file/d/1TJmsFjj2AYCbMaF9w8a0kPuDwJfp1ab3/view?usp=drivesdk).

Quyền Drive đã xác nhận anyone: reader. Demo quay trước các bản sửa cuối; không dùng
timestamp hội thoại trong demo làm độ trễ tiếng đầu của v5. Transcript có interrupted=true
và git log --oneline sau đổi chủ đề. Không commit video.

## Phần nâng cao C

Có observer đúng hai frame yêu cầu, metric trong transcript JSONL, CLI mean/p90,
test mới và số đo thực trước/sau. [Hướng dẫn bài C](../docs/advanced/latency.md),
[kiến trúc](../ARCHITECTURE.md).
[Bảng đối chiếu từng yêu cầu bonus C](BONUS.md).

Chạy offline bằng artifact đã chọn, không cần key:
```powershell
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation.json
```

## Kiểm tra và khai báo AI

Ruff và **98 test** đạt local; retrieval 26/26, API văn bản 26/26, submission-check đạt.
CI Ubuntu/Python 3.12 kiểm tra lint, test, retrieval, bài nộp và thống kê latency.
CI không gọi API tính phí. Kiểm tra badge/commit được nộp tại
[GitHub Actions](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions);
có thể chạy lại bằng Run workflow. Không dùng kết quả local thay cho xác nhận CI.

Dùng OpenAI Codex để đọc đề, viết KB có nguồn, persona, code observer/guard/CLI, test,
sửa lỗi Windows, tổng hợp transcript người dùng nói thật và viết tài liệu.
OpenAI STT/LLM/TTS chạy trong agent; hồi quy API riêng được người dùng đồng ý.
AI không tạo transcript, video hoặc latency giả. Người nộp cần hiểu pipeline và giới hạn.

.env, key, log nguyên phiên và media được bỏ qua khi commit. Chỉ xuất câu hỏi Git,
câu trả lời và metric cần chấm; không đưa thông tin định danh thiết bị vào báo cáo.

## Nộp bài

Repo: [Git Buddy](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent).

Người nộp tự nộp link repo lên LMS theo [SUBMISSION.md](../SUBMISSION.md).
Điểm do người chấm quyết định; bonus tối đa 10 và tổng điểm không vượt 100.
