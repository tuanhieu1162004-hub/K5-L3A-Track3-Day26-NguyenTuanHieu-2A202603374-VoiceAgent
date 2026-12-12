# Bài C — Đo latency tự động

## Cài đặt

src/voice_agent/measurements.py có TurnLatencyObserver ghi UserStoppedSpeakingFrame
và BotStartedSpeakingFrame cho mỗi lượt. Khoảng thời gian tính bằng clock monotonic;
metric có cả user_turn_stopped_at và bot_started_at wall-clock để đối chiếu. Method
user_turn_end_to_bot_speech, trường turn_end_to_bot_speech_s.

Observer bỏ lời chào, chống đếm lặp frame qua nhiều processor và hủy phép đo khi user
nói tiếp hoặc có interruption trước khi bot bắt đầu. Metric ghi vào timing JSONL và
transcript JSONL với role=metric. Không chèn metric hồi tố vào transcript cũ.

UserBotLatencyObserver của Pipecat vẫn ghi method riêng:
pipecat_user_silence_to_bot_speech/server_speech_latency_s, bắt đầu từ im lặng ước lượng
VAD, gồm phần chờ VAD/STT. Không trộn hai method thành một mean.
Snapshot allowlist ghi revision/hash prompt/KB/cấu hình, không có key.

## CLI và dữ liệu thật

```powershell
voice-agent latency "logs/transcript-*.jsonl"
voice-agent latency "logs/timing-dca74b5e.jsonl" "logs/transcript-dca74b5e.jsonl"
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation.json --json
voice-agent latency report/voice-evaluation-v4-first-attempt.json
```

CLI offline không cần key, mở rộng glob trong Python để dùng được trên PowerShell.
Khi đọc báo cáo JSON, CLI lấy cả server_latency_sample và turn_latency_sample, thống kê
riêng hai method giống khi đọc transcript. CI chạy file JSONL của đủ cả hai observer.
Xuất mean/p90/min/max theo method. p90 nearest rank: vị trí ceil(0.9*n) trong dãy tăng.
Bản sao timing/transcript cùng session/method/sample chỉ tính một lần; giá trị mâu thuẫn
báo lỗi. JSON lỗi, âm, NaN/Infinity và sai kiểu đều báo lỗi; không có mẫu không tạo mean=0.
Không lấy hiệu timestamp user/assistant: timestamp assistant là cuối lượt, không phải tiếng đầu.

## Đối chiếu trước và sau

| Chỉ số trên 26 phản hồi đầu mỗi vòng | V1 | V4 | V5 |
| --- | ---: | ---: | ---: |
| Mean VAD → tiếng đầu server | 4.713s | 4.991s | 5.354s |
| p90 VAD → tiếng đầu server | 6.652s, tính lại từ mẫu cũ | 6.433s | 6.191s |
| Mean UserStoppedSpeakingFrame → BotStartedSpeakingFrame | Chưa ghi | 3.288s | 3.157s |
| p90 turn-end | Chưa ghi | 3.890s | 3.500s |
| Đúng/từ chối phù hợp | 22/26 | 25/26 | 26/26 |

Bản trước có metric VAD trong timing, chưa có observer turn-end và chưa có CLI.
Bản sau thêm metric turn-end trong transcript, CLI và artifact chọn từ log thật để tái lập.
V4/V5 đồng thời sửa STT/grounding, không dùng bảng để quy thay đổi tốc độ cho observer.
Mean VAD tăng sau sửa; không tuyên bố nhanh hơn. Hai method khác mốc bắt đầu.

V5 là một vòng mới đủ 26 câu trong cùng session dca74b5e, lấy phản hồi đầu của từng
chủ đề; một lượt phở lặp sau phản hồi từ chối đúng được giữ riêng.
V4 từng chọn retry gitignore cho kết quả cuối 26/26, nhưng phản hồi đầu vẫn 25/26;
kết quả có retry và metric v4 được lưu riêng, không thay thế v5.

Nguồn:
- report/voice-evaluation-before.json: v1.
- report/voice-evaluation-v4-first-attempt.json: phản hồi đầu v4.
- report/voice-evaluation-v4.json và report/latency-evaluation-v4.jsonl: bộ v4 chọn retry.
- report/voice-evaluation.json: phản hồi đầu v5.
- report/latency-evaluation.jsonl: đúng 52 metric thực của 26 lượt v5 cho hai method.

Kết quả CLI trên file metric v5:
```text
pipecat_user_silence_to_bot_speech: n=26, mean=5.354s, p90=6.191s, min=4.050s, max=6.552s
user_turn_end_to_bot_speech: n=26, mean=3.157s, p90=3.500s, min=2.421s, max=3.890s
```

report/observer-live-validation.json giữ phiên kiểm chứng v2 đầu tiên có hai method,
cả lượt commit bị từ chối và retry. Vòng tuning đầy đủ v5: report/tuning.json.
Các số đo là ở server, chưa gồm truyền mạng/buffer phát âm thanh phía trình duyệt.
Không có audio gốc để đo riêng trễ nghe được hoặc suy ra WER.

## Kiểm tra và giới hạn

tests/test_latency.py kiểm tra phân vị, wildcard, loại trùng, tách method, lỗi và CLI.
tests/test_measurements.py kiểm tra greeting, frame lặp, interruption, clock và metric
trong transcript. tests/test_report_consistency.py kiểm tra thống kê, lưu kết quả v4
có retry cùng điểm đầu, và vòng v5 dùng một session không thay lượt đầu bằng retry.
Không dùng giá trị unit test làm số liệu thực.

Có code, test mới, số đo thực trước/sau và lệnh tái lập. Mẫu ít, bộ câu đã được luyện,
các vòng khác thời điểm nên chưa chứng minh ưu thế nhân quả/khả năng tổng quát.
Điểm bonus do người chấm quyết định, tối đa 10; tổng điểm bài tối đa 100.
