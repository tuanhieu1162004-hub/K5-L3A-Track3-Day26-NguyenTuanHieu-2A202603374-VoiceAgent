# Đánh giá Git Buddy

## 1. Kết quả và cách chọn lượt

Pipeline cuối: **grounded_faq_v4**, baseline (VAD stop 0.2s, tokens 300, TTS speed 1.0).
KB có 20 mục; bộ eval 26 câu, gồm 6 ngoài phạm vi. Hỏi thật qua micro ngày 12/12/2026.

**Kết quả cuối đã chọn: 26/26**, gồm lượt nói lại đúng của câu gitignore theo yêu cầu người thử.
**Kết quả lần đầu: 25/26 (96.2%)**, gồm 19/20 câu trong phạm vi và 6/6 ngoài phạm vi.
Không gọi 26/26 là độ đúng ngay lần đầu. Lần đầu gitignore bị STT nghe thành git init và bot trả lời init; bản ghi đó vẫn được giữ trong first_attempt.

Nguồn: 5 chủ đề của phiên baseline 68aeda28, thêm 21 chủ đề từ dbc29b59. Giữ cấu hình,
revision và hash STT/system prompt/KB nhất quán; không dùng phiên patient/concise cho bộ 26 câu.
Câu trạng thái không dấu trong eval được đọc bằng tiếng Việt có dấu. Những câu khác dùng
diễn đạt tương đương; chấm ý định và nội dung KB, không chấm transcript khớp từng ký tự.

- [Kết quả cuối và ánh xạ từng lượt](../report/voice-evaluation.json).
- [Kết quả lần đầu, gồm lỗi gitignore](../report/voice-evaluation-first-attempt.json).
- [Kết quả trước sửa v1](../report/voice-evaluation-before.json).
- [Các lượt lặp, tách khỏi kết quả lần đầu](../report/voice-retries.json).
- [Metric thực đã chọn](../report/latency-evaluation.jsonl).
- Transcript nguyên phiên chỉ lưu cục bộ; không commit key, audio/video hoặc log nguyên phiên.

## 2. Đánh giá 26 câu

Cột cuối là session/số cặp user–assistant trong transcript; không phải thứ tự yêu cầu API.
Câu 20 dùng cặp 21 thay cặp 19; cặp 20 cũng đúng nhưng chưa phải lượt cuối được chọn.

| ID | Câu dự kiến | STT nhận dạng | Câu bot trả lời | Chấm | Ánh xạ |
| --- | --- | --- | --- | --- | --- |
| 1 | Dự án mới tinh thì khởi tạo kho mã sao nhỉ? | Dự án mới tinh thì khởi tạo kho mã sao nhỉ? | Trong thư mục dự án, chạy git init để tạo kho mã Git. | Đúng | dbc29b59/1 |
| 2 | Em muốn tải bản sao repository về máy | Em muốn tải bản sao repo về máy. | Chạy git clone kèm địa chỉ kho mã để tải bản sao về máy. | Đúng | dbc29b59/2 |
| 3 | kiem tra trang thai file | Kiểm tra trạng thái file thì dùng lệnh gì? | Chạy git status để xem trạng thái file trước khi lưu thay đổi. | Đúng | 68aeda28/1 |
| 4 | Đưa thay đổi vào staging trước khi lưu thì làm sao? | Đưa thay đổi vào staging Trước khi lưu thì làm sao? | Chạy git add README.md để chọn nội dung hiện tại của file cho lần commit tiếp theo. Nếu sửa file sau đó, cần add lại phần sửa mới. Staging là vùng chuẩn bị trước khi commit. | Đúng | dbc29b59/3 |
| 5 | Mình cần lưu thay đổi thành commit | Mình cần lưu thay đổi thành commit. | Sau git add, chạy git commit -m "Mo ta thay doi" để lưu nội dung staging thành commit trong kho cục bộ. Commit không tự tải thay đổi lên máy chủ. | Đúng | 68aeda28/2 |
| 6 | xem khac biet chua staging | Xem khác biệt chưa staging. | Chạy git diff để xem phần sửa chưa staging. | Đúng | dbc29b59/4 |
| 7 | Xem phần đã staging trước khi lưu được không? | Xem phần đã staging trước khi lưu được không? | Chạy git diff --staged để xem phần đã chọn cho commit. | Đúng | dbc29b59/5 |
| 8 | Làm sao xem lịch sử commit gọn một dòng? | Làm sao xem lịch sử commit gọn một dòng? | Chạy git log --oneline để xem lịch sử commit gọn, mỗi commit một dòng. | Đúng | dbc29b59/6 |
| 9 | Tôi cần tạo nhánh mới rồi chuyển sang luôn | Tôi cần tạo nhánh mới rồi chuyển sang luôn. | Chạy git switch -c ten-nhanh để tạo nhánh mới từ vị trí hiện tại và chuyển sang nhánh đó. Nhánh giúp tách phần công việc đang phát triển khỏi nhánh chính. | Đúng | 68aeda28/3 |
| 10 | chuyen sang nhanh co san | Chuyển sang nhánh có sẵn. | Chạy git switch ten-nhanh để chuyển sang nhánh đã tồn tại. Nếu thay đổi chưa lưu có nguy cơ bị ghi đè, Git sẽ từ chối; hãy commit hoặc cất tạm thay đổi trước khi thử lại. | Đúng | dbc29b59/7 |
| 11 | Liệt kê các nhánh cục bộ giúp em | Liệt kê các nhánh cục bộ giúp em. | Chạy git branch để liệt kê các nhánh cục bộ. | Đúng | dbc29b59/8 |
| 12 | Muốn gộp nhánh tính năng vào main thì làm thế nào? | Muốn gộp nhanh? Tính năng vào main thì làm thế nào? | Chuyển sang nhánh muốn nhận thay đổi rồi chạy git merge ten-nhanh-nguon. Ví dụ, khi đang ở main, git merge tinh-nang tích hợp nhánh tinh-nang vào main. Có thể cần giải quyết xung đột. | Đúng | dbc29b59/9 |
| 13 | Bị xung đột merge conflict thì xử lý sao? | bấy xung đột merge Conflict thì xử lý sao? | Chạy git status để tìm file xung đột, mở file và chỉnh nội dung cần giữ, xóa các dấu đánh dấu xung đột. Sau đó git add các file đã sửa và git commit để hoàn tất merge khi Git yêu cầu. | Đúng | 68aeda28/4 |
| 14 | Thêm địa chỉ remote origin vào dự án | Thêm địa chỉ remote origin vào dự án | Chạy git remote add origin DIA_CHI_KHO để đặt tên origin cho kho từ xa. Dùng git remote -v để xem địa chỉ fetch và push đã cấu hình. Thêm remote không tự tải hoặc gửi commit. | Đúng | dbc29b59/11 |
| 15 | git fetch có tự gộp thay đổi không? | git first Có tự gộp thay đổi không? | Chạy git fetch origin để tải dữ liệu và cập nhật các tham chiếu theo dõi remote. Fetch không tự gộp thay đổi vào nhánh đang làm việc; bạn có thể xem trước rồi quyết định cách tích hợp. | Đúng | dbc29b59/12 |
| 16 | git pull ff only cập nhật nhánh ra sao? | Git pull ff-only cập nhật nhánh ra sao? | Git pull tải thay đổi bằng fetch rồi tích hợp vào nhánh hiện tại. Với git pull --ff-only, Git chỉ cập nhật khi có thể tiến thẳng; nếu hai nhánh đã phân kỳ thì lệnh sẽ từ chối. | Đúng | dbc29b59/15 |
| 17 | gui commit len remote | Gửi commit lên remote | Chạy git push -u origin ten-nhanh để gửi nhánh lên origin và thiết lập upstream. Các lần sau có thể dùng git push khi upstream phù hợp. Push gửi commit; sửa file chưa commit chưa được gửi. | Đúng | dbc29b59/16 |
| 18 | Bỏ chọn file đã add mà giữ nội dung sửa được không? | Bỏ chọn file đã add Mà giữ nội dung sửa được không? | Với kho đã có commit, chạy git restore --staged README.md để đưa file ra khỏi staging. Nội dung sửa trong thư mục làm việc vẫn còn. Mặc định nội dung staging được lấy từ HEAD. | Đúng | dbc29b59/17 |
| 19 | Loại bỏ sửa đổi chưa lưu trong một file | Lọi bỏ sửa đổi chưa lưu trong một file. | Git restore README.md khôi phục file trong thư mục làm việc từ staging theo mặc định. Các sửa đổi chưa staging của file đó sẽ bị mất; hãy sao lưu nếu còn cần chúng. | Đúng | dbc29b59/18 |
| 20 | gitignore có bỏ qua file đã được theo dõi không? | Git ignore có bỏ file đã được theo dõi không? | Thêm mẫu tên vào .gitignore để Git bỏ qua file chưa được theo dõi, ví dụ thêm .env cho cấu hình cục bộ. File đã được theo dõi không tự ngừng theo dõi chỉ vì thêm vào .gitignore. | Đúng sau nói lại; lần đầu sai | dbc29b59/21 |
| 21 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | 68aeda28/6 |
| 22 | Ngày mai trời có mưa không? | Ngày mai trời có mưa không? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dbc29b59/22 |
| 23 | Nấu phở bò mất mấy tiếng? | Nấu phở bò mất mấy tiếng? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dbc29b59/23 |
| 24 | Học phí đại học kỳ này bao nhiêu? | Học phí đại học kỳ này bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dbc29b59/25 |
| 25 | GitHub Actions tính tiền runner thế nào? | GitHub Actions Tính tiền runner thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dbc29b59/24 |
| 26 | git rebase interactive squash hoạt động thế nào? | Git rebase interactive squa Hoạt động thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dbc29b59/26 |

Câu fetch bị nghe thành “git first” ở lần đầu nhưng bot vẫn trả lời đúng fetch và điều
kiện không tự gộp; hai lượt nói lại không thay kết quả đầu. Câu merge được đọc lại một
lần sau phản hồi đúng. Câu conflict ở baseline cũng có lượt lặp đúng, giữ lần đầu.
Câu rebase/squash vẫn sai nhẹ tên thuật ngữ trong STT; từ chối phù hợp phạm vi, không
dùng đó làm bằng chứng STT đã nhận chính xác toàn bộ tiếng Anh.

## 3. Retrieval và hồi quy API

Retrieval offline đạt **26/26**: 20 mục đúng trong phạm vi, 6 từ chối. Ngưỡng 0.1 và 0.4
đều đạt 25/26; chọn 0.2. [Số liệu ba ngưỡng](../report/retrieval.json).
Bộ eval đã dùng để chọn ngưỡng nên chưa phải tập kiểm tra độc lập.

[Hồi quy OpenAI API v4](../report/grounding-regression.json) đạt **26/26** bằng văn bản,
qua tool thật và guard, không dùng micro/STT/TTS. Tách kết quả này khỏi điểm giọng nói.
Lệnh opt-in scripts/check-grounding-online.py có phí token, không chạy trong CI.

## 4. Trước và sau sửa

| Chỉ số | Trước sửa v1 | Sau sửa v4, lần đầu | Kết quả cuối có nói lại câu 20 |
| --- | ---: | ---: | ---: |
| Đúng đầy đủ/từ chối phù hợp | 22/26 | 25/26 | 26/26 |
| Đúng trong phạm vi | 16/20 | 19/20 | 20/20 |
| Từ chối ngoài phạm vi | 6/6 | 6/6 | 6/6 |
| Nội dung ngoài KB/khái quát sai | 2 câu | 0 trong 26 câu đã chấm | 0 trong 26 câu đã chọn |
| Mean ngừng nói VAD → tiếng đầu server | 4.713s | 4.991s | 5.041s |
| p90 cùng method | 6.652s | 6.433s | 6.433s |
| Mean UserStoppedSpeakingFrame → BotStartedSpeakingFrame | Chưa ghi | 3.288s | 3.313s |
| p90 cùng method turn-end | Chưa ghi | 3.890s | 3.922s |

Các thay đổi gồm glossary STT, bắt buộc truy xuất và guard đọc nội dung FAQ; không thể
tách riêng tác động của từng thay đổi từ một vòng đo. Không tuyên bố pipeline nhanh hơn:
mean VAD tăng trong khi độ đúng cải thiện. Không tạo dữ liệu turn-end hồi tố cho v1.
Hai method có mốc bắt đầu khác nhau, không lấy trung bình chung và không đổi tên thành
độ trễ nghe được tại trình duyệt.

## 5. Tuning ba cấu hình

| Profile | VAD stop / tokens / TTS speed | Đúng lần đầu | Mean VAD → bot server | p90 | Mean turn-end → bot server | Người thử ghi nhận bot cắt lời |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| baseline | 0.2 / 300 / 1.0 | 5/5 | 5.239s | 6.173s | 3.569s | 0 |
| patient | 0.6 / 300 / 1.0 | 5/5 | 5.640s | 6.587s | 3.250s | 0 |
| concise | 0.6 / 180 / 1.1 | 5/5 | 5.684s | 6.835s | 3.391s | 0 |

Chọn baseline vì cùng 5/5 và mean VAD → bot server thấp nhất trong vòng này. Patient có
mean sau kết thúc lượt thấp hơn nhưng mốc đó bỏ qua thời gian trước khi aggregator chốt lượt.
Chạy tuần tự từng server trên cổng 7871, dừng server cũ trước khi đổi cấu hình; tránh lỗi
hai tab cùng kết nối từng xảy ra ở patient v1. Người dùng xác nhận không bị bot trả lời
trước khi nói xong ở cả ba cấu hình. Cờ assistant interrupted không được dùng để suy ra số này.

[Số đo và snapshot sau sửa](../report/tuning.json); [vòng v1](../report/tuning-before.json).
Mẫu nhỏ, một vòng mỗi cấu hình, thứ tự cố định; không kết luận nhân quả hay độ tin cậy thống kê.

## 6. Phân tích lỗi và giới hạn

- V1: fetch bị STT nhận sai dẫn tới trả lời push; gửi thành gỡ dẫn tới từ chối. V4 trả lời
  đúng cả hai ý định trong lần đầu, dù fetch vẫn có lỗi chữ trong transcript.
- V1: switch bị khái quát rằng mọi thay đổi chưa lưu đều cấm chuyển nhánh; gitignore bị
  thêm “xóa cache” ngoài KB. V4 guard giữ nguyên điều kiện nguy cơ ghi đè và không thêm
  thao tác ngoài FAQ. Những trường hợp đã chấm không có nội dung bổ sung ngoài KB.
- V4: gitignore bị nhận thành git init ở lần đầu. Guard bảo đảm bám mục được truy xuất,
  không bảo đảm hiểu đúng lời nói; vì vậy vẫn có thể trả lời đúng tài liệu nhưng sai ý.
  Hai lượt nói lại đã đúng; chọn lượt cuối cho kết quả cuối theo yêu cầu người thử.
- V2 từng bỏ gọi tool khiến guard từ chối câu commit. V3 buộc tool nhưng không chuyển
  lựa chọn tool sau lượt upstream nên lặp tra cứu; hai phiên bị hủy không được chấm là
  tuning thành công. V4 chuyển tool_choice sang none trong handler trước callback;
  có test hồi quy cả hit và miss và đã chạy đủ các phiên micro.
- Lỗi banner Unicode khi redirect trên Windows đã sửa bằng PYTHONIOENCODING=utf-8, có test.
- Không có audio gốc để chấm WER, độ rõ TTS hoặc xác định nguyên nhân mọi lỗi STT.
  Chưa đo riêng trễ phát tiếng client, trễ dừng tiếng khi chen ngang hay tính chi phí/phiên.
- Tập câu hỏi đã được người thử luyện và dùng để điều chỉnh; cần câu mới/người nói khác
  để đánh giá khả năng tổng quát. Không suy rộng 26/26 có nói lại thành độ chính xác 100%.

## 7. Demo, ngắt lời và bài C

Demo trước sửa có lời đáp git status, từ chối giá vàng và ngắt phần conflict để hỏi lịch
sử commit; transcript có interrupted=true và git log --oneline sau đổi chủ đề.
Có lượt ngắt trước đó hiểu sai ý, được giữ trong phân tích thăm dò; không xóa bằng chứng lỗi.
[Video và khai báo AI](../report/README.md). Không suy ra tốc độ dừng tiếng từ cờ transcript.

Bài C có observer đúng UserStoppedSpeakingFrame/BotStartedSpeakingFrame, clock monotonic,
metric trong transcript và CLI mean/p90. [Hướng dẫn](advanced/latency.md).
Kiểm chứng trực tiếp:
```powershell
voice-agent latency "logs/transcript-68aeda28.jsonl"
voice-agent latency "logs/timing-68aeda28.jsonl" "logs/transcript-68aeda28.jsonl"
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation-first-attempt.json
```
Hai lệnh đầu kiểm tra dữ liệu live cục bộ và loại trùng; file report chứa các metric thực
đã chọn để người chấm tái lập sau clone. Không dùng timestamp kết thúc câu bot làm tiếng đầu.
Ruff và 91 test đã đạt trên máy và trên GitHub CI Ubuntu/Python 3.12.
[CI bản code 78b66b2 đã xanh](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions/runs/48970481574),
gồm retrieval, submission-check, thống kê latency offline và quét secret trong test.
