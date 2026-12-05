# Khắc phục sự cố

## Bắt đầu từ đây: ba việc kiểm tra giải quyết hầu hết sự cố

1. **Xem Logs.** About → **Open logs** (hoặc Ctrl+Shift+G) cho biết điều gì đã thất bại và vì sao, bằng lời dễ hiểu. Các tệp nằm trong `<data folder>\Logs`.
2. **Xem cuối thanh bên.** Nó cho biết ứng dụng đang theo dõi, tạm dừng, ngoại tuyến hay đang bị TikTok hạn chế.
3. **Kiểm tra phiên bản.** **About** hiển thị phiên bản và có nút cập nhật. Nhiều lỗi đã được sửa trong phiên bản mới nhất.

Hãy tìm sự cố của bạn bên dưới theo nơi nó xảy ra. Mỗi hàng cho biết bạn thấy gì, vì sao, và cần làm gì.

- [Cài đặt và khởi động](#installing-and-starting)
- [Ngôn ngữ](#language)
- [Kết nối với TikTok](#connecting-to-tiktok)
- [Cảnh báo trên máy tính](#alerts-on-the-pc)
- [Cảnh báo trên điện thoại](#alerts-on-your-phone)
- [Ứng dụng điện thoại](#the-phone-app)
- [Ghi](#recording)
- [Xem và xem lại](#watching-and-replay)
- [Người, danh sách và số liệu](#people-lists-and-numbers)
- [Lưu trữ](#storage)
- [Cập nhật](#updating)
- [Trên Mac](#on-a-mac)
- [Đặt lại cài đặt](#reset-the-settings)
- [Báo cáo sự cố](#report-a-problem)

## Cài đặt và khởi động

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Một hộp màu xanh: **Windows protected your PC** | Trình cài đặt không được ký bằng chứng chỉ trả phí, nên Windows cảnh báo như với mọi chương trình mới của một nhà phát triển nhỏ | Bấm **More info**, rồi **Run anyway**. Bạn có thể kiểm tra tệp trước: xem "Check your download" trên [trang tải xuống](https://tthostkit.github.io/download.html). |
| Dòng PowerShell đã tải mọi thứ, rồi không có gì được thiết lập | Một bản cũ của dòng cài đặt không chạy được bước thiết lập trên máy tính có chính sách script mặc định của Windows | Chạy lại cùng dòng đó: bây giờ nó bắt đầu bước thiết lập theo cách chính sách đó cho phép, và nói rõ ràng nếu một bước thất bại. |
| Việc cài đặt có vẻ bị kẹt hàng phút | Lần cài đầu tiên tải các phần mà ứng dụng chạy trên đó | Cứ để nó. Nó cần internet và thường mất vài phút. |
| Ứng dụng không khởi động | Các tệp hoặc gói của nó bị hỏng | Chạy lại trình cài đặt; nó sửa ứng dụng và giữ nguyên dữ liệu và cài đặt của bạn. Rồi xem `Logs\tthostkit.log`. |
| Biểu tượng trên Desktop không làm gì, hoặc có hai biểu tượng | Desktop của bạn được chia sẻ giữa các máy tính qua OneDrive, và biểu tượng được tạo trên một máy tính khác | Dùng biểu tượng tên **TT HostKit (this PC's name)**, hoặc mục trong menu Start. Từ phiên bản 2.0.6, trình cài đặt cấp cho mỗi máy tính một biểu tượng riêng. |
| Ứng dụng mở ra nhưng không có tài khoản hay dữ liệu nào | Nó đang đọc một thư mục dữ liệu khác | Settings → Storage → **Data folder**: để trống nghĩa là mặc định. Trỏ nó lại vào thư mục chứa dữ liệu của bạn và khởi động lại. |
| Một trang tôi dùng đã biến mất khỏi menu | Nó đã bị ẩn bằng **Show these areas** | Settings → Essentials → **Show these areas**: bật lại. Không có gì bị xóa. |
| Logs không có trong menu | Nó đã chuyển vào About | About → **Open logs**, hoặc Ctrl+Shift+G. |
| Ctrl+số mở một trang khác với trước | Các số theo menu, mà menu đã có thêm Recordings | Ctrl+1 đến Ctrl+9 là Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 là About. |
| Cửa sổ đóng nhưng ứng dụng vẫn đang chạy | Đó là cài đặt **Close button hides to tray** | Bấm chuột phải vào biểu tượng khay → **Quit**, hoặc tắt cài đặt đó trong Settings → General. |

## Ngôn ngữ

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Ứng dụng ở một ngôn ngữ tôi không đọc được | Một ngôn ngữ đã được chọn nhầm, hoặc ứng dụng lấy ngôn ngữ của máy tính | Bấm chuột phải vào biểu tượng khay → mục có hình quả địa cầu kết thúc bằng "· Language" → **English**, mục đầu tiên trong danh sách. Hoặc mở Settings → General: nút ghi **English** bên cạnh cài đặt đầu tiên luôn được viết bằng tiếng Anh. Ứng dụng đổi ngay lập tức. |
| Chữ hiện thành các ô vuông trống | Máy tính không có phông chữ cho hệ chữ đó. Windows 11 có một phông cho mọi ngôn ngữ của ứng dụng; Windows cũ hơn có thể không | Quay về English như ở hàng trên. Thêm ngôn ngữ trong Windows Settings → Time & language có thể cài các phông của nó; rồi chọn lại. Vui lòng [báo cáo](#report-a-problem) kèm ngôn ngữ và phiên bản Windows của bạn. |
| Một số chữ vẫn bằng tiếng Anh | Chat, tên và tên quà được hiển thị đúng như TikTok gửi; một vài nút hệ thống (Yes, No, Cancel) và các từ khóa đã gõ vẫn là tiếng Anh; phần trợ giúp và trang web chỉ có tiếng Anh | Đúng như dự kiến. Một câu hoàn chỉnh của ứng dụng còn bằng tiếng Anh là một bản dịch bị thiếu: [báo cáo](#report-a-problem). Xem [Vì sao một số chữ vẫn bằng tiếng Anh?](faq.md#why-is-some-text-still-in-english) |
| Một bản dịch sai hoặc đọc lạ | Các bản dịch do máy thực hiện và chưa được người bản ngữ đọc lại | [Báo cáo](#report-a-problem), hoặc tự sửa: xem [Một bản dịch sai. Tôi sửa thế nào?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Một cửa sổ vẫn ở ngôn ngữ cũ sau khi tôi đổi | Một cửa sổ đang mở riêng (một bản xem lại, co-pilot, trình xem live) giữ nguyên chữ của nó | Đóng cửa sổ đó và mở lại. |
| Một cảnh báo cũ trong Activity ở ngôn ngữ khác | Cảnh báo được lưu theo ngôn ngữ mà chúng được tạo | Đúng như dự kiến. Cảnh báo mới dùng ngôn ngữ mới. |
| Ứng dụng điện thoại ở ngôn ngữ khác với máy tính | Một ngôn ngữ đã được chọn trên điện thoại đó | Trên điện thoại: More → Language → **Same as the PC**. |
| Một cài đặt bỏ qua từ tôi đã gõ | Khi một cài đặt liệt kê các từ khóa để gõ, nó chỉ hiểu các từ tiếng Anh được hiển thị | Gõ từ tiếng Anh được hiển thị trong phần trợ giúp một dòng của cài đặt. |

## Kết nối với TikTok

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Thanh bên ghi **Offline - TikTok unreachable** | VPN đang tắt, hoặc TikTok bị chặn trên mạng của bạn | Kết nối VPN, hoặc đặt một proxy trong Settings → Network. Việc kiểm tra tự tiếp tục. |
| Một tài khoản hiện **Issue** | Sai tên người dùng, tài khoản đã bị xóa hoặc bị cấm, hoặc một chặn tạm thời | Mở tài khoản để đọc sự cố gần nhất, rồi bấm **Check now**. Nếu tên người dùng đã đổi, thêm lại tài khoản với tên mới. |
| Mọi tài khoản đều thất bại khi kiểm tra hồ sơ hoặc bài đăng | TikTok đã thay đổi trang web của nó | About → **Update download tools**, rồi khởi động lại. Nếu vẫn tiếp tục, [báo cáo](#report-a-problem). |
| Thanh bên hoặc một tài khoản ghi **TikTok is limiting checks** | TikTok đang trả lời mà không có dữ liệu trong lúc này, thường sau nhiều yêu cầu từ kết nối của bạn | Không cần làm gì: các lần kiểm tra đó nghỉ 15 phút, rồi lâu hơn, và tự tiếp tục. Thời gian nghỉ được nhớ nếu bạn khởi động lại ứng dụng, nên khởi động lại không làm nó ngắn đi. Live, chat và ghi thường vẫn hoạt động. Nếu nó cứ xảy ra, hãy tăng các khoảng thời gian trong Settings → Monitoring. |
| Quá nhiều yêu cầu, hoặc các trang kiểm tra bot | Các khoảng thời gian quá ngắn so với số tài khoản | Tăng các khoảng thời gian trong Settings → Monitoring. |
| **Add account** báo "Not a username" | Chỉ chấp nhận @username và liên kết tiktok.com/@name | Dán tên người dùng (chữ cái, chữ số, _ và ., từ 2 đến 24 ký tự) hoặc liên kết hồ sơ. Một liên kết đến một video hoặc một liên kết chia sẻ sẽ không được. |
| Một tài khoản báo nó **is private now** | Chủ của nó đã đặt nó ở chế độ riêng tư | Không đọc được gì khi nó đang riêng tư. Ứng dụng vẫn lặng lẽ kiểm tra và tiếp tục nếu nó trở lại công khai. |

## Cảnh báo trên máy tính

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Không có cửa sổ bật lên nào | Windows Do Not Disturb hoặc Focus đang bật, hoặc cửa sổ bật lên bị tắt cho ứng dụng này | Windows Settings → System → Notifications → **TT HostKit**: On. Trong ứng dụng, kiểm tra Settings → Notifications và rằng **Quiet** ở cuối thanh bên không được bật. |
| Không có cửa sổ bật lên cho một tài khoản | Cảnh báo đang tắt cho tài khoản đó | Mở tài khoản → cài đặt của nó → **Alerts on**. |
| Cửa sổ bật lên đến nhưng không có âm thanh | **Toast sound** đang tắt, hoặc âm thanh được đặt là không có | Settings → Notifications → **Toast sound** và **Which sound**. |
| Tệp âm thanh của tôi không phát | Tệp đã bị di chuyển hoặc không phải .wav | Chọn lại nó trong Settings → Notifications → **My own sound file**. Một tệp bị thiếu sẽ quay về âm thanh của Windows. |
| Ban đêm không có gì đến | Giờ yên lặng | Settings → Notifications → **Quiet**. |
| Cảnh báo bằng giọng nói không nói gì | Co-pilot đã đóng, cảnh báo giọng nói đang tắt hoặc bị tắt tiếng, hoặc máy tính chưa cài giọng đọc nào | Cảnh báo giọng nói chỉ hoạt động khi co-pilot đang mở cho live đó. Bấm nút loa trong co-pilot. Nếu chưa cài giọng đọc, hãy chọn âm thanh, hoặc thêm một giọng trong thiết lập giọng nói của Windows. |
| Không có gì đến trong Discord hoặc Telegram | Kênh đang tắt, liên kết hoặc token sai, hoặc cảnh báo đó chưa được đánh dấu | Settings → Notifications → **Alerts for a team** → **Send a test message**. Rồi đánh dấu cảnh báo trong cột Discord hoặc Telegram của bảng Events, dưới Advanced. Do not disturb, giờ yên lặng và "Alerts on" của tài khoản cũng giữ chúng lại. |

## Cảnh báo trên điện thoại của bạn

Hướng dẫn đầy đủ, kèm thiết lập, là [TT HostKit trên điện thoại của bạn](phone.md#part-1-phone-alerts).

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Tin nhắn thử không bao giờ đến | Điện thoại chưa đăng ký kênh này | Settings → Notifications: quét lại mã trong ứng dụng ntfy, bật **ntfy push to phone**, bấm **Send test to phone**. |
| Tin nhắn thử đến, cảnh báo thật thì không | Công tắc điện thoại của sự kiện đó đang tắt | Settings → Notifications: bật cột điện thoại cho các sự kiện bạn muốn. |
| Cảnh báo đến trễ trên Android | Điện thoại cho ntfy ngủ để tiết kiệm pin | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Cảnh báo dừng sau **New topic** | Điện thoại vẫn nghe kênh cũ | Quét mã mới. |

## Ứng dụng điện thoại

Hướng dẫn đầy đủ, kèm ghép nối, là [TT HostKit trên điện thoại của bạn](phone.md#part-2-the-phone-app).

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Trang không bao giờ tải trên điện thoại | Khác mạng, tường lửa, hoặc một VPN | Cùng Wi-Fi với máy tính (không phải dữ liệu di động, không phải mạng khách). Cho phép **Python** trên mạng **Private** trong Windows Firewall. Nếu máy tính dùng VPN, bật "allow local network access" của nó. |
| **Pair this phone** xuất hiện | Điện thoại này không có khóa, hoặc khóa đã bị đổi | Quét mã trong Settings → Phone app. |
| Hôm qua chạy được, hôm nay không | Máy tính đang ngủ, ứng dụng đã đóng, hoặc địa chỉ của máy tính đã đổi | Đánh thức máy tính, mở ứng dụng, quét lại mã. |
| Settings báo nó **could not start on this port** | Một chương trình khác dùng cổng đó | Settings → Phone app → **Port**: thử 8788. |
| Một người hỗ trợ thấy **View only** và không có nút nào | Họ được thêm với quyền chỉ xem | Settings → Phone app → People who can connect → **Full access** bên cạnh tên họ. |
| Ghi chú về người xem không hiện trên điện thoại | Chúng ở lại trên máy tính cho đến khi bạn chia sẻ | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Khi đó mọi người đã ghép nối đọc được chúng. |
| **Send to phone** báo "Not ready to send" | Ứng dụng điện thoại đang tắt hoặc không chạy | Settings → Phone app: bật nó và ghép nối điện thoại một lần. |
| Một bản ghi không phát được trên điện thoại | Nó không phải MP4, hoặc điện thoại không giải mã được | Settings → Live → **Recording format** → MP4 cho các bản ghi sau này. Phát bản này trên máy tính. |

## Ghi

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Việc ghi không bắt đầu | Thiếu ffmpeg | Chạy `winget install Gyan.FFmpeg` trong PowerShell, hoặc đặt đường dẫn của nó trong Settings → Live. Trên Mac: `brew install ffmpeg`. |
| Việc ghi không bắt đầu trong bản Microsoft Store | Bản Store không bao giờ tự cài ffmpeg | Chạy `winget install Gyan.FFmpeg` một lần trong PowerShell, rồi khởi động lại ứng dụng. |
| Các live không tự được ghi | Auto-record đang tắt | Settings → Live → **Auto-record lives**, hoặc bật nó cho một tài khoản trong cài đặt của tài khoản đó. Recordings → **Status and missed lives** cho biết tài khoản nào được ghi và vì sao các tài khoản khác không. |
| Tôi không biết một live đã được ghi hay chưa | Ứng dụng giữ một danh sách | Recordings → **Status and missed lives** liệt kê mọi live không được ghi hoặc chỉ được ghi một phần, kèm lý do, và những lúc ứng dụng không thể kiểm tra. |
| "May have been missed" được liệt kê, nhưng không ai live | Ứng dụng chỉ biết rằng nó không thể kiểm tra trong hai mươi phút trở lên | Không cần làm gì. Nó cho bạn biết khi nào ứng dụng không theo dõi, không phải rằng một live đã xảy ra. |
| Một bản ghi dừng sau vài giờ | Đã đạt độ dài ghi tối đa | Settings → Live → **Maximum recording length**. Có thể đặt cho từng tài khoản. |
| Các bản ghi cũ biến mất | **Recordings to keep per account** đã được đặt, hoặc một quy tắc dọn dẹp xóa chúng | Settings → Live: 0 giữ tất cả. About → Manage data hiện các quy tắc dọn dẹp. Đánh dấu một bản ghi **Keep for ever** trên trang Recordings và không gì xóa nó. |
| **Clip with captions…** không có, hoặc báo ffmpeg không làm được | Live không có bản ghi, hoặc ffmpeg này không có bộ lọc phụ đề | Clip cần một bản ghi của đoạn đó. Cài ffmpeg đầy đủ: `winget install Gyan.FFmpeg`. |
| Các bản ghi rất lớn | Chúng được giữ đúng như TikTok gửi | Settings → Live → **Make recordings smaller**. Ứng dụng thu nhỏ từng bản sau live. |
| Một live không được ghi và Logs hiện một lỗi từ phiên bản cũ | Bản đã cài đã lỗi thời | About → cập nhật, hoặc chạy trình cài đặt mới nhất. |

## Xem và xem lại

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Trình xem hiện **Can't play this stream** | Địa chỉ luồng đã hết hạn, hoặc live đã kết thúc | Đóng trình xem và mở lại. |
| Bản xem lại có chat nhưng không có video | Live đó, hoặc phần đó của nó, không được ghi | Bật auto-record để giữ video trong tương lai. Chat, quà và số liệu được lưu cho mọi live ứng dụng vào (Settings → Live → **Auto-connect to live chat**). |
| Một khách mời hiện là **Guest #123456** | TikTok chỉ cung cấp khách mời bằng số | Tên được điền khi họ chat, thích hoặc có xếp hạng, và từ đó về sau trong mọi live. |
| Thanh battle hiện **Host 1234**, không phải tên | Ứng dụng vào giữa chừng battle; TikTok đặt tên các host khi một battle bắt đầu | Tên xuất hiện khi battle kế tiếp bắt đầu và được nhớ cho live đó. |
| Không có điểm battle hay trò chơi trong bản xem lại của một live cũ | Điểm số không được lưu trước các phiên bản 1.4.0 (battle) và 1.5.0 (điểm nhiều khách mời) | Các live được lưu từ đó có chúng. |
| Cửa sổ nhấp nháy lần đầu Browse mở | Một phiên bản cũ | Cập nhật: lỗi này đã được sửa trong 2.0.3. |

## Người, danh sách và số liệu

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Danh sách người theo dõi ngắn hơn số trên hồ sơ | TikTok chỉ đưa một phần của danh sách lớn, khoảng 10,000 người | Đúng như dự kiến. Ứng dụng giữ mọi người nó đã được đưa và không đánh dấu ai là đã rời đi trừ khi gần như cả danh sách đã được trả về. |
| Một danh sách dừng ở 100 hàng | Danh sách dài được tải 100 mỗi lần | Bấm **Show more** dưới danh sách. |
| Các số liệu tiền trông sai | Giá trị của một kim cương là ước tính mà bạn có thể đặt | Settings → Insights & clips → **Value of one diamond** và **Currency symbol**. Mỗi tài khoản có thể có thiết lập riêng. |
| Một màn hình phân tích báo không có gì để hiển thị | Không có live nào trong giai đoạn đã chọn | Chọn giai đoạn dài hơn ở đầu Analytics. |
| Các nút hoặc tab của Analytics bị thiếu | Cửa sổ hẹp | Chúng nằm dưới **More**, **More views** hoặc **More lenses** ở cuối mỗi hàng. |
| Một tệp TikTok Studio nhập sai số liệu | Ứng dụng đoán sai một cột; tên cột của TikTok khác nhau | **Remove imported numbers…**, nhập lại, và tự đặt từng cột trong bản xem trước. |
| Một bảng bị ép thành một dải mỏng | Một thanh chia cũ đã lưu | Kéo khoảng giữa các bảng. Từ 2.2.0 một bảng bị ép không còn được nhớ. |

## Lưu trữ

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Ổ đĩa đang đầy dần | Các bản ghi cộng dồn lại | About → **Manage data**: xóa các bản ghi cũ hơn một số ngày, hoặc giới hạn tổng dung lượng của chúng. Xem thêm **Make recordings smaller** và **Recordings to keep per account**. |
| Tôi đã xóa một tài khoản nhưng các tệp của nó vẫn còn | Ô **Also remove its library** đã bị để trống khi xóa | Các tệp nằm trong thư mục dữ liệu dưới Recordings, Downloads và ChatLogs, trong một thư mục mang tên tài khoản. Xóa các thư mục đó, hoặc thêm lại tài khoản và xóa nó với ô đã được đánh dấu. |
| Một thông báo nói **database was restored from a backup** | Tệp chứa các danh sách (tài khoản, live, hoạt động) bị hỏng, ví dụ do mất điện hoặc ổ đĩa đầy | Không cần làm gì. Bản sao hằng ngày mới nhất đã được đặt vào chỗ của nó và tệp bị hỏng được giữ bên cạnh. Bản ghi và tệp chat là riêng biệt và không bị ảnh hưởng; bất cứ gì được liệt kê sau bản sao của ngày đó sẽ thiếu trong các danh sách. |
| Tôi muốn một bản sao cũ hơn của cơ sở dữ liệu | Ứng dụng giữ một bản mỗi ngày trong một tuần | Đóng ứng dụng. Trong thư mục dữ liệu, `Backups` chứa một tệp cho mỗi ngày, có ngày trong tên (`tthostkit-<date>.sqlite3`; một bản sao làm trước phiên bản 2.2 bắt đầu bằng một tên cũ hơn và dùng giống hệt). Chép tệp bạn muốn đè lên `tthostkit.sqlite3` trong thư mục dữ liệu, rồi khởi động ứng dụng. |
| `Backups` chứa một cặp tệp kết thúc bằng `-wal` và `-shm` mà tôi không tạo | Một bản sao khác của ứng dụng, được khởi động khi nó thấy một thư mục dữ liệu trống, đã để các tệp phụ của nó bên cạnh cơ sở dữ liệu của bạn | Không cần làm gì. Từ phiên bản 2.2.1 ứng dụng chuyển các tệp phụ như vậy vào `Backups` và mở cơ sở dữ liệu của bạn mà không có chúng, vì mở hai thứ cùng nhau có thể làm nó trống đi. Không có gì bị xóa, và các tệp phụ riêng của cơ sở dữ liệu của bạn được để nguyên. |
| Cơ sở dữ liệu tên là `tthostkit.sqlite3` và nhật ký là `tthostkit.log`, không phải các tên cũ | Phiên bản 2.2 đã đổi tên chúng | Ứng dụng đổi tên các tệp cũ ở lần khởi động đầu tiên sau khi cập nhật. Nếu một tệp đang được dùng lúc đó, nó thử lại ở lần khởi động kế tiếp; trong lúc đó không có gì bị mất. |
| Tôi muốn mọi thứ trên một ổ khác | Thư mục dữ liệu có thể được di chuyển | Đóng ứng dụng, di chuyển thư mục, rồi đặt Settings → Storage → **Data folder** sang vị trí mới. |
| Tôi muốn mọi thứ trên một máy tính khác | Có một công cụ cho việc đó | Settings → Storage → **Move to another PC**. Nó sao chép một lần và thay các danh sách trên máy tính kia; nó không gộp. |
| Sau khi nhập một tệp từ máy tính khác, các danh sách cũ đã mất | Nhập sẽ thay thế tài khoản, live, bài đăng, hoạt động và người | Cơ sở dữ liệu từ trước nằm trong `Backups` của thư mục dữ liệu, có chữ "replaced" trong tên. Đóng ứng dụng và chép nó đè lên `tthostkit.sqlite3` để quay lại. Bản ghi và tệp chat không bị động đến. |

## Cập nhật

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Nút cập nhật thất bại | Việc tải bị gián đoạn hoặc không khớp với checksum của nó, hoặc một gói không cài được | Không mất gì: một bản cập nhật thất bại sẽ đặt phiên bản cũ trở lại. Thử lại, hoặc chạy trình cài đặt mới nhất. |
| "This release is not signed with the project's key; nothing was installed" | Ứng dụng kiểm tra chữ ký của mỗi bản cập nhật và bản này không có, hoặc có chữ ký sai | Không có gì được cài và không mất gì. Thử lại sau. Nếu nó vẫn vậy, đừng cài bản phát hành đó bằng tay: [báo cáo](#report-a-problem). |
| Ứng dụng quay về phiên bản cũ sau khi cập nhật | Phiên bản mới không khởi động được trên máy tính này, nên ứng dụng đã hoàn tác bản cập nhật | Nó sẽ không tự cài phiên bản đó lần nữa trong một tuần. Xem Logs để biết lý do và [báo cáo](#report-a-problem); **Install and restart** trên trang About thử lại khi bạn chọn. |
| Ứng dụng vẫn hiện phiên bản cũ | Nó chưa khởi động lại | Bấm chuột phải vào biểu tượng khay → **Quit**, rồi mở lại ứng dụng. |

## Trên Mac

Bản Mac là bản beta chưa được thử trên một chiếc Mac thật. Xem [Tôi dùng được trên Mac không?](faq.md#can-i-use-it-on-a-mac)

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| "No Mac download for this chip yet" | Bản phát hành đó không có tệp Mac | Dùng bản phát hành mới nhất; các tệp Mac có từ 2.0.6. |
| Ứng dụng không mở trên một Mac Apple-silicon | Bản dựng dành cho Intel và cần Rosetta | Trong Terminal: `softwareupdate --install-rosetta` |
| Việc ghi không bắt đầu | ffmpeg chưa được cài | Trong Terminal: `brew install ffmpeg` (Homebrew ở brew.sh). |
| Ghi ứng dụng thất bại, hoặc hình ảnh đen | Mac chưa được cho phép ghi màn hình | System Settings → Privacy & Security → Screen Recording → cho phép TT HostKit, rồi bắt đầu lại. |
| Một tệp .dmg đã tải bị chặn | Nó không được ký | Cài bằng dòng Terminal thay thế. |
| Ứng dụng tự đóng khi thoát chế độ trình chiếu | Đã sửa trong 2.2.3 | Cập nhật lên phiên bản mới nhất. Lỗi này chỉ thấy trong các kiểm tra Mac tự động. |

## Đặt lại cài đặt

Đóng ứng dụng, đổi tên `%APPDATA%\TTHostKit\settings.json` (trên Mac: `~/Library/Application Support/TTHostKit/settings.json`), và khởi động lại ứng dụng. Tài khoản, bản ghi và lịch sử của bạn không nằm trong tệp đó và không bị động đến.

## Báo cáo sự cố

[Mở một issue](https://github.com/tthostkit/tthostkit/issues/new/choose) và bao gồm:

1. phiên bản ứng dụng, từ **About**;
2. Windows hay Mac, và phiên bản của nó;
3. bạn đã làm gì, bạn mong đợi gì, và điều gì đã xảy ra thay vào đó;
4. 50 dòng cuối của `Logs\tthostkit.log`. Xóa bất kỳ tên người dùng nào bạn không muốn công khai.
