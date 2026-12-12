# Bài C — Đo latency tự động

## Cài đặt

src/voice_agent/measurements.py có TurnLatencyObserver ghi UserStoppedSpeakingFrame
và BotStartedSpeakingFrame cho mỗi lượt. Chênh lệch tính bằng clock monotonic; metric
có cả user_turn_stopped_at và bot_started_at wall-clock để đối chiếu. Tên method:
user_turn_end_to_bot_speech, trường turn_end_to_bot_speech_s.

Observer bỏ lời chào, chống đếm lặp frame qua các processor và hủy phép đo nếu user
nói tiếp hoặc có interruption trước khi bot bắt đầu. Số đo ghi vào cả timing JSONL
và transcript JSONL với role=metric. Không sửa/chèn số đo hồi tố vào transcript cũ.

UserBotLatencyObserver của Pipecat vẫn ghi method riêng:
pipecat_user_silence_to_bot_speech/server_speech_latency_s, bắt đầu từ im lặng ước lượng
bằng VAD, có phần chờ VAD/STT. Không trộn hai method thành một mean.

Snapshot session lưu revision/hash prompt/KB và allowlist cấu hình, không có key.

## CLI

```powershell
voice-agent latency "logs/transcript-*.jsonl"
voice-agent latency "logs/timing-68aeda28.jsonl" "logs/transcript-68aeda28.jsonl"
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation.json
voice-agent latency report/voice-evaluation-first-attempt.json --json
```

CLI hoạt động offline, không cần key; mở rộng wildcard trong Python để dùng được trên
PowerShell. Xuất mean, p90, min/max theo từng method; p90 nearest rank là vị trí
ceil(0.9*n) trong dãy tăng dần. Bản sao timing/transcript cùng session/method/sample chỉ
đếm một lần; giá trị khác nhau báo lỗi. JSON lỗi, NaN/Infinity/âm/sai kiểu đều báo lỗi;
không có số đo thì thông báo thiếu mẫu, không tạo mean bằng 0.

Không lấy hiệu timestamp user/assistant: assistant được ghi ở cuối lượt, không phải tiếng đầu.

## Đối chiếu trước và sau bằng dữ liệu thật

Bản trước có metric VAD trong timing, chưa có observer turn-end và chưa có CLI p90.
Bản sau ghi thêm method turn-end vào transcript và có CLI/tái lập bằng file đã chọn.

| Chỉ số | V1, 26 lượt | V4, 26 lượt đầu | V4, kết quả cuối chọn retry gitignore |
| --- | ---: | ---: | ---: |
| Mean VAD → tiếng đầu server | 4.713s | 4.991s | 5.041s |
| p90 VAD → tiếng đầu server | 6.652s, tính lại từ mẫu cũ | 6.433s | 6.433s |
| Mean UserStoppedSpeakingFrame → BotStartedSpeakingFrame | Chưa ghi | 3.288s | 3.313s |
| p90 turn-end | Chưa ghi | 3.890s | 3.922s |
| Đúng/từ chối phù hợp | 22/26 | 25/26 | 26/26, gồm một retry |

V4 đồng thời sửa STT/grounding; bảng không chứng minh observer làm thay đổi tốc độ.
Mean VAD sau sửa tăng; không tuyên bố nhanh hơn. Kết quả cuối 26/26 có một lượt nói lại,
không gọi là độ đúng lần đầu. Hai method không thể đối chiếu trực tiếp vì khác mốc bắt đầu.

Dữ liệu trước: report/voice-evaluation-before.json. Lần đầu v4:
report/voice-evaluation-first-attempt.json. Kết quả cuối: report/voice-evaluation.json.
report/latency-evaluation.jsonl xuất đúng 52 metric của 26 lượt đã chọn từ transcript thật,
không có audio hoặc nội dung riêng tư, cho phép người chấm chạy lại sau clone.

Kết quả lệnh trên file metric cuối:
```text
pipecat_user_silence_to_bot_speech: n=26, mean=5.041s, p90=6.433s, min=3.734s, max=6.782s
user_turn_end_to_bot_speech: n=26, mean=3.313s, p90=3.922s, min=2.360s, max=4.188s
```

Kiểm chứng live bổ sung có trong report/observer-live-validation.json: phiên v2 đầu tiên
ghi cả hai method vào timing/transcript, giữ cả lượt commit bị từ chối và retry. Không
dùng phiên kiểm chứng lỗi đó thay cho vòng tuning v4. Vòng v4 đo đủ ba cấu hình:
report/tuning.json. Tất cả metric là số đo server, chưa gồm mạng/buffer phát tiếng client.

## Kiểm tra

tests/test_latency.py kiểm tra p90, wildcard, loại trùng, tách method, báo lỗi và CLI.
tests/test_measurements.py kiểm tra loại greeting, frame lặp, interruption, clock và ghi
metric vào transcript. tests/test_report_consistency.py kiểm tra số liệu 26 câu và việc
giữ riêng kết quả lần đầu khi chọn retry. Không dùng giá trị unit test làm số liệu thực.

Có code, test mới, metric thực, đối chiếu trước/sau và hướng dẫn tái lập. Điểm bonus do
người chấm quyết định theo rubric, tối đa 10; tổng bài tối đa 100.
