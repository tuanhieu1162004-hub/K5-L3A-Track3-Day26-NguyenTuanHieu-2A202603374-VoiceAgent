# Git Buddy — Architecture Record

Nguyễn Tuấn Hiếu — 2A202603374 — L3A — cá nhân.

Bản cuối grounded_faq_v4 đã đo lại ba cấu hình và đủ 26 câu micro. Kết quả lần đầu
25/26; kết quả cuối chọn lượt gitignore nói lại đúng là 26/26. Retrieval và hồi quy API
văn bản đều 26/26, tách riêng khỏi micro. Chi tiết: [đánh giá](docs/EVALUATION.md).

## 1. System overview

Người dùng mục tiêu: người mới học Git. Phạm vi: 20 thao tác Git cơ bản trong
knowledge/faq.md, diễn giải từ tài liệu Git chính thức và có URL nguồn từng mục.
Không gồm giá vàng, thời tiết, học phí, GitHub Actions billing hoặc rebase nâng cao.

```mermaid
flowchart LR
    Mic --> WebRTC --> STT
    STT --> UA["User aggregator + Silero VAD"]
    UA --> Tracker["Theo dõi lượt"] --> LLM
    LLM <--> Tool["search_knowledge"]
    Tool <--> KB["FAQ Git"]
    LLM --> Guard["Giữ câu trả lời theo KB"] --> TTS --> Out["WebRTC / loa"]
    Out --> AA["Assistant aggregator"]
    UA --> Transcript["Transcript JSONL"]
    AA --> Transcript
    UA -.-> Observer["Hai latency observer"]
    Out -.-> Observer
    Observer --> Transcript
```

Transport mặc định localhost:7860/client; vòng đo cuối chạy lần lượt tại cổng 7871.
STT đổi tiếng nói thành text; user aggregator/VAD chốt lượt; LLM chọn query tra cứu;
guard giữ câu FAQ; TTS phát tiếng. Assistant aggregator giữ lịch sử và đưa kết quả
tool upstream về LLM. Lời chào cố định đi thẳng tới TTS. Mã: src/voice_agent/bot.py.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider/model | Tham số |
| --- | --- | --- |
| STT | OpenAI/gpt-4o-transcribe | language=vi; STT_PROMPT thuật ngữ Git |
| LLM | OpenAI/gpt-4.1-mini | temperature=0.3; max_tokens=300 |
| TTS | OpenAI/gpt-realtime-2.1-mini | voice=marin; speed=1.0 |
| VAD | Silero | stop_secs=0.2; confidence=0.7; interruptions=true |
| Retrieval | Từ khóa unigram/bigram, chuẩn hóa dấu, IDF | top_k=3; min_score=0.2 |

Tên Git Buddy, persona và greeting tùy chỉnh trong .env.example; .env chứa key cục bộ.
STT_PROMPT cung cấp glossary, phân biệt fetch/push và gửi/gỡ, yêu cầu chỉ chép tiếng nghe được.
Đây là gợi ý nhận dạng, không bảo đảm loại bỏ lỗi STT; gitignore vẫn từng thành git init.

profiles/ chứa ba cấu hình; scripts/run-profile.ps1 đặt biến môi trường và khôi phục khi
kết thúc. Snapshot session có phiên bản Pipecat, pipeline_revision, hash STT/system
prompt và KB cùng allowlist tham số. Không ghi key hoặc biến môi trường tùy ý.

## 3. Grounding và failure policy

Tool search_knowledge trả found và danh sách hit. Heading được ưu tiên; kết quả dưới
ngưỡng không dùng. Lần suy luận đầu của câu hỏi kiến thức buộc gọi tool. Sau callback
nhận kết quả, handler đặt tool_choice=none trên context dùng chung trước khi trả
kết quả; context upstream của Pipecat không đi qua tracker phía trước LLM.

GroundingState xóa dữ liệu nguồn mỗi lượt mới, giữ câu trả lời top hit của từng tool call.
AnswerGuard giữ LLMTextFrame tới cuối phản hồi và chỉ chuyển câu FAQ đã lấy sang TTS:
bỏ backtick/dòng URL nguồn, giữ nguyên tùy chọn lệnh và điều kiện. Lời dẫn trước tool
không được đọc thành câu trả lời. Chào, cảm ơn, từ chối và hỏi lại dùng mẫu cố định.
Vì đọc sát FAQ và đợi hoàn tất phản hồi, câu trả lời ít linh hoạt và có thể chậm hơn.

Guard chặn kiến thức LLM thêm ngoài nguồn; không tự sửa STT hoặc chọn nhầm mục KB.
Nếu hit sai ý định, vẫn có thể trả lời sai ý người dùng, như lỗi gitignore lần đầu.

| Tình huống | Xử lý/giới hạn |
| --- | --- |
| Không có tài liệu | Mẫu từ chối, không phát kiến thức model tự sinh |
| Query mơ hồ | Có thể hỏi lại bằng mẫu cố định; không bảo đảm nhận ra mọi lỗi STT |
| Ngắt lời bot | interruptions=true; false dùng AlwaysUserMuteStrategy |
| API 401/429/timeout | check --online chẩn đoán; runtime dùng xử lý provider/Pipecat, chưa có fallback riêng |
| Im lặng lâu | Chưa cài nhắc/timeout riêng; Disconnect khi xong |
| Tool cycle | V4 đổi tool_choice trong handler để kết thúc bắt buộc tra cứu; test cả hit/miss |

Phiên v2 bỏ tool một lần nên từ chối commit. V3 thiếu chuyển tool_choice trên context
upstream nên lặp gọi tool, hai phiên bị hủy. Không tính các phiên lỗi này là đo thành công.
V4 đã kiểm chứng lại qua micro và API; giữ bằng chứng trước sửa thay vì thay kết quả cũ.

## 4. Thí nghiệm tuning

Retrieval offline trên 26 câu: ngưỡng 0.1 đạt 25/26, 0.2 đạt 26/26, 0.4 đạt 25/26.
Giữ 0.2. Bộ eval đã dùng chọn ngưỡng nên chưa phải tập kiểm tra độc lập.
[Số liệu](report/retrieval.json).

Vòng v4 hỏi cùng 5 chủ đề: trạng thái, commit, tạo nhánh, conflict, ngoài phạm vi giá vàng.
Dừng server cũ trước khi đổi profile, cùng cổng 7871 và cùng prompt/KB/revision.
Mẫu lặp conflict của baseline được giữ riêng, không thay lần đầu.

| Profile | VAD stop/tokens/TTS speed | Đúng lần đầu | Mean VAD → bot server | p90 | Mean turn-end → bot server | Session |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| baseline | 0.2/300/1.0 | 5/5 | 5.239s | 6.173s | 3.569s | 68aeda28 |
| patient | 0.6/300/1.0 | 5/5 | 5.640s | 6.587s | 3.250s | 0bc4daa8 |
| concise | 0.6/180/1.1 | 5/5 | 5.684s | 6.835s | 3.391s | a1645496 |

Chọn baseline: cùng 5/5 và mean theo ngừng nói VAD thấp nhất vòng này. Patient có mean
từ chốt lượt thấp hơn nhưng mốc đó bắt đầu sau thời gian chờ VAD/STT, không thay thế
phép đo từ ngừng nói. Người dùng xác nhận bot không trả lời khi họ chưa nói xong: 0/0/0.
Không suy ra số đó từ cờ interrupted của assistant.

[Toàn bộ mẫu, transcript trích và snapshot](report/tuning.json).
[Vòng trước sửa](report/tuning-before.json): baseline 4.771s, patient 4.424s (4/5),
concise 5.927s. Patient v1 có đoạn hai tab cùng kết nối; vòng mới đã chạy tách biệt.
Không bỏ lượt lỗi hoặc lẫn số liệu v1/v4. Mẫu nhỏ, thứ tự cố định, khác thời điểm và
biến động API/mạng không cho phép kết luận nhân quả hoặc ưu thế thống kê.

## 5. Đánh giá trước và sau

| Chỉ số | V1 | V4 lần đầu | Kết quả cuối chọn một lượt nói lại |
| --- | ---: | ---: | ---: |
| Đúng/từ chối phù hợp | 22/26 | 25/26 | 26/26 |
| Mean VAD → tiếng đầu server | 4.713s | 4.991s | 5.041s |
| p90 cùng method | 6.652s | 6.433s | 6.433s |
| Mean turn-end → tiếng đầu server | Chưa ghi | 3.288s | 3.313s |
| p90 turn-end → tiếng đầu server | Chưa ghi | 3.890s | 3.922s |

Mean tăng sau sửa; không tuyên bố cải thiện tốc độ. V4 giữ điều kiện switch, bỏ bổ sung
ngoài KB và trả lời đúng fetch/push, nhưng STT vẫn sai gitignore lần đầu.
Người thử yêu cầu chọn lượt nói lại đúng cho kết quả cuối; lưu cả kết quả lần đầu riêng.
[Ánh xạ 26 câu](report/voice-evaluation.json), [lần đầu](report/voice-evaluation-first-attempt.json),
[trước sửa](report/voice-evaluation-before.json).

## 6. Reproducibility, kiểm tra và bảo mật

Môi trường thu dữ liệu: Windows build 26300, Python 3.11.9, Pipecat 1.18.0; CPU báo
Intel64 Family 6 Model 170 Stepping 4, 10 bộ xử lý logic. Ngày 12/12/2026, GMT+7.
Chưa xác nhận loại micro/tai nghe và kết nối mạng; không thu định danh thiết bị vào báo cáo.

Cài python -m pip install -e ".[dev]"; dùng .env.example và key cục bộ.
[Runbook](docs/VOICE_RUNBOOK.md) hướng dẫn đo tuần tự, không mở nhiều tab cùng thu mic.
Khởi động Windows đã sửa banner Unicode bằng PYTHONIOENCODING=utf-8, có test cp1252.

Ruff và 91 test đạt; retrieval 26/26, submission-check đạt; hồi quy API riêng 26/26.
CI Ubuntu/Python 3.12 đã chạy thành công trên bản code 78b66b2: Ruff, 91 test, retrieval
26/26, submission-check và thống kê offline, không cần key thật.
[Run đã kiểm chứng](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions/runs/48970481574).
Workflow hỗ trợ push, PR và chạy thủ công; đối chiếu thêm trạng thái commit được nộp tại Actions.

.env, log nguyên phiên và audio/video được gitignore; test quét secret, file bị theo dõi
và dữ liệu report. Transcript lưu text/timestamp/metric, không ghi audio. Chỉ xuất câu hỏi
Git và metric cần chấm; snapshot allowlist không có key. Video demo lưu Drive, không commit.

## 7. Bonus C — latency observer và CLI

TurnLatencyObserver ghi UserStoppedSpeakingFrame và BotStartedSpeakingFrame, tính
khoảng cách bằng clock monotonic và ghi cả mốc wall-clock vào timing/transcript JSONL.
Loại lời chào, frame lặp; hủy phép đo nếu user nói tiếp hoặc có interruption trước khi bot
bắt đầu. UserBotLatencyObserver cũ đo từ im lặng ước lượng theo VAD, giữ method riêng.

voice-agent latency đọc glob Windows, transcript/timing hoặc report, xuất mean/p90/min/max
theo method. p90 dùng nearest rank. Loại trùng session/method/sample; bản sao mâu thuẫn,
NaN/âm/sai kiểu/JSON lỗi đều báo lỗi; không tạo mean=0 khi thiếu dữ liệu.

Đã kiểm chứng live và có metric thực của bộ 26 câu để tái lập:
voice-agent latency report/latency-evaluation.jsonl.
Kết quả cuối: VAD mean 5.041s/p90 6.433s; turn-end mean 3.313s/p90 3.922s.
Đây là số đo server, chưa gồm network/buffer phát tiếng client.
[Hướng dẫn, lệnh và đối chiếu trước/sau](docs/advanced/latency.md).
