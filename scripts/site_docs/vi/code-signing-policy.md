# Chính sách ký mã

**Trạng thái: trình cài đặt chưa được ký cho Windows.** TT HostKit đang chuẩn bị đăng ký với
SignPath Foundation để được ký mã miễn phí cho các dự án mã nguồn mở. Cho đến khi được chấp nhận,
`TTHostKit-Setup.exe` chưa được ký, Windows hiện cảnh báo "Windows protected your PC", và
mỗi bản phát hành đều công bố checksum SHA-256 để có thể kiểm tra bản tải xuống.

**Bản trên Microsoft Store đã được ký.** Từ phiên bản 2.2.4, mỗi bản phát hành còn tạo thêm một gói Microsoft Store (MSIX) từ cùng mã nguồn. Store ký gói đó, nên bản cài từ Store mở ra mà không có cảnh báo. Trình cài đặt trên GitHub không thay đổi và vẫn chưa được ký.

Ngoài ra, từ phiên bản 2.2.0 ứng dụng tự kiểm tra các bản cập nhật của mình: danh sách checksum của bản phát hành
được ký bằng một khóa thuộc về dự án này, và ứng dụng từ chối bản cập nhật có danh sách không
được ký bằng khóa đó. Đó không phải là chứng chỉ ký mã của Windows và không làm mất cảnh báo.
Xem [Khóa cập nhật riêng của dự án](#the-projects-own-update-key).

Khi dự án được chấp nhận, các bản phát hành sẽ mang câu sau:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Chứng chỉ thuộc về SignPath Foundation, nên Windows sẽ hiện **SignPath Foundation**
là nhà phát hành của trình cài đặt.

## Những gì được ký

Chỉ `TTHostKit-Setup.exe`, tức trình cài đặt, được dựng từ mã nguồn tại
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Nó chứa các tệp của chính dự án này
và không có gì của người khác; danh sách đầy đủ nằm trong
[thông báo về thành phần bên thứ ba](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Khóa cập nhật riêng của dự án

`SHA256SUMS.txt`, danh sách checksum của các tệp Windows trong một bản phát hành, được ký trong quá trình dựng
bằng khóa Ed25519. Chữ ký được công bố cạnh nó dưới tên `SHA256SUMS.txt.sig`. Nửa riêng tư
là một bí mật của kho GitHub, chỉ quá trình dựng dùng; nửa công khai nằm trong ứng dụng
(`tthostkit/update_key.py`). Trước khi cài một bản cập nhật, ứng dụng kiểm tra chữ ký trên
danh sách, rồi kiểm tra bản tải xuống so với danh sách, và không cài gì nếu một trong hai bước thất bại.

Từ phiên bản 2.2.0, danh sách checksum của các tệp Mac (`SHA256SUMS-mac-*.txt`) được ký theo
cách tương tự, với chữ ký nằm cạnh nó. Không có gì kiểm tra chữ ký đó giúp bạn: nó có ở đó cho
ai muốn tự kiểm tra một bản tải xuống cho Mac.

Những gì việc này không bao gồm: trình cài đặt mà một người tự tải xuống, các dòng cài đặt cho Windows và Mac
(chúng chỉ kiểm tra checksum), và một bản git clone. Nó cũng không thể bảo vệ trước người đã
chiếm quyền kiểm soát chính kho mã nguồn.

## Cách một bản phát hành được dựng

1. Một thẻ phiên bản (ví dụ `v2.0.4`) được đẩy lên kho mã nguồn.
2. GitHub Actions chạy [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   trên một máy chạy Windows do GitHub cung cấp. Không có gì được dựng trên máy tính cá nhân.
3. Quá trình dựng nén các tệp mà git theo dõi và biên dịch trình cài đặt. Sau đó nó cài kết quả
   vào một thư mục tạm, chạy các bài kiểm tra của ứng dụng ở đó và gỡ cài đặt.
4. Sau khi được chấp nhận, cũng lần chạy đó sẽ gửi trình cài đặt tới SignPath. Mỗi yêu cầu ký được
   duyệt thủ công cho từng bản phát hành, và SignPath kiểm tra rằng tệp đến từ bản dựng này của
   kho mã nguồn này.
5. Cũng lần chạy đó đính kèm trình cài đặt, tệp zip, checksum SHA-256 của chúng, chữ ký của
   danh sách đó và các tập lệnh cài đặt vào một bản phát hành GitHub nháp cho thẻ. Bước duy nhất do một người làm là đọc bản nháp đó và công bố nó;
   không có tệp nào được tải xuống rồi tải lên lại bằng tay.

## Vai trò trong nhóm

| Vai trò | Ai |
|---|---|
| Người commit và người xem xét | [Chủ sở hữu của tổ chức TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Người phê duyệt | [Chủ sở hữu của tổ chức TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Dự án có một người bảo trì, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), người viết
mã, xem xét mọi đóng góp từ người khác trước khi được gộp, và phê duyệt từng
yêu cầu ký. Mọi người có quyền truy cập đều dùng đăng nhập nhiều lớp trên GitHub và SignPath.

## Chính sách quyền riêng tư

TT HostKit không có tài khoản và không có máy chủ riêng, và không gửi dữ liệu đo từ xa, phân tích hay báo cáo
lỗi cho ai. Những gì nó lưu đều ở lại trên PC của người dùng.

Để làm việc, nó kết nối tới những nơi sau, và không nơi nào khác:

- **TikTok**, để kiểm tra các tài khoản người dùng đã thêm, phát và ghi các buổi live, và đọc chat live.
- **Một dịch vụ ký (Euler Stream)** do thư viện mã nguồn mở TikTokLive dùng để mở
  kết nối chat live. Nó nhận tên người dùng của buổi live đang được kết nối.
- **GitHub**, mặc định mỗi ngày một lần, để xem có phiên bản mới hơn không; có thể tắt
  tại Settings → Updates. Ngoài ra còn có kho gói Python (PyPI): khi ứng dụng tự cập nhật, và
  mặc định mỗi ngày một lần để giữ các công cụ tải xuống luôn mới, có thể tắt tại cùng chỗ đó.
- **ntfy.sh**, chỉ khi người dùng bật thông báo trên điện thoại. Mặc định tắt.
- **Discord hoặc Telegram**, chỉ khi người dùng thiết lập cảnh báo cho một nhóm bằng webhook hoặc
  bot của riêng mình. Mặc định tắt, và chỉ phần văn bản của các cảnh báo được chọn mới được gửi.

Ứng dụng điện thoại, cũng tắt theo mặc định, do chính PC của người dùng phục vụ cho các thiết bị trong
mạng của người dùng và không gửi gì lên internet.

Bản tuyên bố đầy đủ nằm ở [trang quyền riêng tư](https://tthostkit.github.io/privacy.html), và
trình cài đặt có liên kết tới đó trước khi cài bất cứ thứ gì.

## Cài đặt và gỡ bỏ

Trình cài đặt cho biết nó sẽ thêm gì (lối tắt, và khởi động cùng Windows, mỗi mục có ô đánh dấu riêng)
trước khi làm gì, không cần quyền quản trị, và đăng ký một trình gỡ cài đặt
trong Windows Settings → Apps. Gỡ cài đặt vẫn giữ lại các bản ghi, dữ liệu và cài đặt của người dùng.

## Báo cáo sự cố

Nếu bạn cho rằng một tệp được ký cho dự án này vi phạm quy tắc của SignPath, hãy viết thư tới
support@signpath.io. Với mọi việc khác, [hãy mở một issue](https://github.com/tthostkit/tthostkit/issues).
