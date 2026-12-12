# Git Buddy — Git cơ bản cho người mới

Diễn giải từ tài liệu chính thức Git, truy cập ngày 12/12/2026. Phạm vi: thao tác Git
cơ bản; không gồm quản trị GitHub, CI/CD, rebase nâng cao hoặc phục hồi dữ liệu đã mất.
Tên file và nhánh là ví dụ. Mỗi mục có nguồn để đối chiếu.

## Khởi tạo kho mã mới bằng git init như thế nào?
Trong thư mục dự án, chạy git init để tạo kho mã Git.
Nguồn: https://git-scm.com/cheat-sheet

## Tải bản sao repository bằng git clone như thế nào?
Chạy git clone kèm địa chỉ kho mã để tải bản sao về máy.
Nguồn: https://git-scm.com/docs/user-manual.html

## Kiểm tra trạng thái file với git status như thế nào?
Chạy git status để xem trạng thái file trước khi lưu thay đổi.
Nguồn: https://git-scm.com/cheat-sheet

## Đưa thay đổi vào staging bằng git add như thế nào?
Chạy git add README.md để chọn nội dung hiện tại của file cho lần commit tiếp theo.
Nếu sửa file sau đó, cần add lại phần sửa mới. Staging là vùng chuẩn bị trước khi commit.
Nguồn: https://git-scm.com/docs/git-add

## Lưu thay đổi thành commit bằng lệnh nào?
Sau git add, chạy git commit -m "Mo ta thay doi" để lưu nội dung staging thành commit
trong kho cục bộ. Commit không tự tải thay đổi lên máy chủ.
Nguồn: https://git-scm.com/docs/git-commit

## Xem khác biệt chưa staging với git diff như thế nào?
Chạy git diff để xem phần sửa chưa staging.
Nguồn: https://git-scm.com/cheat-sheet

## Xem thay đổi đã staging bằng git diff staged như thế nào?
Chạy git diff --staged để xem phần đã chọn cho commit.
Nguồn: https://git-scm.com/cheat-sheet

## Xem lịch sử commit với git log như thế nào?
Chạy git log --oneline để xem lịch sử commit gọn, mỗi commit một dòng.
Nguồn: https://git-scm.com/cheat-sheet

## Tạo nhánh mới và chuyển sang bằng git switch c như thế nào?
Chạy git switch -c ten-nhanh để tạo nhánh mới từ vị trí hiện tại và chuyển sang nhánh đó.
Nhánh giúp tách phần công việc đang phát triển khỏi nhánh chính.
Nguồn: https://git-scm.com/docs/git-switch

## Chuyển sang nhánh có sẵn bằng git switch như thế nào?
Chạy git switch ten-nhanh để chuyển sang nhánh đã tồn tại. Nếu thay đổi chưa lưu có nguy cơ
bị ghi đè, Git sẽ từ chối; hãy commit hoặc cất tạm thay đổi trước khi thử lại.
Nguồn: https://git-scm.com/docs/git-switch

## Liệt kê các nhánh cục bộ bằng lệnh nào?
Chạy git branch để liệt kê các nhánh cục bộ.
Nguồn: https://git-scm.com/cheat-sheet

## Gộp nhánh với git merge như thế nào?
Chuyển sang nhánh muốn nhận thay đổi rồi chạy git merge ten-nhanh-nguon. Ví dụ, khi đang ở
main, git merge tinh-nang tích hợp nhánh tinh-nang vào main. Có thể cần giải quyết xung đột.
Nguồn: https://git-scm.com/docs/git-merge

## Xử lý xung đột merge conflict như thế nào?
Chạy git status để tìm file xung đột, mở file và chỉnh nội dung cần giữ, xóa các dấu đánh dấu
xung đột. Sau đó git add các file đã sửa và git commit để hoàn tất merge khi Git yêu cầu.
Nguồn: https://git-scm.com/docs/git-merge

## Thêm địa chỉ remote origin bằng lệnh nào?
Chạy git remote add origin DIA_CHI_KHO để đặt tên origin cho kho từ xa. Dùng git remote -v
để xem địa chỉ fetch và push đã cấu hình. Thêm remote không tự tải hoặc gửi commit.
Nguồn: https://git-scm.com/docs/git-remote

## Tải cập nhật remote bằng git fetch khác pull thế nào?
Chạy git fetch origin để tải dữ liệu và cập nhật các tham chiếu theo dõi remote. Fetch không
tự gộp thay đổi vào nhánh đang làm việc; bạn có thể xem trước rồi quyết định cách tích hợp.
Nguồn: https://git-scm.com/docs/git-fetch

## Cập nhật nhánh hiện tại bằng git pull như thế nào?
Git pull tải thay đổi bằng fetch rồi tích hợp vào nhánh hiện tại. Với git pull --ff-only,
Git chỉ cập nhật khi có thể tiến thẳng; nếu hai nhánh đã phân kỳ thì lệnh sẽ từ chối.
Nguồn: https://git-scm.com/docs/git-pull

## Gửi commit lên remote bằng git push như thế nào?
Chạy git push -u origin ten-nhanh để gửi nhánh lên origin và thiết lập upstream. Các lần sau
có thể dùng git push khi upstream phù hợp. Push gửi commit; sửa file chưa commit chưa được gửi.
Nguồn: https://git-scm.com/docs/git-push

## Bỏ chọn file đã add bằng git restore staged như thế nào?
Với kho đã có commit, chạy git restore --staged README.md để đưa file ra khỏi staging.
Nội dung sửa trong thư mục làm việc vẫn còn. Mặc định nội dung staging được lấy từ HEAD.
Nguồn: https://git-scm.com/docs/git-restore

## Loại bỏ sửa đổi chưa lưu bằng git restore như thế nào?
Git restore README.md khôi phục file trong thư mục làm việc từ staging theo mặc định.
Các sửa đổi chưa staging của file đó sẽ bị mất; hãy sao lưu nếu còn cần chúng.
Nguồn: https://git-scm.com/docs/git-restore

## Bỏ qua file bằng gitignore có tác dụng gì?
Thêm mẫu tên vào .gitignore để Git bỏ qua file chưa được theo dõi, ví dụ thêm .env cho cấu
hình cục bộ. File đã được theo dõi không tự ngừng theo dõi chỉ vì thêm vào .gitignore.
Nguồn: https://git-scm.com/docs/gitignore
