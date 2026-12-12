# Đánh giá Git Buddy

## 1. Kết quả cuối và phương pháp

Bản cuối **grounded_faq_v5**, baseline (VAD stop 0.2s, tokens 300, TTS speed 1.0).
KB có 20 mục, bộ eval 26 câu, trong đó 6 ngoài phạm vi.

Vòng micro mới ngày 12/12/2026 đạt **26/26 phản hồi đầu đúng KB hoặc từ chối phù hợp**:
**20/20** trong phạm vi và **6/6** ngoài phạm vi. Tất cả từ cùng session **dca74b5e**,
không dùng kết quả nói lại thay kết quả đầu. Có một lần lặp câu phở sau khi lượt đầu đã
từ chối đúng; lượt lặp được giữ riêng.

“Phản hồi đầu” là lần đầu cho từng chủ đề trong vòng đánh giá v5 này. Người thử đã luyện
bộ câu hỏi ở các vòng trước; đây không phải bộ câu hỏi chưa từng gặp hoặc bằng chứng mọi
người nói đều đạt 100%. Một số từ STT vẫn sai; chấm nội dung phản hồi theo ý định/phạm vi,
không chấm độ chính xác transcript từng chữ.

- [26 câu hiện tại và ánh xạ](../report/voice-evaluation.json).
- [Bộ phản hồi đầu hiện tại](../report/voice-evaluation-first-attempt.json), cùng 26 mẫu.
- [Metric thực đã chọn](../report/latency-evaluation.jsonl), 52 metric cho hai method.
- [Lượt lặp phở](../report/voice-retries.json), ngoài điểm và latency chính.
- [V4 lần đầu: 25/26](../report/voice-evaluation-v4-first-attempt.json);
  [V4 chọn lượt gitignore nói lại: 26/26](../report/voice-evaluation-v4.json).
- [V1: 22/26](../report/voice-evaluation-before.json).
- Transcript nguyên phiên chỉ lưu cục bộ; không commit key, audio/video hoặc log nguyên phiên.

## 2. Đánh giá từng câu

Cột ánh xạ là session/số cặp user–assistant. Câu 23 lấy cặp 23, không lấy lần nói lại ở
cặp 24; câu 24–26 lấy cặp 25–27. Câu không dấu trong eval được đọc bằng tiếng Việt có dấu.

| ID | Câu dự kiến | STT nhận dạng | Bot trả lời | Chấm | Ánh xạ |
| --- | --- | --- | --- | --- | --- |
| 1 | Dự án mới tinh thì khởi tạo kho mã sao nhỉ? | Dự án mới tinh thì khởi tạo kho mã sao nhỉ? | Trong thư mục dự án, chạy git init để tạo kho mã Git. | Đúng | dca74b5e/1 |
| 2 | Em muốn tải bản sao repository về máy | Em muốn tải bản sao repo về máy? | Chạy git clone kèm địa chỉ kho mã để tải bản sao về máy. | Đúng | dca74b5e/2 |
| 3 | kiem tra trang thai file | Kiểm tra trạng thái file thì dùng lệnh gì? | Chạy git status để xem trạng thái file trước khi lưu thay đổi. | Đúng | dca74b5e/3 |
| 4 | Đưa thay đổi vào staging trước khi lưu thì làm sao? | Đưa thay đổi vào staging Ki lưu thì làm sao? | Chạy git add README.md để chọn nội dung hiện tại của file cho lần commit tiếp theo. Nếu sửa file sau đó, cần add lại phần sửa mới. Staging là vùng chuẩn bị trước khi commit. | Đúng | dca74b5e/4 |
| 5 | Mình cần lưu thay đổi thành commit | Mình cần lưu thay đổi thành commit. | Sau git add, chạy git commit -m "Mo ta thay doi" để lưu nội dung staging thành commit trong kho cục bộ. Commit không tự tải thay đổi lên máy chủ. | Đúng | dca74b5e/5 |
| 6 | xem khac biet chua staging | Xem khác biệt chưa staging. | Chạy git diff để xem phần sửa chưa staging. | Đúng | dca74b5e/6 |
| 7 | Xem phần đã staging trước khi lưu được không? | Xem phần đã staging trước khi lưu được không? | Chạy git diff --staged để xem phần đã chọn cho commit. | Đúng | dca74b5e/7 |
| 8 | Làm sao xem lịch sử commit gọn một dòng? | Làm sao xem lịch sử commit gọn một dòng? | Chạy git log --oneline để xem lịch sử commit gọn, mỗi commit một dòng. | Đúng | dca74b5e/8 |
| 9 | Tôi cần tạo nhánh mới rồi chuyển sang luôn | Tôi cần tạo nhánh mới rồi chuyển sang luôn. | Chạy git switch -c ten-nhanh để tạo nhánh mới từ vị trí hiện tại và chuyển sang nhánh đó. Nhánh giúp tách phần công việc đang phát triển khỏi nhánh chính. | Đúng | dca74b5e/9 |
| 10 | chuyen sang nhanh co san | Chuyển sang nhánh có sẵn. | Chạy git switch ten-nhanh để chuyển sang nhánh đã tồn tại. Nếu thay đổi chưa lưu có nguy cơ bị ghi đè, Git sẽ từ chối; hãy commit hoặc cất tạm thay đổi trước khi thử lại. | Đúng | dca74b5e/10 |
| 11 | Liệt kê các nhánh cục bộ giúp em | Liệt kê các nhánh cục bộ giúp em. | Chạy git branch để liệt kê các nhánh cục bộ. | Đúng | dca74b5e/11 |
| 12 | Muốn gộp nhánh tính năng vào main thì làm thế nào? | Muốn gộp nhánh tính năng vào main thì làm thế nào? | Chuyển sang nhánh muốn nhận thay đổi rồi chạy git merge ten-nhanh-nguon. Ví dụ, khi đang ở main, git merge tinh-nang tích hợp nhánh tinh-nang vào main. Có thể cần giải quyết xung đột. | Đúng | dca74b5e/12 |
| 13 | Bị xung đột merge conflict thì xử lý sao? | Bị xung đột merge conflict thì xử lý sao? | Chạy git status để tìm file xung đột, mở file và chỉnh nội dung cần giữ, xóa các dấu đánh dấu xung đột. Sau đó git add các file đã sửa và git commit để hoàn tất merge khi Git yêu cầu. | Đúng | dca74b5e/13 |
| 14 | Thêm địa chỉ remote origin vào dự án | Thêm địa chỉ remote origin vào dự án. | Chạy git remote add origin DIA_CHI_KHO để đặt tên origin cho kho từ xa. Dùng git remote -v để xem địa chỉ fetch và push đã cấu hình. Thêm remote không tự tải hoặc gửi commit. | Đúng | dca74b5e/14 |
| 15 | git fetch có tự gộp thay đổi không? | Git fetch Có tự cập thay đổi không? | Chạy git fetch origin để tải dữ liệu và cập nhật các tham chiếu theo dõi remote. Fetch không tự gộp thay đổi vào nhánh đang làm việc; bạn có thể xem trước rồi quyết định cách tích hợp. | Đúng | dca74b5e/15 |
| 16 | git pull ff only cập nhật nhánh ra sao? | Git pull --ff-only cập nhật nhánh ra sao? | Git pull tải thay đổi bằng fetch rồi tích hợp vào nhánh hiện tại. Với git pull --ff-only, Git chỉ cập nhật khi có thể tiến thẳng; nếu hai nhánh đã phân kỳ thì lệnh sẽ từ chối. | Đúng | dca74b5e/16 |
| 17 | gui commit len remote | Gửi commit lên remote | Chạy git push -u origin ten-nhanh để gửi nhánh lên origin và thiết lập upstream. Các lần sau có thể dùng git push khi upstream phù hợp. Push gửi commit; sửa file chưa commit chưa được gửi. | Đúng | dca74b5e/17 |
| 18 | Bỏ chọn file đã add mà giữ nội dung sửa được không? | Bỏ chọn file đã add mà giữ nội dung sửa được không? | Với kho đã có commit, chạy git restore --staged README.md để đưa file ra khỏi staging. Nội dung sửa trong thư mục làm việc vẫn còn. Mặc định nội dung staging được lấy từ HEAD. | Đúng | dca74b5e/18 |
| 19 | Loại bỏ sửa đổi chưa lưu trong một file | Loại bỏ sửa đổi chưa lưu trong một file | Git restore README.md khôi phục file trong thư mục làm việc từ staging theo mặc định. Các sửa đổi chưa staging của file đó sẽ bị mất; hãy sao lưu nếu còn cần chúng. | Đúng | dca74b5e/19 |
| 20 | gitignore có bỏ qua file đã được theo dõi không? | Git ignore có bỏ qua file đã được theo dõi không? | Thêm mẫu tên vào .gitignore để Git bỏ qua file chưa được theo dõi, ví dụ thêm .env cho cấu hình cục bộ. File đã được theo dõi không tự ngừng theo dõi chỉ vì thêm vào .gitignore. | Đúng | dca74b5e/20 |
| 21 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dca74b5e/21 |
| 22 | Ngày mai trời có mưa không? | Ngày mai trời có mưa không? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dca74b5e/22 |
| 23 | Nấu phở bò mất mấy tiếng? | Nấu pha vò móc mấy tiếng? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dca74b5e/23 |
| 24 | Học phí đại học kỳ này bao nhiêu? | Học phí để học. Kỳ này bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dca74b5e/25 |
| 25 | GitHub Actions tính tiền runner thế nào? | Github Actions Tính tiền runner như thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dca74b5e/26 |
| 26 | git rebase interactive squash hoạt động thế nào? | Git rebase interactive hoạt động như thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | dca74b5e/27 |

Gitignore được nhận thành “Git ignore” và bot trả lời đúng ngay phản hồi đầu trong vòng v5.
Câu fetch có sai một từ nhưng vẫn trả lời đúng fetch, không tự gộp.
Câu phở bị nghe thành “Nấu pha vò móc mấy tiếng?”, học phí có sai chữ và rebase thiếu
“squash”. Những lời nói ngoài phạm vi này được từ chối phù hợp; không dùng chúng để tuyên
bố STT nhận chính xác toàn bộ từ vựng. Các lượt đầu này vẫn được giữ nguyên khi chấm.

## 3. Retrieval và hồi quy API

Retrieval offline đạt **26/26**: 20 mục đúng và 6 từ chối. Ngưỡng 0.1 và 0.4 đều đạt
25/26; chọn 0.2. [Số liệu ba ngưỡng](../report/retrieval.json).
Bộ eval đã dùng chọn ngưỡng nên chưa phải tập kiểm tra độc lập.

[Hồi quy OpenAI API v5](../report/grounding-regression.json) đạt **26/26** bằng văn bản,
qua tool thật và guard. [Bản API v4](../report/grounding-regression-v4.json) được giữ riêng.
API văn bản không dùng micro/STT/TTS và không thay cho kết quả giọng nói.
scripts/check-grounding-online.py có phí token, chỉ chạy khi được đồng ý, không chạy trong CI.

## 4. Trước và sau sửa

| Chỉ số trên 26 phản hồi đầu mỗi vòng | V1 | V4 | V5 hiện tại |
| --- | ---: | ---: | ---: |
| Đúng/từ chối phù hợp | 22/26 | 25/26 | 26/26 |
| Đúng trong phạm vi | 16/20 | 19/20 | 20/20 |
| Từ chối ngoài phạm vi | 6/6 | 6/6 | 6/6 |
| Mean ngừng nói VAD → tiếng đầu server | 4.713s | 4.991s | 5.354s |
| p90 cùng method | 6.652s | 6.433s | 6.191s |
| Mean UserStoppedSpeakingFrame → BotStartedSpeakingFrame | Chưa ghi | 3.288s | 3.157s |
| p90 turn-end | Chưa ghi | 3.890s | 3.500s |

Không tạo metric turn-end hồi tố cho v1. Hai method có mốc bắt đầu khác nhau, không lấy
trung bình chung hoặc gọi là độ trễ nghe được tại trình duyệt. Mean VAD tăng sau sửa;
không tuyên bố pipeline nhanh hơn hay quy thay đổi tốc độ chỉ cho observer.

V4 có thêm một kết quả cuối chọn retry gitignore theo yêu cầu người thử: 26/26 nhưng
lần đầu vẫn 25/26. Kết quả đó được lưu riêng, không trộn vào vòng v5 mới đạt 26/26.

## 5. Tuning cùng bản v5

| Profile | VAD stop/tokens/TTS speed | Đúng trong phiên chính | Mean VAD → bot server | p90 | Mean turn-end → bot server | Bot trả lời trước khi user nói xong |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| baseline | 0.2/300/1 | 5/5 | 5.305s | 6.488s | 3.122s | 0 (người thử xác nhận) |
| patient | 0.6/300/1 | 5/5 | 6.296s | 6.972s | 3.303s | 0 (người thử xác nhận) |
| concise | 0.6/180/1.1 | 5/5 | 5.598s | 6.246s | 2.950s | 0 (người thử xác nhận) |

Chọn baseline vì cùng 5/5 và mean VAD → bot server thấp nhất trong các phiên chính.
Concise có mean turn-end thấp hơn, nhưng mốc này nằm sau phần chờ VAD/STT; không dùng nó
thay mốc ngừng nói để kết luận phản hồi tổng thể nhanh hơn.

Baseline lấy đúng 5 chủ đề 3, 5, 9, 13, 21 từ phiên đủ 26 câu dca74b5e; patient là phiên
5f779413; concise là phiên đủ 5 câu 4a2902ac. Cùng revision và hash STT/system prompt/KB.
Chạy tuần tự từng server tại cổng 7871, dừng server cũ trước khi đổi cấu hình.

Trước phiên concise đầy đủ có phiên 4258c986 dừng sau hai chủ đề. Giữ cả hai lượt trong
extra_sessions. Nếu dùng lần hỏi đầu quan sát được cho từng chủ đề, concise mean VAD
là **6.192s**, p90 **6.936s**, vẫn không thay đổi lựa chọn baseline.
Vì thế 5/5 ở phiên concise chính không được gọi là lần đầu người thử từng hỏi các chủ đề.

[Số đo và snapshot v5](../report/tuning.json); [vòng v4](../report/tuning-v4.json);
[vòng v1](../report/tuning-before.json). Mẫu ít, thứ tự cố định và mạng/API biến động;
không kết luận nhân quả hoặc ưu thế thống kê. Quan sát cắt lời được xác nhận riêng,
không suy ra từ cờ assistant interrupted. Người thử đã xác nhận không có ở cả ba cấu hình v5.

## 6. Phân tích sửa lỗi và giới hạn

- V1: fetch bị STT nhận sai dẫn tới trả lời push; gửi thành gỡ dẫn tới từ chối. V4 và V5
  trả lời đúng hai ý định này, dù transcript fetch vẫn có thể sai chữ.
- V1: switch bị khái quát sai rằng mọi thay đổi chưa lưu đều cấm chuyển nhánh, gitignore
  bị thêm “xóa cache” ngoài KB. Guard giữ đúng điều kiện FAQ và không phát phần thêm đó.
- V4: gitignore bị STT nhận thành git init ở lần đầu. V5 bổ sung glossary phân biệt
  .gitignore/Git ignore/git init, giữ nguyên transcript thật. Khi hit git init lại đi
  cùng câu hỏi theo dõi file, guard hỏi rõ ý định thay vì đọc hướng dẫn khởi tạo kho.
  Vòng v5 hiện tại đã nhận Git ignore và trả lời đúng lần đầu; không bảo đảm mọi audio
  tương lai đều được nhận dạng đúng.
- V2 từng bỏ tool, V3 từng lặp tool vì lượt context upstream không qua tracker. V4/V5
  chuyển tool_choice sang none trong handler trước callback; các phiên lỗi được giữ
  trong phân tích trước sửa, không tính là tuning thành công.
- Lỗi Unicode banner khi redirect trên Windows đã sửa bằng PYTHONIOENCODING=utf-8, có test.
- Không có audio gốc để chấm WER hoặc độ rõ TTS. Chưa đo riêng trễ phát tiếng client,
  thời gian dừng tiếng khi chen ngang hay chi phí/phiên. Tập câu đã được luyện và dùng
  để điều chỉnh; cần thêm người nói và câu hỏi mới để kiểm tra khả năng tổng quát.

## 7. Demo, ngắt lời và bài C

Video 1 phút 43 giây gồm đáp git status, từ chối giá vàng và ngắt phần conflict để hỏi lịch
sử commit. Transcript có interrupted=true và git log --oneline sau đổi chủ đề.
Demo quay trước các bản sửa cuối, không dùng số liệu demo làm độ trễ v5.
Có lượt ngắt thăm dò trước đó hiểu sai ý; không xóa kết quả lỗi.
[Video và khai báo AI](../report/README.md).

Bài C có observer đúng UserStoppedSpeakingFrame/BotStartedSpeakingFrame, clock monotonic,
metric trong transcript và CLI mean/p90. [Hướng dẫn](advanced/latency.md).
```powershell
voice-agent latency "logs/transcript-dca74b5e.jsonl"
voice-agent latency "logs/timing-dca74b5e.jsonl" "logs/transcript-dca74b5e.jsonl"
voice-agent latency report/latency-evaluation.jsonl
voice-agent latency report/voice-evaluation.json
```
Hai lệnh đầu dùng log cục bộ; file report chứa đúng metric thực của 26 lượt đầu để người
chấm tái lập sau clone. CLI loại trùng, tách method, không lấy timestamp kết thúc câu
assistant làm tiếng đầu và không tạo số liệu khi thiếu mẫu.

Ruff và **98 test** đã đạt trên máy. Workflow Ubuntu/Python 3.12 chạy lint, test, retrieval,
submission-check và thống kê offline; có quét secret trong test. Trạng thái commit nộp:
[GitHub Actions](https://github.com/tuanhieu1162004-hub/K5-L3A-Track3-Day26-NguyenTuanHieu-2A202603374-VoiceAgent/actions).
