# Git Buddy — Architecture Record

Nguyễn Tuấn Hiếu — 2A202603374 — L3A — cá nhân.

Bản cuối **grounded_faq_v5** đã hỏi đủ 26 câu micro trong cùng một phiên, đạt 26/26
phản hồi đầu đúng KB/từ chối phù hợp. Đã đo lại ba cấu hình cùng revision và hash
prompt/KB. [Đánh giá chi tiết](docs/EVALUATION.md), [báo cáo](report/README.md).

## 1. System overview

Người dùng mục tiêu: người mới học Git. KB có 20 mục diễn giải từ nguồn Git chính thức,
URL nguồn từng mục. Không gồm giá vàng, thời tiết, học phí, billing GitHub hoặc rebase nâng cao.

```mermaid
flowchart LR
    Mic --> WebRTC --> STT
    STT --> UA["User aggregator + Silero VAD"]
    UA --> Tracker["Theo dõi lượt"] --> LLM
    LLM <--> Tool["search_knowledge"]
    Tool <--> KB["FAQ Git"]
    LLM --> Guard["Kiểm tra nội dung theo KB"] --> TTS --> Out["WebRTC / loa"]
    Out --> AA["Assistant aggregator"]
    UA --> Transcript["Transcript JSONL"]
    AA --> Transcript
    UA -.-> Observer["Hai latency observer"]
    Out -.-> Observer
    Observer --> Transcript
```

Transport mặc định localhost:7860/client; các vòng kiểm thử cuối dùng cổng 7871.
STT đổi tiếng nói thành chữ; aggregator/VAD chốt lượt; LLM chọn query; tool tìm nguồn;
guard giữ câu FAQ; TTS đọc nội dung. Assistant aggregator lưu lịch sử và đưa kết quả
tool upstream về LLM. Lời chào cố định đi thẳng tới TTS. Mã: src/voice_agent/bot.py.

## 2. Cấu hình chốt baseline

| Thành phần | Provider/model | Tham số |
| --- | --- | --- |
| STT | OpenAI/gpt-4o-transcribe | vi; STT_PROMPT thuật ngữ Git, phân biệt gitignore/init |
| LLM | OpenAI/gpt-4.1-mini | temperature=0.3; max_tokens=300 |
| TTS | OpenAI/gpt-realtime-2.1-mini | voice=marin; speed=1.0 |
| VAD | Silero | stop_secs=0.2; confidence=0.7; interruptions=true |
| Retrieval | Từ khóa unigram/bigram, chuẩn hóa dấu, IDF | top_k=3; min_score=0.2 |

Tên Git Buddy, persona và greeting được tùy chỉnh trong .env.example. .env chỉ lưu
cục bộ. STT glossary bổ sung .gitignore/Git ignore, tracked file và các lệnh Git,
yêu cầu chép đúng tiếng nghe được, không đoán đổi lệnh hoặc thêm tiếng khi im lặng.
Đây là gợi ý nhận dạng, không bảo đảm mọi audio đều được nghe đúng.

profiles/ có baseline/patient/concise; scripts/run-profile.ps1 đặt biến môi trường rồi
khôi phục khi kết thúc. Snapshot ghi revision, phiên bản Pipecat, hash STT/system prompt,
KB và allowlist tham số; không ghi key, endpoint riêng hoặc toàn bộ environment.

## 3. Grounding và failure policy

Tool search_knowledge trả found và top hit vượt ngưỡng; ưu tiên heading.
Lần suy luận đầu cho câu hỏi kiến thức phải gọi tool. Handler đặt tool_choice=none
trên context dùng chung trước callback để kết thúc vòng tra cứu. Lượt upstream từ
assistant aggregator không đi qua tracker nằm trước LLM.

GroundingState giữ câu FAQ của top hit trong lượt và xóa dữ liệu nguồn ở lượt mới.
AnswerGuard đợi hết LLMTextFrame rồi chỉ phát câu FAQ: bỏ backtick/dòng URL nguồn, giữ
nguyên tùy chọn lệnh và điều kiện. Lời dẫn trước tool không đọc thành kiến thức.
Chào, cảm ơn, hỏi rõ và từ chối có mẫu cố định. Đánh đổi là phản hồi ít linh hoạt,
có thể tăng thời gian chờ do đợi toàn bộ câu trả lời LLM.

V5 chặn hit hướng dẫn git init khi câu nói hỏi về theo dõi file: hỏi người dùng đang
hỏi khởi tạo kho hay gitignore, thay vì đọc sai chủ đề. Không đổi transcript hoặc
tự sửa git init thành gitignore. Nếu truy xuất đúng gitignore thì vẫn trả lời FAQ.
Unit test dùng cả lỗi STT đã quan sát và câu init hợp lệ để tránh chặn nhầm.

| Tình huống | Xử lý/giới hạn |
| --- | --- |
| Không có nguồn | Mẫu từ chối; không phát kiến thức model tự sinh |
| STT mơ hồ | Có thể hỏi rõ; guard không phát hiện được mọi loại lỗi STT |
| Theo dõi file nhưng hit init | Hỏi rõ ý định; không suy đoán đổi tên lệnh |
| Ngắt lời bot | interruptions=true; false dùng AlwaysUserMuteStrategy |
| API 401/429/timeout | check --online chẩn đoán; xử lý provider/Pipecat, chưa có fallback riêng |
| Im lặng lâu | Chưa cài nhắc/timeout riêng; Disconnect khi xong |

V2 từng bỏ gọi tool; V3 từng lặp tool do xử lý context upstream thiếu bước chuyển
tool_choice. Các phiên lỗi được giữ trong phân tích, không chấm là tuning thành công.
V4 có lỗi gitignore đầu tiên do STT. V5 đã được hỏi lại đủ bộ và đạt 26/26 trong vòng mới.
Không suy rộng kết quả đó thành độ chính xác tuyệt đối cho mọi người nói/câu hỏi.

## 4. Tuning có số liệu

Retrieval: ngưỡng 0.1 đạt 25/26, 0.2 đạt 26/26, 0.4 đạt 25/26; giữ 0.2.
[Số liệu](report/retrieval.json). Tập eval đã dùng chọn ngưỡng, chưa phải tập độc lập.

Vòng v5 đo cùng 5 chủ đề: status, commit, tạo nhánh, conflict, giá vàng ngoài phạm vi.
Dừng server cũ trước khi đổi cấu hình, cùng cổng 7871; cùng hash prompt/KB và revision.

| Profile | VAD stop/tokens/TTS speed | Đúng trong phiên chính | Mean VAD → bot server | p90 | Mean turn-end → bot server | Session |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| baseline | 0.2/300/1.0 | 5/5 | 5.305s | 6.488s | 3.122s | dca74b5e |
| patient | 0.6/300/1.0 | 5/5 | 6.296s | 6.972s | 3.303s | 5f779413 |
| concise | 0.6/180/1.1 | 5/5 | 5.598s | 6.246s | 2.950s | 4a2902ac |

Chọn baseline: cùng 5/5 và mean VAD → tiếng đầu thấp nhất trong các phiên chính.
Concise có turn-end thấp hơn nhưng mốc đó bỏ qua khoảng trước khi aggregator chốt lượt.

Baseline lấy chủ đề 3, 5, 9, 13, 21 từ phiên đủ 26 câu; patient đủ 5 câu trong một phiên.
Concise có phiên 4258c986 dừng sau 2 câu trước khi chạy phiên đủ 5. Giữ cả dữ liệu cũ;
nếu lấy lần hỏi đầu quan sát được của mỗi chủ đề, concise mean=6.192s, p90=6.936s,
vẫn không đổi lựa chọn baseline. Không gọi phiên concise chính là lần đầu người dùng
từng hỏi 5 chủ đề đó. [Toàn bộ mẫu/snapshot](report/tuning.json).

[Vòng v4](report/tuning-v4.json), [vòng v1](report/tuning-before.json) giữ riêng.
V1 patient có đoạn hai tab cùng kết nối; các vòng sau chạy tuần tự.
Số mẫu nhỏ, thứ tự cố định, mạng/API biến động; không kết luận nhân quả/ưu thế thống kê.
Quan sát bot trả lời trước khi user nói xong được ghi riêng trong report, không suy ra
từ cờ assistant interrupted. Người thử xác nhận không có ở cả ba cấu hình v5: 0/0/0.

## 5. Đánh giá trước và sau

| Chỉ số của 26 phản hồi đầu mỗi vòng | V1 | V4 | V5 |
| --- | ---: | ---: | ---: |
| Đúng/từ chối phù hợp | 22/26 | 25/26 | 26/26 |
| Mean VAD → bot server | 4.713s | 4.991s | 5.354s |
| p90 VAD → bot server | 6.652s | 6.433s | 6.191s |
| Mean turn-end → bot server | Chưa ghi | 3.288s | 3.157s |
| p90 turn-end → bot server | Chưa ghi | 3.890s | 3.500s |

Mean VAD tăng; không tuyên bố pipeline nhanh hơn. V5 giữ đúng câu KB, nhận Git ignore
ở câu 20 và trả lời đúng trong vòng mới. V4 từng chọn retry gitignore cho kết quả cuối
26/26, nhưng lần đầu vẫn 25/26; lưu riêng và không dùng thay cho bằng chứng v5.

[26 câu v5](report/voice-evaluation.json) trong cùng session, không thay lượt đầu bằng retry.
STT còn sai vài chữ ở fetch, phở, học phí, rebase; từ chối ngoài phạm vi phù hợp không
chứng minh STT nhận chính xác toàn bộ tên lệnh. Người thử đã luyện bộ câu này.

## 6. Kiểm tra, tái lập và bảo mật

Windows build 26300, Python 3.11.9, Pipecat 1.18.0; CPU báo Intel64 Family 6 Model 170
Stepping 4, 10 bộ xử lý logic. Dữ liệu thu ngày 12/12/2026, GMT+7. Chưa xác nhận loại
micro/tai nghe và kết nối mạng; không thu định danh thiết bị cá nhân vào báo cáo.

Cài python -m pip install -e ".[dev]"; cấu hình .env từ .env.example, điền key cục bộ.
[Runbook](docs/VOICE_RUNBOOK.md), [26 câu đầy đủ](docs/VOICE_EVALUATION.md).
Windows banner Unicode khi redirect đã sửa bằng PYTHONIOENCODING=utf-8, có test cp1252.

Ruff và 98 test đạt local; retrieval và API văn bản đều 26/26. CI Ubuntu/Python 3.12
chạy lint, test, retrieval, submission-check, thống kê offline; không dùng key thật.
[Trạng thái commit nộp](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions).
Workflow có trigger push, PR, chạy thủ công. Chỉ xác nhận CI xanh khi có run thành công.

.env, key, audio/video và log nguyên phiên được gitignore. Test quét secret, file theo dõi
và artifact. Report chỉ xuất câu hỏi Git, câu trả lời và metric cần chấm; snapshot allowlist
không có key. Video lưu Drive. Không có audio gốc để chấm WER hoặc độ rõ TTS.

## 7. Bonus C — observer và CLI

TurnLatencyObserver ghi UserStoppedSpeakingFrame và BotStartedSpeakingFrame, tính
khoảng thời gian bằng clock monotonic, lưu cả mốc wall-clock vào timing/transcript JSONL.
Bỏ lời chào/frame lặp, hủy phép đo nếu user nói tiếp hoặc interruption trước khi bot nói.
Observer Pipecat cũ đo từ im lặng ước lượng VAD và dùng method riêng.

voice-agent latency hỗ trợ glob Windows và JSONL/report, xuất mean/p90/min/max theo
method; p90 nearest rank. Loại trùng session/method/sample; bản sao mâu thuẫn, âm,
NaN, Infinity, sai kiểu, JSON lỗi đều báo lỗi; không tạo mean=0 khi thiếu dữ liệu.
Không lấy hiệu timestamp kết thúc hội thoại để suy tiếng đầu.

Bộ 26 v5 có metric thực: VAD mean=5.354s/p90=6.191s; turn-end mean=3.157s/p90=3.500s.
Chạy lại: voice-agent latency report/latency-evaluation.jsonl.
Chưa gồm network/buffer phát tiếng client. [Code, test, trước/sau](docs/advanced/latency.md).
