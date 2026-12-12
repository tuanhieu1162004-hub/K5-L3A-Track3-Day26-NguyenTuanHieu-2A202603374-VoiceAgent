# Bằng chứng bonus C — đo latency tự động

Bài chọn: C. Theo [đề nâng cao](../docs/advanced/README.md), chỉ cần ít nhất một bài;
code, test mới, cập nhật kiến trúc và số liệu trước/sau là các phần cần có.
Không cần làm thêm D để đủ số lượng. Điểm bonus do người chấm quyết định, tối đa 10.

| Yêu cầu | Bằng chứng |
| --- | --- |
| Observer ghi UserStoppedSpeakingFrame và BotStartedSpeakingFrame | [measurements.py](../src/voice_agent/measurements.py), build_turn_latency_observer |
| Tính latency mỗi lượt và ghi vào transcript JSONL | SessionMeasurements._write_metric; metric có role=metric, method và hai mốc thời gian |
| CLI in mean/p90 từ transcript | [latency.py](../src/voice_agent/latency.py), lệnh voice-agent latency |
| Test mới | [test_measurements.py](../tests/test_measurements.py), [test_latency.py](../tests/test_latency.py), [test_report_consistency.py](../tests/test_report_consistency.py) |
| Cập nhật kiến trúc | [ARCHITECTURE.md, mục 7](../ARCHITECTURE.md#7-bonus-c--observer-và-cli) |
| Số liệu thật trước/sau | [EVALUATION.md, mục 4](../docs/EVALUATION.md#4-trước-và-sau-sửa), [hướng dẫn bài C](../docs/advanced/latency.md) |
| Có thể tái lập sau clone | [52 metric của 26 phản hồi đầu](latency-evaluation.jsonl), [báo cáo JSON](voice-evaluation.json) |

## Kiểm chứng từ dữ liệu micro thật

Vòng v5 có 26 phản hồi đầu được chọn từ session dca74b5e. Method đúng hai frame của đề
có mean **3.157s**, p90 **3.500s**. Method VAD riêng có mean **5.354s**, p90 **6.191s**.
Hai cách đo khác mốc bắt đầu nên không trộn số liệu. Các số đo là phía server, chưa
gồm mạng/buffer phát âm thanh ở trình duyệt.

```powershell
voice-agent latency "logs/transcript-dca74b5e.jsonl"
voice-agent latency "logs/timing-dca74b5e.jsonl" "logs/transcript-dca74b5e.jsonl"
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation.json --json
```

Hai lệnh đầu dùng log cục bộ và có cả lượt phở nói lại, nên mỗi method có 27 mẫu.
Hai lệnh sau dùng đúng 26 phản hồi đầu trong báo cáo. CLI đọc cả hai observer từ JSON
và JSONL, loại trùng khi đọc kết hợp; không suy latency từ timestamp kết thúc câu bot.

V1 chưa có method turn-end, không tạo số đo hồi tố. Bảng trước/sau trong EVALUATION.md
giữ đúng các vòng đã thu. Không dùng unit test làm dữ liệu micro hoặc tuyên bố observer
làm bot nhanh hơn. Log nguyên phiên, key và media không được commit.

## Kiểm tra tự động

Toàn bộ 98 test và Ruff đã đạt local. CI kiểm tra thống kê trực tiếp trên JSONL chứa cả
hai method. Test đối chiếu JSON/JSONL bảo đảm cùng 26 mẫu, cùng mean/p90 và loại trùng.
Trạng thái commit cuối: [GitHub Actions](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions).
