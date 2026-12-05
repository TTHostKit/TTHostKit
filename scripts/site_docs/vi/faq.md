# FAQ: làm thế nào để…?

Câu trả lời ngắn, nhóm theo việc bạn muốn làm. Mỗi câu cho biết nên bấm vào đâu.

Ba điều dùng được gần như ở mọi nơi và đáng học trước:

1. **Mũi tên và ba dấu chấm** ở cuối một hàng: mũi tên mở hàng đó, ba dấu chấm mở menu của nó. Bấm chuột phải cũng mở đúng menu đó.
2. **Ctrl+K** nhảy tới bất kỳ tài khoản, người xem, người theo dõi, trang hay thao tác nào chỉ bằng vài chữ cái.
3. **Rê chuột** lên bất kỳ nút hay cài đặt nào để xem gợi ý một dòng.

## Mục lục

1. [Thiết lập](#1-getting-set-up)
2. [Tài khoản](#2-accounts)
3. [Cảnh báo](#3-alerts)
4. [Xem một buổi live](#4-watching-a-live)
5. [Ghi hình](#5-recording)
6. [Battle và trò chơi](#6-battles-and-games)
7. [Xem lại một buổi live đã qua](#7-replaying-a-past-live)
8. [Mọi người: người tặng quà, người xem và người theo dõi](#8-people-gifters-viewers-and-followers)
9. [Số liệu cho host](#9-numbers-for-hosts)
10. [Tìm kiếm](#10-searching)
11. [Bài đăng và story](#11-posts-and-stories)
12. [Clip, reel và xuất dữ liệu](#12-clips-reels-and-exports)
13. [Di chuyển trong ứng dụng](#13-getting-around)
14. [Lưu trữ, dọn dẹp và quyền riêng tư](#14-storage-clean-up-and-privacy)
15. [Cập nhật](#15-updates)
16. [Khi có sự cố](#16-when-something-is-wrong)
17. [Về ứng dụng](#17-about-the-app)
18. [Chụp và chia sẻ](#18-capturing-and-sharing)
19. [Phân tích và báo cáo](#19-analytics-and-reports)
20. [Công cụ hỗ trợ live và công cụ cho host](#20-live-helpers-and-host-tools)
21. [Làm việc theo nhóm](#21-working-with-a-team)

---

## 1. Thiết lập

### Cài đặt như thế nào?
Cách dễ nhất: tải [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), mở ra và bấm **Install**. Windows hiện cảnh báo màu xanh vì tệp không được ký bằng chứng chỉ trả phí: bấm **More info**, rồi **Run anyway**.

Hoặc dán dòng này vào PowerShell rồi nhấn Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Nó cài ứng dụng, đặt biểu tượng trên màn hình nền và trong menu Start, rồi khởi động ứng dụng. Xem [Getting started](getting-started.md).

### Tôi có dùng được trên Mac không?
Có, dưới dạng **bản beta chưa được thử trên Mac thật**. Nó chỉ được dựng và kiểm tra trên máy Mac của GitHub, nên hãy báo lại những gì bạn gặp. Mở **Terminal**, dán dòng này và nhấn Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Nó đặt TT HostKit vào thư mục Applications của chính người dùng bạn, nơi Launchpad và Spotlight tìm thấy. Nó không hỏi mật khẩu và không cài thêm gì khác. Chạy lại đúng dòng đó để cập nhật. Để gỡ, thêm ` -s -- --uninstall` vào cuối dòng; bản ghi, dữ liệu và cài đặt của bạn được giữ lại.

Điểm khác trên Mac:

- Nó nằm ở **thanh menu** trên cùng màn hình, không nằm ở khay hệ thống.
- Cảnh báo có tiêu đề, nội dung và âm thanh, nhưng không có nút hay hình ảnh, và Mac liệt kê chúng dưới tên "Script Editor". Cảnh báo đầu tiên có thể yêu cầu bạn cho phép thông báo.
- Ghi hình cần **ffmpeg**, không được cài sẵn cho bạn. Với Homebrew: `brew install ffmpeg`.
- Bản ghi của chính ứng dụng chỉ mang âm thanh của các trình phát live, phát lại và bài đăng.
- Lần đầu bạn ghi ứng dụng, Mac hỏi có cho TT HostKit ghi màn hình không: hãy cho phép trong System Settings → Privacy & Security → Screen Recording, rồi bắt đầu ghi lại.
- Bản dựng dành cho Mac Intel. Mac dùng chip Apple chạy nó qua Rosetta, và Apple sẽ đề nghị cài đặt.
- **Start with Windows** được gọi là **Start at login**.

### Tôi có hai biểu tượng "TT HostKit" trên Desktop, hoặc biểu tượng không làm gì cả. Vì sao?
Desktop của bạn được OneDrive chia sẻ giữa các máy tính. Biểu tượng tạo trên một máy trỏ tới tệp của máy đó, nên trên máy kia nó không làm gì. Từ phiên bản 2.0.6, trình cài đặt để yên biểu tượng của máy kia và tạo cho mỗi máy một biểu tượng riêng, tên là **TT HostKit (tên máy)**. Hãy dùng biểu tượng có tên máy này, hoặc mục trong menu Start, vốn không bao giờ được chia sẻ.

### Tôi có cần tài khoản TikTok không?
Không. Mọi thứ chạy trên các trang công khai mà không cần đăng nhập. Đăng nhập là tùy chọn; xem [How do I sign in to TikTok?](#how-do-i-sign-in-to-tiktok)

### Làm sao để ứng dụng khởi động cùng Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** quyết định cửa sổ có mở ra hay ứng dụng khởi động lặng lẽ trong khay. Cách này cũng dùng được ở bản Microsoft Store.

### Làm sao để ứng dụng vẫn chạy khi tôi đóng cửa sổ?
Settings → General → **Close button hides to tray**. Khi tắt mục này, đóng cửa sổ sẽ thoát ứng dụng. Để thoát từ khay, bấm chuột phải vào biểu tượng khay và chọn **Quit**.

### Làm sao để chuyển giữa nền tối và nền sáng?
Bấm **Light** hoặc **Dark** ở cuối thanh bên, hoặc chọn Settings → General → **Theme**.

### Tôi có dùng được ứng dụng bằng ngôn ngữ của mình không?
Có, nếu đó là một trong 26 ngôn ngữ: Tiếng Anh, Gujarati, Nepal, Ả Rập, Bengal, Trung (giản thể), Trung (phồn thể), Hà Lan, Filipino, Pháp, Đức, Hindi, Indonesia, Ý, Nhật, Hàn, Malay, Ba Lan, Bồ Đào Nha, Nga, Tây Ban Nha, Thái, Thổ Nhĩ Kỳ, Ukraina, Urdu và Việt. Chọn ở một trong ba nơi:

1. màn hình đầu tiên của phần thiết lập, lần đầu ứng dụng khởi động;
2. Settings → General → **Language**;
3. bấm chuột phải vào biểu tượng khay → **Language**.

Ứng dụng đổi ngay lập tức, không cần khởi động lại, và ứng dụng điện thoại cũng đổi theo. Tiếng Ả Rập và tiếng Urdu được bố trí từ phải sang trái. Ngày tháng, số và dạng số nhiều theo ngôn ngữ. Cửa sổ đã mở riêng, như phát lại hoặc co-pilot, sẽ hiện ngôn ngữ mới khi bạn mở lại. Xem [Language](user-guide.md#language) trong hướng dẫn sử dụng.

### Làm sao để quay lại tiếng Anh?
Bấm nút ghi **English** bên cạnh danh sách Language (Settings → General, hoặc màn hình đầu tiên của phần thiết lập). Nút này luôn được viết bằng tiếng Anh, có hình quả địa cầu. Hoặc bấm chuột phải vào biểu tượng khay → **Language** → **English**, mục đầu tiên.

### Một bản dịch bị sai. Sửa thế nào?
Các bản dịch do máy thực hiện và chưa được người bản ngữ của từng ngôn ngữ đọc lại, nên mọi chỉnh sửa đều được hoan nghênh. Có hai cách:

1. [Mở một issue](https://github.com/tthostkit/tthostkit/issues) ghi rõ ngôn ngữ, đoạn văn như ứng dụng hiển thị, nó nằm ở đâu và nó nên viết thế nào.
2. Tự sửa: mỗi ngôn ngữ là một tệp, `tthostkit/locale/<code>.json`, trong đó mỗi văn bản tiếng Anh có bản dịch ngay bên cạnh. Sửa văn bản rồi mở một pull request. [The app in other languages](translating.md#8-translating-a-language) có các bước và quy tắc, chẳng hạn giữ nguyên mọi `{placeholder}`.

### Vì sao vẫn còn một số chữ bằng tiếng Anh?
Một số thứ được để nguyên tiếng Anh hoặc giữ như ban đầu, có chủ ý:

1. **Chat, tên, tên quà và tiêu đề live** hiển thị đúng như TikTok gửi. Ứng dụng không dịch những gì mọi người viết, và ghi chú của riêng bạn giữ nguyên như bạn đã gõ.
2. **Một vài nút của hệ thống**, như Yes, No và Cancel, vẫn bằng tiếng Anh.
3. **Từ khóa bạn gõ.** Khi một cài đặt yêu cầu bạn gõ từ khóa trong danh sách nó hiển thị, từ khóa là từ tiếng Anh được hiển thị: ứng dụng chỉ hiểu những từ đó.
4. **Các tên** TT HostKit, TikTok, Discord, Telegram, ntfy và ffmpeg, cùng tên tệp và thư mục.
5. **Trang web, phần trợ giúp này và trình cài đặt** chỉ có tiếng Anh.
6. **Mục cũ.** Một cảnh báo đã có trong Activity giữ nguyên ngôn ngữ nó được viết.

Nếu cả một câu của chính ứng dụng vẫn bằng tiếng Anh trong khi phần còn lại đã được dịch, bản dịch đó bị thiếu hoặc bị từ chối vì lỗi: hãy [báo cáo](https://github.com/tthostkit/tthostkit/issues).

### Làm sao để ẩn hoặc ghim thanh bên?
Bấm vào chiếc ghim ở đầu thanh bên. Khi không ghim, nó thu nhỏ thành các biểu tượng và trượt mở ra khi bạn rê chuột vào.

### Có quá nhiều cài đặt. Cái nào quan trọng?
Mở Settings → **Essentials**: hai chục cài đặt hầu hết mọi người cần, trên một trang. Mọi thứ còn lại nằm trong mục riêng dưới **Advanced**. Ô tìm kiếm tìm trong mọi cài đặt và cho biết nó tìm thấy bao nhiêu.

### Làm sao để ẩn những phần của ứng dụng mà tôi không bao giờ dùng?
Settings → Essentials → **Show these areas**. Tắt Browse, Analytics, Search, Activity, Recordings hoặc live co-pilot và nó sẽ rời khỏi menu. Không có gì bị xóa; bật lại bất cứ lúc nào.

### Làm sao để xem lại phần thiết lập lần đầu?
Settings → Essentials → **Run setup again**, ở cuối trang. Nó thay đổi đúng những cài đặt như trang Settings.

### TikTok chỉ dùng được với tôi qua VPN. Có gì cần đặt không?
Kết nối VPN và ứng dụng sẽ dùng nó. Nếu bạn dùng proxy, nhập vào Settings → Network → **Proxy**. Khi không thể truy cập TikTok, thanh bên ghi **Offline** và các lượt kiểm tra chờ thay vì báo lỗi.

### Làm sao để đăng nhập TikTok?
1. Vào Settings → **TikTok account** và bấm **Sign in to TikTok**.
2. Đăng nhập trên trang riêng của TikTok, mở ngay trong ứng dụng. Ứng dụng không bao giờ thấy hay lưu mật khẩu của bạn.
3. Tùy chọn: bật **Use my sign-in for checks** để việc tải xuống và kiểm tra dùng phiên đăng nhập của bạn.

Đăng xuất cũng ở cùng chỗ đó.

---

## 2. Tài khoản

### Làm sao để chỉ thấy một tài khoản ở mọi nơi?
Chọn nó ở công tắc tài khoản trên đầu mọi trang, bên cạnh Back. Khi đó mọi trang chỉ hiện tài khoản đó, cho đến khi bạn bấm **✕** bên cạnh công tắc hoặc chọn **All accounts**. Cảnh báo vẫn đến cho mọi tài khoản. Xem [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### Làm sao để thêm một tài khoản để theo dõi?
1. Mở **Accounts** và bấm **Add account**.
2. Dán một @username hoặc một liên kết hồ sơ. Bạn có thể dán nhiều cái cùng lúc.

Chỉ chấp nhận tên người dùng và liên kết hồ sơ TikTok. Khi bạn dán, ô cho biết sẽ thêm những tài khoản nào và đoạn nào không phải tên người dùng. Lần kiểm tra đầu tiên diễn ra lặng lẽ: các bài đăng có sẵn được ghi nhận, không được thông báo.

### Làm sao để giữ một tài khoản ở đầu mọi danh sách?
Mở nó và bấm **Pin**, hoặc bấm chuột phải vào nó → **Pin to the top of every list**. Tài khoản được ghim đứng đầu trong mọi danh sách tài khoản. **Unpin** cũng ở những chỗ đó.

### Làm sao để thêm một người tôi thấy trong danh sách?
Bấm chuột phải vào họ ở bất kỳ đâu (người tặng quà, người theo dõi, khách mời, tên trong chat) và chọn **Start watching this account**.

### Làm sao để ngừng theo dõi một tài khoản?
1. Để tạm dừng, mở tài khoản và tắt **Monitoring**, hoặc bấm chuột phải vào nó và chọn **Pause monitoring**.
*Thay đổi trong 2.3.1 (ngày 5 tháng 12 năm 2026): thùng rác giờ nằm trong **More** → **Stop watching and remove…** của tài khoản.*

2. Để xóa, mở tài khoản và bấm biểu tượng thùng rác. Hộp thoại đếm các tệp đã lưu của nó; đánh dấu **Also remove its library** và chúng sẽ vào Thùng rác. Thư mục có bản ghi được đánh dấu Keep for ever vẫn ở nguyên chỗ cũ.

### Làm sao để kiểm tra một tài khoản ngay bây giờ?
Mở nó và bấm **Check now**, hoặc bấm chuột phải vào nó và chọn **Check now**. **F5** kiểm tra mọi tài khoản.

### Làm sao để cho một tài khoản cài đặt riêng?
*Thay đổi trong 2.3.1 (ngày 5 tháng 12 năm 2026): **Overrides** giờ nằm trong **More** của tài khoản, ở đây và trong các câu trả lời bên dưới.*

Mở tài khoản và bấm **Overrides**. Bạn có thể đặt giờ kiểm tra, ghi hình, tải xuống và cảnh báo riêng cho nó. Những cài đặt được đánh dấu **per account** trên trang Settings là những cài đặt bạn có thể ghi đè.

### Làm sao để xem lịch sử người theo dõi của một tài khoản?
Mở tài khoản. Tab **Overview** có biểu đồ người theo dõi; chọn 24 hours, 7 days, 30 days hoặc all.

### Vì sao một tài khoản hiện "Issue"?
Mở nó và đọc dòng bên dưới các nút. Nguyên nhân thường gặp là tên người dùng sai, tài khoản đã chuyển sang riêng tư hoặc bị xóa, hoặc TikTok tạm giới hạn việc kiểm tra. Xem [When something is wrong](#16-when-something-is-wrong).

---

## 3. Cảnh báo

### Làm sao để tắt cảnh báo cho một tài khoản?
Accounts → chọn tài khoản → **Overrides** → **Notifications** → chuyển **Alerts on** sang Custom rồi tắt. Tài khoản đó vẫn xuất hiện trong Activity; chỉ là không còn cửa sổ bật lên và cảnh báo điện thoại.

### Làm sao để cho một tài khoản âm thanh cảnh báo riêng?
Accounts → chọn tài khoản → **Overrides** → **Notifications**. Chuyển **Which sound** sang Custom và chọn một âm thanh Windows, **My own sound file** (một tệp .wav bạn chọn bên dưới) hoặc **No sound**. **Hear its alert** ở trên cùng phát thử. Âm thanh cho mọi người khác nằm ở Settings → Notifications.

### Làm sao để nhận cảnh báo trên điện thoại?
1. Cài ứng dụng **ntfy** miễn phí từ Play Store hoặc App Store.
2. Trong Settings → **Notifications**, quét mã QR bằng điện thoại và chạm Subscribe.
3. Bật **ntfy push to phone** và bấm **Send test to phone**.

Nếu bản thử không đến, xem [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### Tôi có dùng TT HostKit trên điện thoại được không?
Có, trên Wi-Fi nhà bạn. Settings → **Phone app** → bật **Phone app**, rồi hướng camera điện thoại vào mã và mở liên kết. Trình duyệt trên điện thoại hiện ai đang live, mọi live đã lưu cùng bản ghi và chat, người tặng quà và phân tích, và có thể bắt đầu ghi hình. Không cài gì và không gửi gì lên internet. Hướng dẫn từng bước là [TT HostKit on your phone](phone.md#part-2-the-phone-app).

### Ứng dụng điện thoại có phải là một ứng dụng riêng không? Tôi có mở được nó trên máy tính bảng hay máy tính khác không?
Nó là ứng dụng đồng hành của ứng dụng trên PC, không phải một ứng dụng riêng: PC theo dõi và ghi hình, còn ứng dụng đồng hành hiển thị chúng. Đó là một trang web do PC của bạn phục vụ, nên mọi trình duyệt hiện đại trong mạng nhà bạn đều mở được. Máy tính bảng quét mã như điện thoại. Trên máy tính khác, bấm **Copy link** trong Settings → Phone app, gửi liên kết cho chính bạn và mở nó ở đó. Xem [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Làm sao để ghép nối điện thoại?
1. Settings → **Phone app** → bật **Phone app**. Nếu Windows Firewall hỏi, cho phép trên mạng **Private**.
2. Để điện thoại cùng Wi-Fi với PC.
3. Hướng camera điện thoại vào mã trên trang đó và chạm vào liên kết.

Để đặt lên màn hình chính: trong Chrome chạm **⋮** → **Add to Home screen**; trong Safari chạm **Share** → **Add to Home Screen**.

### Điện thoại của tôi không mở được ứng dụng điện thoại. Vì sao?
Gần như luôn là một trong ba lý do: điện thoại đang dùng dữ liệu di động hoặc Wi-Fi khách thay vì Wi-Fi của PC; Windows Firewall đang chặn (cho phép **Python** trên mạng **Private**); hoặc VPN trên PC đang giấu nó khỏi mạng nhà bạn (bật "allow local network access" của VPN). Mọi trường hợp, cùng cách khắc phục, nằm trong [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong).

### Người khác có mở được ứng dụng điện thoại của tôi không?
Chỉ khi có khóa ghép nối, và chỉ từ mạng của chính bạn. Khóa của bạn nằm trong mã bạn quét: đừng chia sẻ ảnh của nó. Nếu có thể nó đã bị lộ, bấm **New key** trong Settings → Phone app: việc này chỉ đổi mã của riêng bạn, nên các điện thoại ghép với nó quét mã mới, còn những người bạn đã thêm giữ liên kết riêng của họ. Để cho người hỗ trợ vào, đừng đưa mã của bạn: [cho họ một liên kết riêng](#how-do-i-let-a-helper-use-the-phone-app). Ứng dụng điện thoại không bao giờ xóa được gì, và khi **Let the phone make changes** tắt thì nó chỉ xem được.

### Làm sao để xem lại một live trên điện thoại?
Trong ứng dụng điện thoại mở **Replays**, chạm một live được đánh dấu **Recorded**, rồi bấm phát. Chat, quà và battle cuộn khớp với video; chạm bất kỳ dòng, đoạn nổi bật hay khách mời nào để nhảy tới đó. Bản ghi lưu dạng MP4 phát được trên điện thoại.

### Làm sao để chọn những gì tôi được cảnh báo?
Settings → Notifications có một hàng cho mỗi loại sự kiện, với một công tắc cho cửa sổ bật lên của Windows và một cho điện thoại của bạn. Các sự kiện là: bắt đầu live, live kết thúc, bài đăng mới, story mới, khách mời tham gia, một tài khoản đang theo dõi là khách mời ở nơi khác, một người đang theo dõi xuất hiện trong khán giả, một từ khóa được nói trong chat, đổi biệt danh, tiểu sử hoặc ảnh đại diện, cột mốc người theo dõi, ghi hình xong, một live không được ghi, một bài đăng bùng nổ, một live đã lên kế hoạch sắp bắt đầu, bài đăng đã tải, lỗi lặp lại, cập nhật ứng dụng, bản tổng hợp hằng tuần. Một số hàng nằm dưới **Advanced** trên trang đó.

### Làm sao để tắt tiếng cảnh báo một lúc?
Bấm **Quiet** ở cuối thanh bên, hoặc bấm chuột phải vào biểu tượng khay và chọn **Do not disturb**. Việc kiểm tra vẫn tiếp tục; chỉ cảnh báo dừng.

### Làm sao để nhận cảnh báo khi một từ được nói trong chat live?
Settings → Live → **Chat keywords to alert on**. Nhập các từ cách nhau bằng dấu phẩy, ví dụ tên bạn hoặc "collab". Dấu phẩy của bàn phím tiếng Nhật, Trung, Ả Rập hay Urdu dùng được như dấu phẩy thường.

### Làm sao để nhận cảnh báo khi một người cụ thể xuất hiện trong live của ai đó?
Settings → **Guests & audience** → **Extra people to spot**. Nhập @username của họ. Những người bạn đã theo dõi được nhận ra tự động. Ứng dụng thấy những người chat, tặng quà, thả tim, theo dõi, chia sẻ hoặc có thứ hạng; nó không thấy tên những người xem im lặng, trừ khi TikTok báo họ vào phòng.

### Làm sao để nhận cảnh báo khi ai đó tham gia live với tư cách khách mời?
Khách mời của các host đang theo dõi được phát hiện tự động. Để được báo về mọi khách mời, bật Settings → Guests & audience → **Alert on every guest**.

### Làm sao để đổi tốc độ ứng dụng phát hiện mọi thứ?
*Đã sửa ngày 5 tháng 12 năm 2026: từ phiên bản 2.2.1, các live được kiểm tra mỗi phút theo mặc định, không phải mỗi 2 phút như dòng tiếp theo nói.*

Settings → **Monitoring**. Theo mặc định các live được kiểm tra mỗi 2 phút, hồ sơ mỗi 15, bài đăng mỗi 20 và story mỗi 30. Thời gian ngắn hơn trên nhiều tài khoản có nguy cơ khiến TikTok giới hạn bạn.

Quanh giờ trong ngày mà một tài khoản thường lên live (từ nửa giờ trước đến một giờ sau, dựa theo các live trong bốn tuần qua), việc kiểm tra live chạy dày gấp đôi, nhưng không bao giờ dày hơn mỗi 30 giây. Tắt việc này bằng Settings → Monitoring → **Check more often near usual live times**. Một lần xem live thất bại đơn lẻ được thử lại sau 15 giây; sau nhiều lần thất bại liên tiếp, thời gian chờ dài nhất là 10 phút. Trong khi hoàn toàn không truy cập được TikTok, ứng dụng kiểm tra kết nối mỗi 20 giây.

**Sau khi cập nhật lên 2.2.1, các khoảng thời gian của tôi đã đổi.** Ở nơi cài đặt của bạn vẫn là giá trị mặc định cũ (120 giây cho live, 3600 giây cho thời gian chờ dài nhất, 60 giây cho kiểm tra kết nối), chúng được chuyển sang giá trị mới một lần. Giá trị bạn tự chọn được để nguyên, và bạn có thể đặt lại giá trị cũ trong Settings → Monitoring.

### Tôi không nhận được cửa sổ bật lên trên Windows. Vì sao?
Kiểm tra Windows Settings → System → Notifications → TT HostKit, và tắt Do Not Disturb hoặc Focus. Sau đó bấm **Test Windows toast** trong Settings → Notifications.

---

## 4. Xem một buổi live

### Làm sao để xem một live?
1. Mở **Live**. Những người đang live ở đầu danh sách.
2. Bấm vào một người. Video phát bên trái, các tab ở bên phải.

Nút **Watch** cũng xuất hiện trên Dashboard, trong cảnh báo và trong mọi menu chuột phải khi ai đó đang live.

### Các tab bên cạnh video là gì?
| Tab | Nó hiển thị gì |
|---|---|
| Chat | Bình luận, quà, lượt theo dõi và lượt vào phòng ngay khi chúng xảy ra |
| Gifts | Mọi món quà, mới nhất trước |
| Top gifters | Mọi người đã tặng quà kể từ khi ứng dụng kết nối, với kim cương, số quà và tỷ lệ |
| Ranking | Bảng xếp hạng riêng của TikTok cho phòng |
| People | Mọi người từng thấy trong phòng và mỗi người đã làm gì |
| Guests | Ai đang trên màn hình cùng host |
| Stats | Đang xem, đỉnh, tổng người xem, thời gian, bình luận, quà, kim cương, người tặng quà, lượt theo dõi, lượt thích |

### Làm sao để xem người tặng quà hàng đầu và số liệu đầy đủ của cả một live đã ghi?
Mở phần phát lại và chọn tab **Whole live**. Nó có số liệu cuối cùng, bảng xếp hạng người tặng quà đầy đủ, cách quà được phân bổ, những món quà lớn nhất, loại quà, battle, trò chơi và những người chat nhiều nhất. Ở tab **Top gifters**, chuyển từ **Up to this moment** sang **Whole live** để xem bảng xếp hạng cuối cùng.

### Vì sao Top gifters khác với Ranking?
Chúng đo những thứ khác nhau. **Top gifters** là số kim cương từ quà mà chính ứng dụng đếm được sau khi nó kết nối. **Ranking** là bảng xếp hạng của TikTok theo điểm của TikTok, có thể gồm cả phần tặng từ trước khi ứng dụng tham gia. TikTok chỉ gửi vài người đứng đầu hiện tại; ứng dụng giữ lại tất cả những ai nó đã xếp hạng.

### Tôi có thấy được mọi người đang xem không?
Không công cụ nào liệt kê được mọi người xem im lặng. Tab **People** liệt kê mọi người mà TikTok báo: người chat, tặng quà, thả tim, theo dõi, chia sẻ, vào phòng hoặc có thứ hạng. Lọc theo Gifters, Chatters, Followed or shared, Likers hoặc Only watched.

### Làm sao để tra một người từ chat?
Bấm hoặc bấm chuột phải vào tên họ trong chat. Menu cho hồ sơ của họ, Gifter profile, bình luận và quà của họ, và Start watching.

### Làm sao để đánh dấu một khoảnh khắc để quay lại?
Bấm **Mark** trong trình xem, hoặc **Ctrl+M**. Các dấu hiện thành đoạn nổi bật cho live đó.

### Làm sao để mở trang TikTok của họ?
Bấm **Profile**, hoặc nút la bàn trong trình xem. Nó mở trong trình duyệt riêng của ứng dụng (trang **Browse**).

### Làm sao để trình xem tự mở khi ai đó lên live?
Settings → Live → **Auto-open live viewer**. Dùng Overrides để chỉ làm vậy cho một tài khoản.

---

## 5. Ghi hình

### Làm sao để bản ghi tốn ít dung lượng hơn?
Settings → Live → **Make recordings smaller**. Sau khi một live kết thúc, ứng dụng mã hóa lại bản ghi ở mức bạn chọn: Light, Balanced, Strong, Smallest, hoặc Custom với các con số của riêng bạn. Nó dùng bộ xử lý một lúc và không bao giờ đụng tới bản ghi cho đến khi bản nhỏ hơn hoàn tất. Để chỉ làm cho một tài khoản, đặt trong Overrides → Live & recording của tài khoản đó.

### Làm sao để chỉ giữ vài bản ghi gần nhất của một tài khoản?
Settings → Live → **Recordings to keep per account**. 0 là giữ tất cả. Với 5, bản mới thứ sáu và cũ hơn vào Thùng rác sau mỗi bản ghi mới. Mỗi tài khoản có thể có con số riêng trong Overrides.

### Làm sao để ghi một live?
Bấm **Record** trong trình xem. Nút hiển thị rõ khi đang ghi. Bấm lần nữa để dừng.

### Làm sao để tự động ghi mọi live?
Settings → Live → **Auto-record lives**. Để chỉ ghi một số tài khoản, để tắt mục này và bật nó trong **Overrides** của từng tài khoản.

### Bản ghi nằm ở đâu?
`Recordings\<username>` bên trong thư mục dữ liệu của bạn. Trong ứng dụng: trang **Recordings** liệt kê mọi bản ghi của mọi tài khoản, và tab **Recordings** của một tài khoản liệt kê bản ghi của riêng nó. About → Locations cho biết thư mục.

### Tôi cần gì để ghi hình?
ffmpeg. Nếu ghi hình không bắt đầu, chạy `winget install Gyan.FFmpeg`, hoặc đặt đường dẫn trong Settings → Live → **ffmpeg**.

Bản Microsoft Store không bao giờ tự cài ffmpeg (ứng dụng Store không được tải chương trình), nên với bản đó hãy cài một lần bằng dòng lệnh ở trên.

### Làm sao để bản ghi không làm đầy ổ đĩa?
1. Settings → Live → **Maximum recording length** và **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) có thể xóa bản ghi cũ hơn một số ngày, hoặc giữ bản ghi dưới một dung lượng.

### Tôi có khởi động lại ứng dụng khi đang ghi được không?
Được. Thoát từ khay, hoặc khởi động lại sau khi cập nhật, sẽ hoàn tất tệp ghi trước. Một tệp mới bắt đầu khi ứng dụng kết nối lại, và Replay nối cả hai trên một dòng thời gian.

### Tôi xem mọi bản ghi ở đâu?
Mở **Recordings** trong menu (Ctrl+5): mọi bản ghi của mọi tài khoản, mới nhất trước. Tìm theo tên hoặc ngày, hoặc chọn một tài khoản. **Play** mở nó cùng chat và quà.

### Làm sao để biết việc ghi hình đang hoạt động?
Recordings → **Status and missed lives**. Thẻ ghi **Recording**, **Armed** hoặc **Not armed** trong một câu, liệt kê những tài khoản nào được ghi tự động và vì sao những tài khoản khác thì không, và hiển thị dung lượng trống của ổ đĩa chứa bản ghi.

### Làm sao để chắc chắn một bản ghi không bao giờ bị xóa?
Ở trang **Recordings** chọn nó và bấm **Keep for ever** (cũng có trong menu ba chấm, và trong tab Recordings của một tài khoản). Không việc dọn dẹp nào xóa nó, hay xóa chat và quà của live đó, dù quy tắc nói gì, và "Recordings to keep per account" bỏ qua nó. Xóa tay sẽ hỏi bạn về nó theo tên trước.

### Làm sao để biết một live không được ghi?
Bạn nhận một cảnh báo nói rõ lý do, ví dụ ổ đĩa đầy hoặc không tìm thấy ffmpeg, và live đó được liệt kê dưới **Recordings → Status and missed lives** và trên Dashboard. Một live chỉ được ghi một phần cũng được liệt kê, kèm phần còn thiếu.

### Tối qua ứng dụng đã tắt. Tôi có bỏ lỡ live nào không?
Ứng dụng không thể biết, nên nó nói thẳng như vậy: các tài khoản bạn ghi có ghi chú "may have been missed" kèm thời gian ứng dụng đã tắt, dưới Recordings → Status and missed lives. Nó chỉ được ghi nhận khi ứng dụng vắng mặt hai mươi phút trở lên, và không có cảnh báo cho việc đó.

### Làm sao để đưa một bản ghi sang điện thoại?
Ở trang Recordings bấm ba chấm trên bản ghi → **Send to phone…** và quét mã bằng điện thoại đã ghép với ứng dụng điện thoại, cùng Wi-Fi. Nó phát ở đó và trình duyệt điện thoại có thể lưu nó. Mã đó không chứa khóa, nên điện thoại chưa ghép sẽ được yêu cầu ghép trước. Ứng dụng điện thoại phải đang bật.

---

## 6. Battle và trò chơi

### Làm sao để xem điểm của một battle?
Mở live. Khi host đang trong một battle, thanh điểm xuất hiện phía trên video với cả hai điểm số, thời gian còn lại và những người ủng hộ hàng đầu của mỗi bên. Nó hiển thị kết quả khi battle kết thúc.

### Còn battle theo đội thì sao?
Thanh coi mỗi đội là một bên, đặt tên theo các host của đội, với tổng điểm đội và điểm riêng của từng host bên dưới. Với ba host hoặc đội trở lên, nó thành một danh sách xếp hạng. TikTok đặt tên các host khi battle bắt đầu, nên nếu bạn vào giữa battle, một host chưa có tên hiện là "Host" kèm phần cuối id của họ cho đến khi battle tiếp theo bắt đầu.

### Bảng trong một live nhiều khách mời là gì?
Khi nhiều người cùng trên màn hình, TikTok cho mỗi người điểm. Ứng dụng hiển thị chúng thành một bảng xếp hạng phía trên video: mọi người trên màn hình, người cao nhất trước, host được đánh dấu.

### Điểm có được lưu không?
Có, cùng với chat, từ phiên bản 1.4.0 (battle) và 1.5.0 (điểm nhiều khách mời). Replay hiển thị chúng tại thời điểm đang phát, và tab **Stats** của một live đã qua liệt kê các battle và trò chơi của nó. Các live lưu bởi phiên bản cũ hơn không có điểm được lưu.

---

## 7. Xem lại một buổi live đã qua

### Làm sao để xem lại một live đã qua?
1. Mở **Live** và chọn tài khoản (tài khoản ngoại tuyến được liệt kê dưới các tài khoản đang live).
2. Chọn **Past lives** và mở live: bấm mũi tên ở cuối hàng của nó, hoặc bấm đúp.
3. Tab **Replay** phát bản ghi cùng chat và quà chuyển động khớp theo.

Bạn cũng có thể mở một bản ghi ở trang **Recordings**, hoặc bấm chuột phải vào bất kỳ live đã qua và chọn **Replay with chat and gifts**.

### Tôi làm được gì trong Replay?
1. Bấm vào bất kỳ dòng nào để nhảy video tới đó.
2. Dùng dòng thời gian: màu tím là phần đã ghi, dấu vàng là những món quà lớn nhất, xanh dương là khách mời tham gia, đỏ đánh dấu battle bắt đầu hoặc kết thúc. Trỏ gần một dấu để đọc nó là gì; bấm để nhảy tới ngay trước nó. Chú giải dưới thanh nêu tên các màu.
3. Dùng các tab giống như khi live. Mỗi tab hiển thị live như lúc nó đang ở tại thời điểm đang phát, nên Top gifters và Ranking đầy dần khi bản ghi phát.
4. Lọc chat theo loại, hoặc tìm kiếm trong đó.
5. Đổi tốc độ lên tới 4×. **Space** phát và tạm dừng; **Left** và **Right** di chuyển 10 giây.

### Nếu live không được ghi thì sao?
Replay vẫn hoạt động. Nó chạy qua chat và quà theo đồng hồ riêng của chúng, không có video.

### Danh sách người tặng quà hàng đầu của cả live ở đâu?
Mở live đã qua và bấm tab **Gifts** bên cạnh Replay. **Top gifters** là bảng đầu tiên. Trong chính Replay, tab **Top gifters** hiển thị bảng xếp hạng tính đến thời điểm đang phát.

### Làm sao để nhảy thẳng tới một món quà, một khách mời hay một đoạn nổi bật?
Bấm đúp vào nó trong tab **Gifts**, **People** hoặc **Stats** của live đã qua. Replay mở tại thời điểm đó.

### Làm sao để xem số liệu của một live đã qua?
Tab **Stats** của live đã qua: thời gian live, đỉnh người xem, bình luận, kim cương, thu nhập ước tính, người theo dõi mới, biểu đồ từng phút, battle, trò chơi và đoạn nổi bật.

---

## 8. Mọi người: người tặng quà, người xem và người theo dõi

### Làm sao để biết mọi thứ về một người tặng quà?
Bấm chuột phải vào họ trong bất kỳ danh sách nào và chọn **Gifter profile**. Nó hiển thị:

1. nhóm của họ (whale, regular, new, lapsed, one-time, occasional) và việc họ tặng đang tăng hay giảm;
2. kim cương, giá trị ước tính, thứ hạng và tỷ lệ, các live họ đã tặng, trung bình mỗi live và món quà lớn nhất;
3. họ thường tặng vào lúc nào trong live, và bao nhiêu trong battle hoặc khi có khách mời trên màn hình;
4. một bảng từng live một và những món quà họ thích nhất.

Chọn **All time**, 90, 30 hoặc 7 days, hoặc **One live** ở trên cùng; mọi con số đổi theo.

### Làm sao để xem những người ủng hộ lớn nhất của tôi là ai?
Analytics → Gifters → **Gifters** liệt kê mọi người tặng quà kèm nhóm và xu hướng; lọc theo nhóm hoặc tìm theo tên. Gifters → **Supporters** liệt kê mọi người đã tặng quà hoặc chat.

### Làm sao để xem ai đang tặng nhiều hơn, và ai đang nguội dần?
Analytics → Gifters → Gifters có các danh sách **Rising**, **Slipping away** và **New gifters**, và **Who comes back**: trong số người tặng quà lần đầu của mỗi live, bao nhiêu người đã tặng lại.

### Làm sao để tìm những người ủng hộ đã ngừng đến?
Analytics → Gifters → Supporters → **Gone quiet** liệt kê những người ủng hộ hàng đầu đã vắng các live gần đây. Đặt số lượng trong Settings → Insights & clips → **Gone quiet after**.

### Làm sao để giữ một ghi chú riêng về một người xem?
Analytics → Gifters → Supporters → mở người xem và gõ vào ô ghi chú. Ghi chú ở lại trên PC của bạn, trừ khi bạn bật **Show notes about viewers in the phone app** (Settings → Phone app); khi đó mọi người đã ghép với ứng dụng điện thoại đều đọc được. Ô ghi rõ là loại nào: "Private note (only on this PC)" hoặc một ghi chú mà người đã ghép đọc được.

### Làm sao để xem người theo dõi và đang theo dõi của một tài khoản?
Mở tài khoản và chọn **Followers** hoặc **Following**. Danh sách hiển thị 100 người một lần kèm **Show more**, và **Search** tìm trong toàn bộ danh sách. **No longer listed** hiển thị những người đã rời đi.

### Làm sao để xuất người theo dõi ra bảng tính?
Mở tài khoản → Followers (hoặc Following) → **Export CSV**.

### Vì sao danh sách người theo dõi có ít người hơn hồ sơ nói?
TikTok chỉ đưa một phần của danh sách lớn, và mỗi lần một phần khác. Ứng dụng giữ lại mọi người nó đã nhận. Vì lý do đó không ai bị đánh dấu "no longer listed" trừ khi gần như toàn bộ danh sách được trả về.

### Làm sao để mở hồ sơ TikTok của ai đó?
Bấm chuột phải vào họ và chọn **View profile** (trong ứng dụng) hoặc **Open profile in web browser**. Bấm đúp vào một người theo dõi hoặc một người xem có thứ hạng cũng cho kết quả như vậy.

### Làm sao để xem mọi thứ một người đã nói hoặc đã gửi?
Bấm chuột phải vào họ và chọn **Find their comments and gifts**. Search mở ra trên người đó trong mọi live đã lưu.

---

## 9. Số liệu cho host

Mọi thứ ở đây được tính từ các live mà ứng dụng đã kết nối. Hãy theo dõi tài khoản của chính bạn để có số liệu của bạn.

### Làm sao để xem các live của tôi đang diễn ra thế nào nhìn chung?
Analytics → Host → **Scorecard**. Nó đưa ra các kết luận bằng câu đơn giản, tám con số chính kèm thay đổi giữa gần đây so với trước đó, một biểu đồ từng live mà bạn có thể chuyển giữa chín thước đo, mọi live trong một bảng, mức độ trung thành của khán giả và thành tích battle của bạn.

### Làm sao để xem báo cáo của một live?
Analytics → Host → **Broadcasts** → bấm vào live; báo cáo của nó hiện bên dưới. Hoặc mở từ Live → Past lives.

### Làm sao để xem tôi nhận những quà gì?
Analytics → Gifters → **Gifts**: tổng và giá trị, người tặng quà hàng đầu, loại quà, những món quà lớn nhất, cỡ quà, thời điểm quà đến, chuỗi quà và nhóm người tặng quà.

### Làm sao để xem live hay bài đăng nào mang lại người theo dõi?
Analytics → Audience → **Followers**. Mỗi lượt tăng hoặc giảm được tính cho live hoặc bài đăng gần nhất trước đó. Danh sách người theo dõi được đọc lại khoảng mỗi ngày một lần, nên một thay đổi chỉ được biết trong khoảng thời gian đó.

### Làm sao để xem một bài đăng đang hiệu quả ra sao?
Analytics → **Posts**. Scoreboard so sánh mọi bài đăng với mức thường của bạn, và **Post by post** hiển thị đường cong của một bài. Lượt xem và lượt thích được lấy mẫu theo thời gian, nên các đường cong được xây dựng dần từ ngày bạn bắt đầu.

### Làm sao để xem khách mời nào có ích?
Analytics → Audience → **Guests** so sánh thời gian của mỗi khách mời trên màn hình với phần còn lại của cùng live, và hiển thị khán giả chung giữa các host bạn theo dõi.

### Làm sao để tìm giờ tốt nhất để lên live?
Analytics → Host → **Best times**: một bản đồ nhiệt tuần theo giờ. Một giờ cần ít nhất 10 phút thời gian live mới được tính.

### Làm sao để dùng co-pilot trong live của chính tôi?
Bấm **Co-pilot** trong Analytics, hoặc nút con mắt trong trình xem. Một cửa sổ nhỏ luôn nằm trên cùng hiển thị các câu hỏi chưa trả lời, những người ủng hộ quay lại, những người chat lần đầu và mục tiêu của bạn. Bấm vào một câu hỏi khi bạn đã trả lời. Đặt mục tiêu của bạn trong Settings → **Live co-pilot**.

### Làm sao để nhận bản tổng hợp hằng tuần?
Bấm **Weekly digest** trong Analytics để tạo ngay. Nó cũng được tạo vào ngày và giờ trong Settings → **Weekly digest**, và tiêu đề có thể gửi tới điện thoại của bạn.

---

## 10. Tìm kiếm

### Làm sao để tìm một bình luận, quà hoặc người trong bất kỳ live đã lưu nào?
Mở **Search**. Gõ các từ, rồi thu hẹp:

1. theo loại: chat, gifts, follows, guests hoặc battles;
2. theo tài khoản và theo khoảng thời gian;
3. theo người (**From**);
4. theo cỡ quà (**Gifts from N diamonds**).

Bấm đúp vào một kết quả để phát lại đúng khoảnh khắc đó. **Export CSV** lưu các kết quả.

### Làm sao để tìm những món quà lớn nhất trong mọi live của tôi?
Search → **Gifts** → đặt **Gifts from 500 diamonds** (hoặc bất kỳ cỡ nào).

### Làm sao để tìm những gì ứng dụng nhận thấy, không phải những gì đã được nói?
Mở **Activity** và dùng các bộ lọc và ô tìm kiếm của nó. Bấm chuột phải vào một mục để chọn **Replay this moment of the live**.

### Làm sao để nhảy nhanh tới một tài khoản hoặc trang?
Nhấn **Ctrl+K** và gõ. Nó tìm tài khoản, người xem, người theo dõi, trang và thao tác.

---

## 11. Bài đăng và story

### Làm sao để tự động lưu bài đăng mới?
Nó được bật theo mặc định: Settings → Posts → **Auto-download new posts** và **Auto-download stories**. Story biến mất sau 24 giờ, nên mọi story tìm thấy đều được lưu.

### Làm sao để lưu các bài đăng có từ trước khi tôi thêm tài khoản?
Settings → Posts → **Download existing posts at first check**, trước khi thêm tài khoản. Với tài khoản đã thêm, bấm chuột phải vào bất kỳ bài đăng nào và chọn **Download all not yet saved**.

### Làm sao để lưu hoặc mở một bài đăng?
Bấm chuột phải vào nó để có **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** và **Copy link**.

### Làm sao để xem một bài đăng trong ứng dụng?
Mở **Browse**, chọn tài khoản và bấm vào một video. Nó phát trong khung bên phải.

### Bài đăng đã lưu nằm ở đâu?
`Downloads\<username>` trong thư mục dữ liệu của bạn, hoặc tab **Posts & stories** của tài khoản.

### Một bài đăng hiệu quả ra sao so với mức thường của tôi?
Analytics → Posts → **Scoreboard** liệt kê mọi bài đăng với lượt xem, lượt thích và tỷ lệ thích, cùng lượt xem sau 1 giờ, 24 giờ và 7 ngày, mỗi cái được đánh dấu trên, dưới hoặc bình thường. Mức thường của bạn là giá trị ở giữa của 20 bài đăng khác gần nhất của tài khoản ở cùng độ tuổi. Xem [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Vì sao một bài đăng hiện – thay vì lượt xem sau 1 giờ hoặc 24 giờ?
Ứng dụng ghi lại lượt xem của mỗi bài đăng gần đây khoảng mỗi giờ và tính con số giữa hai lần đọc quanh thời điểm đó. Nếu lúc đó nó không chạy, hoặc bài đăng đã cũ khi bạn thêm tài khoản, không có số đọc nào đủ gần, nên nó hiện – và không đoán.

### Vì sao không có gì được đánh dấu trên hoặc dưới?
Một bài đăng được so với ít nhất 5 bài đăng khác có số đọc ở cùng độ tuổi. Cho đến khi tài khoản có đủ số đó, bảng điểm hiển thị các con số mà không có nhận xét. Đổi số 5 trong Settings → Goals & reports → Analytics.

### Một bài đăng còn đang tăng hay đã xong?
Analytics → Posts → **Growth**. Một bài đăng được coi là xong khi các số đọc của 24 giờ gần nhất chỉ làm lượt xem tăng dưới 2%. Màn hình cũng cho biết các bài đăng đã xong mất bao lâu để đạt 95% lượt xem, và một đường cong cho mỗi bài đăng mới nhất.

### Cảnh báo "post is taking off" là gì?
Một bài đăng từ 1 giờ đến 3 ngày tuổi có lượt xem ít nhất gấp 3 lần mức bài đăng của bạn thường có ở cùng độ tuổi. Bạn được báo một lần cho mỗi bài đăng, trên PC và trên điện thoại. Tắt nó, hoặc tắt cho một tài khoản, trong Settings → Notifications → **A post is taking off**. Đổi số 3 trong Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Khi nào là thời điểm tốt nhất để đăng?
Analytics → Posts → **Best time to post** so sánh ngày trong tuần và giờ đăng với lượt xem sau 24 giờ. Một ngày hay giờ tốt nhất chỉ được nêu khi có ít nhất hai cái mỗi cái có 3 bài đăng; trước đó nó ghi "not enough posts yet". Nó cho thấy điều gì đã tốt cho đến nay, không phải điều gì gây ra nó.

---

## 12. Clip, reel và xuất dữ liệu

### Làm sao để cắt một clip từ một live?
Analytics → Host → Broadcasts → chọn live → bấm **Clip** bên cạnh một đoạn nổi bật. Live phải đã được ghi. Đặt phần dẫn vào và dẫn ra trong Settings → Insights & clips.

### Clip có phụ đề có dùng những gì tôi đã nói không?
Không. Trong phần phát lại, **Clip with captions…** ghi cứng chat đã lưu của đoạn đó, tối đa mười phút. Ứng dụng không có chuyển giọng nói thành văn bản. Nó cần một bản ghi và ffmpeg.

### Làm sao để làm một reel đoạn nổi bật?
Analytics → Host → Broadcasts → chọn live → **Highlight reel**. Nó cắt những khoảnh khắc hay nhất thành một video dọc. Đặt độ dài và phụ đề trong Settings → Insights & clips.

### Tôi xuất được gì từ một live?
Analytics → Host → Broadcasts → **Export**: báo cáo phát sóng (HTML), danh sách chương, dấu đoạn nổi bật (CSV), dấu DaVinci Resolve (EDL), chat dạng phụ đề (SRT) và chat cùng quà (CSV).

### Làm sao để xuất một danh sách?
Bấm chuột phải vào bất kỳ danh sách hay bảng nào trong ứng dụng và chọn **Export this list (CSV)**. Toàn bộ danh sách được lưu, gồm cả các hàng sau "Show more". **Copy this list** đưa nó vào clipboard, sẵn sàng dán vào bảng tính. Các bảng Top gifters, Ranking, People và Whole live cũng có nút **Export**.

### Làm sao để xuất chat và quà của một phần phát lại?
Trong Replay, bấm chuột phải vào danh sách Chat hoặc danh sách Gifts → **Export this list (CSV)**. Mỗi hàng có thời gian trong live, ngày và giờ, ai, cái gì và kim cương. Danh sách Chat xuất những gì bộ lọc và tìm kiếm của nó đang hiển thị.

### Các bản xuất nằm ở đâu?
Thư mục `Exports` trong thư mục dữ liệu của bạn. Ứng dụng mở thư mục khi một lần xuất kết thúc.

---

## 13. Di chuyển trong ứng dụng

### Bấm chuột phải làm gì?
| Bấm chuột phải vào | Bạn có |
|---|---|
| Một tài khoản | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Một người | View profile, open in web browser, copy username, Gifter profile, supporter history, their comments and gifts, start watching |
| Một live đã qua | Replay, numbers, gifts, people, own window, exports, show the recording |
| Một bản ghi | Play with chat and gifts, your video player, show in folder, send to phone, keep for ever, delete |
| Một mục hoạt động | Replay that moment, the live's gifts and people, open the post or file, plus the person and the account |
| Một bài đăng hoặc bản ghi | Open, save, download, show in folder |

### Mũi tên và ba dấu chấm ở cuối một hàng là gì?
Mũi tên mở hàng đó: nó phát bản ghi, mở live, hoặc nhảy tới khoảnh khắc đó. Bấm đúp và Enter cũng làm vậy. Ba dấu chấm mở menu của hàng, cũng là menu mà bấm chuột phải mở ra. Một lần bấm chỉ chọn hàng. Trong danh sách chat và quà của Replay, một lần bấm nhảy tới khoảnh khắc đó.

### Các phím tắt là gì?
| Phím | Làm gì |
|---|---|
| Ctrl+K | Nhảy tới bất cứ thứ gì |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (menu từ trên xuống) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (cũng là một nút trên trang About) |
| F5 | Kiểm tra mọi tài khoản ngay |
| Ctrl+M | Đánh dấu khoảnh khắc này trong một live |
| Space, Left, Right | Trong Replay: phát hoặc tạm dừng, lùi hoặc tiến 10 giây |
| Ctrl+W | Ẩn cửa sổ |
| Esc | Đóng cửa sổ Replay hoặc hồ sơ |

### Menu khay có gì?
Bấm chuột phải vào biểu tượng khay để có: mở ứng dụng, ai đang live, bài đăng gần đây, kiểm tra tất cả ngay, tạm dừng theo dõi, không làm phiền, mở thư mục tải xuống, cài đặt, ngôn ngữ và thoát.

### Một danh sách dừng ở 100 người. Làm sao để xem phần còn lại?
Bấm **Show more** dưới danh sách để xem 100 người tiếp theo.

### Làm sao để sắp xếp một danh sách?
Bấm vào tiêu đề cột. Bấm lần nữa để đảo ngược, và lần thứ ba để về thứ tự ban đầu. Toàn bộ danh sách được sắp xếp, gồm cả các hàng sau "Show more".

### Làm sao để làm một cột hoặc một khung rộng hơn?
Kéo mép tiêu đề cột; bấm đúp để vừa khít. Kéo khoảng giữa hai khung (danh sách và thứ nó mở ra) để đổi kích thước; ứng dụng nhớ chỗ bạn để lại.

### Làm sao để xem điều gì đứng sau một con số?
Bấm chuột phải vào hàng → **Details**. Với một người: mọi quà, bình luận và lượt theo dõi của họ trong live hoặc các live đang hiển thị. Với một loại quà: ai đã gửi. Với một nhóm cỡ quà, một đoạn nổi bật hoặc một battle: mọi thứ bên trong nó. Bấm đúp vào một hàng trong Details để phát khoảnh khắc đó.

---

## 14. Lưu trữ, dọn dẹp và quyền riêng tư

### Tệp của tôi nằm ở đâu?
About → Locations liệt kê mọi thư mục. Thư mục dữ liệu mặc định là `%LOCALAPPDATA%\TTHostKit\Data`; đổi nó trong Settings → Storage. Cài đặt nằm trong `%APPDATA%\TTHostKit\settings.json`.

### Làm sao để giải phóng dung lượng?
1. Mở About → **Manage data** (hoặc Ctrl+K và gõ "manage").
2. Đánh dấu một loại dữ liệu và cho biết nó được cũ tối đa bao lâu. Bạn cũng có thể giới hạn dung lượng bản ghi chiếm.
3. Đọc **Would be removed**, rồi bấm **Clean up now**.

Tệp vào Thùng rác. Tệp tạm, nhật ký và mục cơ sở dữ liệu bị xóa vĩnh viễn. Tệp đang được ghi không bao giờ bị đụng tới.

### Làm sao để dọn dẹp tự động?
Trong **Manage data**, đặt các quy tắc, bấm **Save these rules** và bật **Automatic clean-up**. Nó tắt cho đến khi bạn bật, và chỉ xóa những gì các quy tắc đã lưu của bạn nói.

### Làm sao để chỉ dọn dẹp một tài khoản?
Trong Manage data, chọn tài khoản dưới **Apply to**.

### Làm sao để xóa chat đã lưu?
Mở tài khoản → **Chat logs**, chọn một hoặc nhiều và bấm Delete, hoặc dùng menu để xóa các chat cũ hoặc tất cả. Chúng vào Thùng rác. Xóa chat của một live sẽ xóa nó khỏi Replay, Search và Analytics.

### Một người xem yêu cầu tôi xóa dữ liệu của họ. Làm thế nào?
1. Bấm chuột phải vào họ trong bất kỳ danh sách nào (chat, người tặng quà, người ủng hộ, người theo dõi, khách mời, kết quả tìm kiếm), hoặc bấm ba chấm trên hàng của họ, và chọn **Erase this person's data…**.
2. Đọc những gì ứng dụng lưu về họ: các dòng chat và quà của họ, vị trí của họ trong danh sách khách mời và bảng xếp hạng, mục của họ trong danh sách người theo dõi, ghi chú của bạn về họ cùng các phiên bản trước, ảnh đã lưu của họ.
3. Bấm **Erase**.

Nó bị xóa vĩnh viễn, không chuyển vào Thùng rác. Các dòng của mọi người khác giữ nguyên như cũ. Nếu hộp thoại nói một live vẫn đang diễn ra, hãy xóa lại sau khi live đó kết thúc: chat của một live đang chạy không bị đụng tới.

**Do not store this person again** được đánh dấu sẵn cho bạn. Với nó, ứng dụng bỏ họ ra khỏi mọi live, danh sách và cảnh báo sau này. Để nhận ra họ, nó giữ một dấu đã được xáo trộn của ID TikTok của họ, không phải tên. Họ vẫn hiện trong trình xem live khi live đang chạy; không có gì của nó được lưu.

### Điều gì còn lại khi tôi xóa một người?
1. Bản ghi, clip, ảnh chụp màn hình và thẻ. Một video hay một bức ảnh không thể bỏ riêng một người ra khỏi nó; hãy xóa tệp nếu nó có họ.
2. Các tệp bạn đã xuất. Hộp thoại cho biết có bao nhiêu tệp trong `Exports` nêu tên họ.
3. Những gì người khác gõ về họ trong chat.
4. Tổng của một live, như kim cương và bình luận. Chúng chỉ là các con số.
5. Mọi thứ đã được gửi đi: một báo cáo, một cảnh báo Discord hoặc Telegram, một tệp làm cho PC khác.

Các bản sao cơ sở dữ liệu trong `Backups` cũng được dọn: các bản hằng ngày, và các bản được giữ khi bạn nhập một tệp từ PC khác (có "before-import" hoặc "replaced" trong tên).

Một người được tìm bằng ID TikTok của họ, nên người khác trùng tên hiển thị không bao giờ bị đụng tới. Một tài khoản bạn theo dõi không bị xóa theo cách này: hãy [xóa tài khoản](#how-do-i-stop-watching-an-account).

### Làm sao để lưu lại một người đã bị xóa?
Bấm chuột phải vào họ (trong trình xem của một live mà họ có mặt) và chọn **Store this person's data again…**. Những gì đã bị xóa không quay lại.

### Mỗi live lưu những gì?
Mọi bình luận, quà, lượt theo dõi và lượt chia sẻ; lượt thích theo từng người; thay đổi khách mời; điểm battle và trò chơi; bảng xếp hạng của TikTok; số người xem theo thời gian; và mọi người đã thấy trong phòng. Những người vào từng người một không được lưu trừ khi bạn bật Settings → Live → **Log viewer joins**.

### Có gì rời khỏi PC của tôi không?
Chỉ những thứ này:

1. các yêu cầu tới TikTok;
2. tên người dùng của một live đang được tham gia, gửi tới dịch vụ ký (Euler Stream) mà thư viện chat live dùng để mở chat;
3. các yêu cầu tới GitHub để kiểm tra cập nhật, và tới chỉ mục gói Python khi ứng dụng hoặc các công cụ tải xuống cập nhật;
4. các cảnh báo bạn chọn gửi tới ntfy;
5. các cảnh báo bạn chọn gửi tới kênh Discord hoặc cuộc trò chuyện Telegram của riêng bạn. Cả hai đều tắt cho đến khi bạn thiết lập.

Không có đo từ xa. Ứng dụng điện thoại do chính PC của bạn phục vụ cho mạng của bạn và không gửi gì lên internet. Một báo cáo, một danh sách cảm ơn hoặc một tệp cho PC khác chỉ rời đi khi bạn tự gửi. [Trang quyền riêng tư](https://tthostkit.github.io/privacy.html) có tuyên bố đầy đủ.

### Làm sao để chuyển mọi thứ sang một PC mới?
Settings → Storage → Move to another PC. Tạo một tệp trên PC cũ, sao chép sang, nhập nó trên PC mới và khởi động lại. Nó sao chép một lần; không phải đồng bộ.

### Nhập có gộp với những gì đang có trên PC không?
Không. Nó thay thế tài khoản, live, bài đăng, hoạt động và người ở đó, sau khi giữ một bản sao của cơ sở dữ liệu cũ trong Backups. Bản ghi, tệp chat và bài đăng đã có ở đó không bao giờ bị xóa hay ghi đè.

### Tệp tôi chuyển chứa gì, và nó có riêng tư không?
Cơ sở dữ liệu, cài đặt của bạn, ảnh của các tài khoản đang theo dõi và những gì bạn đánh dấu: chat, bài đăng, bản ghi. Đó là một tệp zip thông thường không có mật khẩu, và nó chứa tên, bình luận và quà của người khác cùng ghi chú của bạn về người xem. Hãy giữ nó riêng tư và xóa sau khi chuyển. Khóa ghép nối điện thoại, cài đặt của ứng dụng điện thoại và danh sách những người có thể kết nối không bao giờ nằm trong đó; khóa cảnh báo chỉ có khi bạn đánh dấu. Nhập một tệp để nguyên các ghép nối điện thoại của PC đó như cũ.

---

## 15. Cập nhật

### Làm sao để cập nhật ứng dụng?
About → **Check for updates**, rồi **Install update**. Dữ liệu và cài đặt của bạn được giữ lại. Ứng dụng cũng có thể tự kiểm tra: Settings → Updates.

### Làm sao để biết một bản cập nhật là thật?
Ứng dụng kiểm tra giúp bạn. Danh sách checksum của mỗi bản phát hành được ký bằng khóa của dự án; ứng dụng từ chối bản cập nhật có danh sách không được ký bằng khóa đó, rồi kiểm tra bản tải xuống với danh sách. Nếu một trong hai kiểm tra thất bại, không có gì được cài. Việc này bắt đầu từ phiên bản 2.2.0: các phiên bản cũ hơn chỉ kiểm tra checksum. Tệp cài đặt bạn tự tải về không được kiểm tra bởi gì cả; bạn có thể so nó với `SHA256SUMS.txt` bằng tay. Xem [Updating](updating.md).

### Làm sao để cập nhật các công cụ tải xuống?
About → **Update download tools**. Việc này sửa hầu hết các vấn đề xuất hiện sau khi TikTok đổi trang của nó.

### Tôi cài từ Microsoft Store. Nó được cập nhật thế nào?
Bởi Store, như mọi ứng dụng Store. Trong bản Store, việc tự kiểm tra cập nhật của ứng dụng và việc cập nhật các công cụ tải xuống (yt-dlp, gallery-dl) bị tắt, và About ghi **Updates come from the Microsoft Store**: quy tắc của Store không cho một ứng dụng tải mã mới, và không thể thay đổi tệp của một ứng dụng Store. Công cụ tải xuống mới đến cùng mỗi bản cập nhật Store.

### Tôi có chuyển qua lại giữa bản Store và bản từ trang web này được không?
Được. Cả hai giữ cài đặt, bản ghi và thống kê trong cùng các thư mục, nên bản nào cũng tìm thấy những gì bản kia đã lưu. Gỡ bản Store không xóa chúng. Bản Store được Microsoft ký, nên Windows không hiện cảnh báo màu xanh khi bạn cài.

### Làm sao để xem điều gì đã thay đổi?
Đọc [changelog](../CHANGELOG.md) hoặc [trang releases](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Khi có sự cố

### Làm sao để kiểm tra mọi thứ có hoạt động không?
About → **Test with TikTok**. Nó kiểm tra mọi tài khoản, kết nối vào một live nếu có, và ghi hình một lúc ngắn. Nó cần TikTok truy cập được.

### Thanh bên ghi Offline. Tôi làm gì?
Không truy cập được TikTok. Hãy kết nối VPN hoặc kiểm tra proxy. Ứng dụng tự thử lại và tiếp tục khi TikTok trả lời.

### Nó nói TikTok đang giới hạn việc kiểm tra. Nghĩa là gì?
TikTok hiện đang trả lời không có dữ liệu, thường vì quá nhiều yêu cầu đến từ kết nối của bạn. Ứng dụng cho các lần kiểm tra đó nghỉ, mỗi lần lâu hơn, và tự thử lại. Live, chat và ghi hình thường vẫn hoạt động. Tăng thời gian kiểm tra trong Settings → Monitoring sẽ giúp.

### Một khách mời hiện là một con số. Vì sao?
TikTok gửi khách mời dưới dạng id người dùng. Tên được điền vào khi họ chat, thả tim hoặc có thứ hạng, và được nhớ cho các live sau.

### Tôi xem ứng dụng đang làm gì ở đâu?
About → **Open logs**, hoặc **Ctrl+Shift+G** từ bất kỳ đâu. Các tệp nằm trong `Logs` trong thư mục dữ liệu của bạn; **Open log folder** trên About mở nó.

### Làm sao để đặt lại cài đặt của tôi?
Đóng ứng dụng, đổi tên `%APPDATA%\TTHostKit\settings.json` và khởi động lại ứng dụng. Dữ liệu của bạn không bị đụng tới.

### Tôi báo cáo sự cố ở đâu?
[Mở một issue](https://github.com/tthostkit/tthostkit/issues/new/choose) kèm phiên bản từ About, bạn đã làm gì, điều gì đã xảy ra và những dòng cuối của nhật ký. Xóa mọi tên người dùng bạn không muốn công khai. Có thêm cách khắc phục trong [Troubleshooting](troubleshooting.md).

---

## 17. Về ứng dụng

### Nó có theo dõi được tài khoản riêng tư không?
Không. Một tài khoản riêng tư được báo là riêng tư, và không đọc được gì về nó.

### Con số tiền có chính xác không?
Không. Nó nhân kim cương với giá trị bạn đặt, như một ước tính. Khoản thanh toán của TikTok cho người sáng tạo khác.

### Các con số có bao phủ cả một live không?
Chúng bao phủ những gì ứng dụng thấy khi nó đang kết nối. Mọi thứ trước khi nó tham gia, hoặc khi nó bị ngắt kết nối, đều thiếu.

### Cái này có liên kết với TikTok không?
Không. Nó là một công cụ độc lập. Hãy dùng có trách nhiệm, và tôn trọng quyền và quyền riêng tư của người sáng tạo.

---

## 18. Chụp và chia sẻ

### Làm sao để chụp ảnh màn hình ứng dụng?
Nhấn **Ctrl+Shift+S** trong bất kỳ cửa sổ nào của ứng dụng, hoặc bấm **Capture** ở cuối thanh bên → **Screenshot**. Cửa sổ ở phía trước được lưu dạng PNG vào `Screenshots/<account>` và sao chép vào clipboard.

### Làm sao để ghi ứng dụng kèm âm thanh?
Nhấn **Ctrl+Shift+R**, hoặc Capture → **Record**. Một huy hiệu đỏ nhỏ có đồng hồ và nút dừng xuất hiện trên thanh tiêu đề; nó không nằm trong bản ghi. Nhấn lại phím tắt hoặc nút dừng để kết thúc. Tệp MP4 được lưu cạnh các ảnh chụp màn hình. Âm thanh là bất cứ thứ gì PC đang phát; tắt bằng Capture → **Record sound**.

### Làm sao để ghi theo khuôn của TikTok?
Capture → **Recording shape** → 9:16. Để hình tràn khung, hãy bật **Presentation mode** trước.

### Chế độ trình bày là gì?
Capture → **Presentation mode**, hoặc **Ctrl+Shift+P**. Thanh bên biến mất, chữ lớn hơn và cửa sổ thành 9:16, nên bản ghi đã đúng khuôn TikTok và đọc được trên điện thoại. **Esc** thoát khỏi nó.

### Làm sao để chỉ chụp một khung?
Bấm chuột phải vào bất kỳ bảng nào (Top gifters, một biểu đồ, bảng điểm) → **Save as image** hoặc **Record this**. Không có gì khác trên màn hình nằm trong kết quả.

### Làm sao để làm thẻ cảm ơn cho những người tặng quà hàng đầu của tôi?
Analytics → Host → Broadcasts → chọn live → **Export** → **Share card** → **Top gifters card**. Hình được lưu, hiển thị trong bản xem trước, và sao chép vào clipboard cùng một chú thích soạn sẵn. Người tặng quà xuất hiện cùng ảnh đại diện của họ.

### Còn những thẻ nào khác?
**Battle result**, **Live recap** và **Milestone** (một cột mốc người theo dõi, hoặc một kỷ lục đỉnh người xem mới). **Animated card** làm các video ngắn: cuộc đua bảng xếp hạng, đếm kim cương tăng dần và phát lại điểm battle.

### Làm sao để có mọi thứ cho một bài đăng trong một lần?
Export → **End-of-live pack**. Một thư mục có thẻ tóm tắt, thẻ người tặng quà hàng đầu, các chú thích và, khi live đã được ghi, reel đoạn nổi bật.

### Làm sao để đổi kích cỡ thẻ?
Settings → Capture → **Card size**: 9:16 cho TikTok, Reels và Shorts, 1:1 cho bài đăng trên feed, 16:9 cho YouTube.

### Làm sao để đặt màu và tên của tôi lên mọi thứ?
Settings → Capture → **Brand kit**: hai màu, ghi công người biên tập của bạn và các hashtag cho chú thích. Mỗi tài khoản có thể có bộ riêng (Accounts → tài khoản → cài đặt riêng của nó). Ảnh chụp màn hình, ảnh khung và bản ghi của host đó có một dải mỏng với ảnh host, tên và ghi công của bạn.

### Hướng dẫn vùng an toàn của TikTok là gì?
Nó đánh dấu nơi các nút và chú thích của chính TikTok nằm trên một video dọc. Bật nó từ menu Capture hoặc trên bản xem trước thẻ. Nó chỉ là hướng dẫn và không bao giờ nằm trong tệp đã lưu. Các vùng chỉ gần đúng: TikTok không công bố con số chính xác.

### Làm sao để lưu khoảnh khắc vừa xảy ra trong một live?
Nhấn **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Nó cắt 30 giây cuối ra khỏi bản ghi đang chạy vào `Clips/<account>`. Live phải đang được ghi; ứng dụng báo khi không phải vậy. Độ dài nằm trong Settings → Capture.

### Ảnh của người tặng quà lấy từ đâu?
Ứng dụng lưu ảnh của mỗi người tặng quà khi quà của họ đến. Với các live lưu trước phiên bản 1.9.0, nó thử liên kết của TikTok từ thời điểm đó; các liên kết đó hết hạn sau vài ngày, nên những người tặng quà cũ hơn có thể hiện chữ cái đầu thay vì ảnh.

---

## 19. Phân tích và báo cáo

### Trang Analytics được bố trí thế nào?
Sáu góc nhìn dọc phía trên: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** và **Reports**, mỗi góc nhìn có các màn hình riêng bên dưới. Mọi màn hình có cùng một dạng: câu hỏi, câu trả lời trong một hai câu, các con số chính, một biểu đồ, rồi các bảng.

### Tôi bắt đầu ở đâu trong Analytics?
Chọn một góc nhìn. Nó mở ra ở một **Summary**: các câu trả lời chính của góc nhìn đó, một biểu đồ, và mọi màn hình được liệt kê kèm điều nó nói. Bấm **See more** hoặc **Open** để đọc đầy đủ một màn hình.

### Một số nút Analytics biến mất trong cửa sổ nhỏ. Chúng đi đâu?
Vào **More** ở cuối thanh (so sánh, giá trị của một kim cương, Goal), các tab vào **More views** ở cuối hàng tab, và các góc nhìn vào **More lenses**. Không có gì bị xóa: mở rộng cửa sổ và chúng quay lại hàng.

### Làm sao để xem một khoảng thời gian, hoặc so sánh hai khoảng?
Chọn khoảng thời gian bên cạnh các góc nhìn (all time, 7, 30 hoặc 90 ngày gần nhất, this month, last month, this year, hoặc **Custom dates…** cho hai ngày bất kỳ). **Compared with the period before** thêm thay đổi của mỗi con số so với khoảng ngay trước đó. Mọi màn hình trên trang đều theo cả hai.

### Làm sao để xem việc tặng quà trong một khoảng thời gian, cho một tài khoản hay tất cả?
Analytics → Gifters → **Over time**. Chọn khoảng thời gian trên thanh. Bạn nhận kim cương, giá trị, quà và người tặng quà theo ngày, tuần hoặc tháng (**Steps** đổi cách cắt), người tặng quà hàng đầu của mỗi bước, và ai đã tặng trong khoảng đó. **All accounts together** cộng mọi tài khoản lại, và hai bảng ở cuối đặt mọi tài khoản bạn đã thêm cạnh nhau. Nó đếm những món quà ứng dụng thấy khi kết nối với mỗi live.

### Làm sao để đặt giá trị của một kim cương?
Bấm nút giá trị kim cương trên thanh Analytics (trong cửa sổ hẹp nó nằm dưới **More**). Đặt giá trị và ký hiệu tiền tệ, cho mọi tài khoản hoặc chỉ tài khoản đang hiển thị. Hai mục tương tự có trong Settings → Insights & clips. Mọi con số tiền trong ứng dụng dùng chúng. Đó là ước tính: khoản thanh toán thật của TikTok thay đổi.

### Làm sao để đặt mục tiêu hằng tháng?
Analytics → **Goal**. Đặt kim cương và người theo dõi mới cho tháng. Overview → **Goals** khi đó hiển thị bạn đang ở đâu, tháng sẽ kết thúc ở đâu với tốc độ này, và cần thêm bao nhiêu live.

### Tôi nên cố kéo ai quay lại?
Analytics → Gifters → **Win back**: những người tặng quà thường xuyên đã vắng ba live gần nhất trở lên, xếp theo mức họ từng tặng. **Lifecycle** hiển thị người tặng quà ở lại bao lâu và khi nào họ thường dừng.

### Khi nào quà đến, và battle đáng giá bao nhiêu?
Gifters → **Gift timing** hiển thị phần tốt nhất của một live và bao nhiêu đến trong battle hoặc khi có khách mời trên màn hình. Host → **Battles** so sánh kim cương mỗi phút trong và ngoài battle, theo đối thủ, và liệt kê những người tặng quà chỉ tặng trong battle.

### Khán giả của tôi đang tăng hay đang rời đi?
Audience → **Loyalty**: trong số những người lần đầu thấy trong một tuần, bao nhiêu người quay lại các tuần sau. **Funnel** hiển thị bao nhiêu người xem chat, theo dõi và tặng quà. **New followers** hiển thị bao nhiêu người đã theo dõi quay lại.

### Tôi nên lặp lại điều gì, và nên live bao lâu?
Host → **What to repeat** xếp các live của bạn theo ngày, giờ trong ngày, độ dài, và có battle hay khách mời không. **Length** hiển thị kim cương mỗi phút giảm ở đâu.

### Mọi người nói gì trong chat?
Host → **Chat topics**: những từ dùng nhiều nhất (bởi ít nhất hai người) và các câu hỏi được đặt ra, kèm những gì đang tăng so với khoảng trước.

### Làm sao để so sánh nhiều host?
Reports → **Hosts side by side**: một hàng cho mỗi host đang theo dõi trên cùng các thước đo, mỗi host có giá trị kim cương riêng.

### Làm sao để có một báo cáo để gửi?
Cho một khoảng thời gian: Reports → **Make the report** mở báo cáo một trang cho tài khoản và khoảng thời gian trên thanh; **Save as PDF** lưu nó thành PDF. Báo cáo hằng tháng cũng tự được tạo vào đầu mỗi tháng (Settings → Goals & reports). Cho một live, xem [How do I send the host a report of one live?](#how-do-i-send-the-host-a-report-of-one-live)

### Các cảnh báo về live bất thường là gì?
Sau một live ứng dụng cho bạn biết nếu nó là kỷ lục, thấp hơn nhiều so với mức thường của bạn, hoặc kéo một người tặng quà hàng đầu quay lại sau một khoảng nghỉ. Chọn loại bạn nhận trong Settings → Notifications.

### Những phần này tính ngược về bao lâu, và chúng bỏ sót gì?
Chúng bao phủ mọi live đã lưu trong khoảng thời gian. Các con số chỉ bao phủ những gì ứng dụng thấy khi kết nối. Loyalty và New followers cần các live trong ít nhất hai tuần khác nhau thì mới nói gì.

### Làm sao để cảm ơn những người đã tặng quà trong live gần nhất của tôi?
Analytics → Gifters → **Thank-you list**. Nó liệt kê những người tặng nhiều nhất, người tặng lần đầu, người quay lại và người theo dõi mới của live mới nhất, với ba nút **Copy**: một đoạn ngắn cho chú thích, một đoạn dài hơn cho bình luận được ghim, và chỉ các @handle. **Supporters to thank** của Dashboard cũng có nút sao chép nhanh. Ứng dụng không đăng gì; bạn tự dán.

### Mỗi tháng tôi kiếm được bao nhiêu?
Analytics → Reports → **Income by month**: số live, giờ, kim cương và giá trị ước tính của chúng cho mỗi tháng, kèm phần của nền tảng và phí của agency nếu take-home được bật. Lưu nó thành bảng tính hoặc một trang để in. Đó là ước tính từ những món quà ứng dụng thấy, không phải khoản thanh toán của TikTok; cột cuối đếm các live ứng dụng chỉ thấy một phần.

### Tôi có đưa số liệu từ TikTok Studio vào được không?
Được, từ một tệp. Tải một CSV hoặc XLSX từ các trang phân tích của TikTok Studio, rồi Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Kiểm tra bản xem trước: ứng dụng được viết mà không có mẫu tệp của TikTok, nên nó hiển thị mọi cột và hỏi mỗi cột là gì trước khi lưu bất cứ thứ gì. Số liệu nhập vào được đánh dấu là đã nhập, và **Remove imported numbers…** gỡ chúng ra lại. Xem [hướng dẫn](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Công cụ hỗ trợ live và công cụ cho host

### Vì sao người theo dõi của một tài khoản không đồng bộ, và làm sao để xem nó đang làm gì?
Mở tài khoản → Followers. Dòng bên dưới con số cho biết điều đang xảy ra: đang đọc (kèm vòng quay, số đếm đang chạy và thanh tiến độ), khi nào lần đọc tiếp theo, hoặc vì sao nó đang chờ (không truy cập được TikTok, TikTok đang giới hạn việc đọc danh sách, việc theo dõi bị tạm dừng, danh sách bị tắt hoặc riêng tư). Danh sách được đọc lại mỗi ngày một lần theo mặc định; **Sync** đọc ngay. Thanh bên và tiêu đề tài khoản hiển thị điều tương tự trong khi bất kỳ lượt kiểm tra nào đang chạy.

### Làm sao để được cảnh báo khi phòng đang vắng dần?
Bảng **Alerts** của co-pilot cảnh báo khi người xem hoặc tốc độ chat giảm một tỷ lệ nhất định trong một thời gian nhất định. Settings → Live helpers → Drop alerts đặt tỷ lệ, thời gian, khoảng yên lặng sau một cảnh báo, và việc theo dõi người xem, chat hay cả hai.

### Làm sao để biết khi một người ủng hộ hàng đầu đến?
Co-pilot nói một lần khi ai đó trong các nhóm bạn chọn vào hoặc lần đầu lên tiếng, kèm âm thanh tùy chọn. Settings → Live helpers → Supporter arrives. TikTok không gửi mọi lượt vào trong một phòng lớn, nên một lượt đến có thể hiện ở bình luận hoặc quà đầu tiên của họ.

### Dòng bên dưới thanh battle là gì?
Khoảng cách, mỗi bên đang ghi điểm nhanh thế nào, và bạn cần bao nhiêu mỗi phút để hòa. Những giây cuối được làm nổi bật. Settings → Live helpers → Battles đặt độ dài của khoảng đó.

### Tôi nhận được gì sau mỗi live?
Một bản tổng hợp: những khoảnh khắc hàng đầu, những lần giảm người xem lớn nhất, bất kỳ ai mới trong số người tặng quà hàng đầu của bạn và tối đa năm gợi ý. Nó được lưu trong Exports và xuất hiện trên Activity. Settings → Live helpers → After a live.

### Làm sao để đưa thanh mục tiêu, bảng xếp hạng hoặc quà gần đây vào OBS?
Settings → Live helpers → **Overlays for OBS**, rồi khởi động lại ứng dụng. Mở `http://127.0.0.1:8765/` để lấy các địa chỉ (thanh mục tiêu, bảng xếp hạng, quà gần đây, bình chọn và người thắng) và thêm một cái làm nguồn Browser. Chúng chỉ hoạt động trên PC này và dùng màu thương hiệu của bạn.

### Làm sao để xem tôi giữ lại bao nhiêu sau nền tảng và agency của tôi?
Settings → Goals & reports → Take-home: đặt phần của nền tảng và phí của agency. Analytics → Overview khi đó hiển thị take-home bên cạnh giá trị ước tính.

### Mục tiêu live có thể tự tăng không?
Có. Settings → Goals & reports → "Raise the live goal when it is reached", với bước tăng và một giới hạn tùy chọn.

### Làm sao để nhắn cho một người ủng hộ đã vắng bóng?
Bấm chuột phải vào họ → **Copy a message for them**. Mẫu của riêng bạn được điền vào và sao chép; dán nó vào nơi bạn muốn gửi. Ứng dụng không gửi gì.

### Bài đăng có kéo live tiếp theo lên không, và khoảng cách nào tốt nhất?
Analytics → Posts → **Posts and lives** so sánh live sau mỗi bài đăng với mức thường của bạn, và cho thấy khoảng cách nào giữa đăng bài và lên live đã tốt nhất, kèm số bài đăng mà nó dựa vào.

### Làm sao để so sánh bản thân với một host khác?
Analytics → Reports → **Rival**. Chọn đối thủ trong Settings → Goals & reports, hoặc để trống để dùng host đang theo dõi mà bạn có chung nhiều người xem nhất. Nó cũng liệt kê những người tặng quà của họ chưa từng được thấy trong các live của bạn.

### Dự báo là gì?
Analytics → Overview → **Forecast** ước tính kim cương cho những giờ bạn định lên live, từ các live gần đây của bạn, kèm một khoảng có khả năng. Đó là ước tính, không phải lời hứa.

### Làm sao để ẩn spam và đánh dấu từ khóa trong co-pilot?
Settings → Live helpers → Spam and warn words. Một tin nhắn lặp lại quá nhiều được giữ ra khỏi các danh sách. "My warn words" là danh sách của riêng bạn; nó không nói gì về quy tắc của TikTok.

### Chế độ người kiểm duyệt là gì?
Co-pilot không có số tiền, dành cho người giúp trong phòng. Bạn cũng có thể chọn nó hiển thị những khung nào.

### Ứng dụng có đọc quà thành tiếng khi tôi đang live không?
Có, khi co-pilot đang mở cho live đó. Bấm nút loa trong co-pilot. Chọn những gì được đọc và món quà nhỏ nhất đáng một dòng. Chỉ nghe được trên PC của bạn; không gửi gì tới live. Đóng co-pilot là nó dừng. Một PC không cài giọng đọc sẽ phát các âm ngắn thay thế.

### Làm sao để tổ chức một buổi tặng quà công bằng?
Co-pilot → Giveaway. Đặt quy tắc, đọc to nó lên và bấm Draw. Người thắng được chọn bằng nguồn ngẫu nhiên an toàn của máy tính. "Copy proof" cho thời gian, quy tắc, số người tham gia và người thắng. Một lần bốc lại được ghi là bốc lại.

### Ứng dụng có đăng được bình chọn hay người thắng vào chat không?
Không. Ứng dụng chỉ đọc một live. Tab Poll hiển thị một dòng để nói to, rồi đếm mỗi người một phiếu từ chat, miễn là co-pilot còn mở với bình chọn đang chạy.

### Làm sao để được nhắc trước một live tôi đã lên kế hoạch?
Menu co-pilot → **Before you go live…**, hoặc nút **Before you go live** trên trang Live của tài khoản → Weekly plan. Thêm các khung giờ của bạn. Cảnh báo đến 15 phút trước; đổi nó bên cạnh "Remind me". Nó chỉ đến khi ứng dụng đang chạy.

### Các công cụ khác có phản ứng với quà lớn được không?
Settings → Live helpers → Gift-tier triggers. Một dòng được ghi vào `Triggers/events.jsonl` trong thư mục dữ liệu khi một món quà đạt một bậc, và được gửi tới `/api/events` khi overlay được bật. Chỉ trên PC này.

---

## 21. Làm việc theo nhóm

### Làm sao để cho người hỗ trợ dùng ứng dụng điện thoại?
Settings → Phone app → **People who can connect**. Gõ tên họ, chọn **Full access** hoặc **View only**, và bấm **Add a person**. Một liên kết và một mã được hiển thị một lần: họ quét mã, hoặc bạn gửi họ liên kết. Họ phải ở cùng mạng với PC. Đừng đưa mã của chính bạn cho ai. Xem [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Người hỗ trợ chỉ xem thấy được gì?
Mọi thứ một người có toàn quyền thấy: live, chat, quà, người ủng hộ, bản ghi, phân tích và ghi chú bàn giao. View only giới hạn những gì một người có thể thay đổi, không phải những gì họ có thể thấy. Họ không thể tạm dừng, ghi hình, thêm tài khoản hay, trừ khi bạn cho phép, viết ghi chú.

### Ai đọc được ghi chú của tôi về người xem?
Chỉ bạn, trên PC, cho đến khi bạn bật Settings → Phone app → **Show notes about viewers in the phone app**. Nó tắt theo mặc định. Khi đã bật, mọi người đã ghép với ứng dụng điện thoại đều đọc được, và những người có toàn quyền có thể viết. Ghi chú bàn giao trên một tài khoản thì khác: mọi người đã ghép luôn đọc được chúng.

### Làm sao để ngăn một người hỗ trợ?
Settings → Phone app → People who can connect → thùng rác bên cạnh tên họ. Liên kết của họ ngừng hoạt động và điện thoại họ đang mở bị ngắt trong vài giây. Không ai khác bị ảnh hưởng. **New link** cho họ một liên kết mới và kết thúc liên kết cũ.

### Làm sao để gửi cho host báo cáo của một live?
Mở live đã qua và bấm **Report** (hoặc Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML cho một tệp mở được trong mọi trình duyệt và in ra PDF; Copy text cho cùng nội dung để dùng trong ứng dụng chat. Nó nêu tên người xem và quà của họ, nên chỉ gửi cho những người nên thấy điều đó.

### Cảnh báo có gửi được tới Discord hoặc Telegram của nhóm tôi không?
Có, với Discord webhook hoặc bot Telegram của riêng bạn: Settings → Notifications → Alerts for a team. Dán một liên kết Discord webhook, hoặc một token bot Telegram và chat ID, bật nó và gửi thử. Chọn cảnh báo nào đi tới đó trong bảng Events.

### Một cảnh báo Discord hoặc Telegram gửi gì, và ai thấy nó?
Chỉ nội dung văn bản của những cảnh báo bạn đã đánh dấu: tài khoản, điều đã xảy ra và đôi khi là tên hoặc lời của một người xem. Nó đi tới Discord hoặc Telegram, và mọi người trong kênh hoặc cuộc trò chuyện đó đều đọc được. Không có gì được gửi khi kênh đang tắt.

### Liên kết Discord webhook hoặc token bot Telegram của tôi có an toàn trong ứng dụng không?
Nó được giữ trong tệp cài đặt trên PC này, gõ ẩn và không bao giờ ghi vào nhật ký. Ứng dụng chỉ gửi nó tới các địa chỉ riêng của Discord và Telegram. Hãy coi nó như mật khẩu; nếu nó bị lộ, hãy xóa webhook hoặc thu hồi token.

### Một nhóm nên thống nhất điều gì?
Ai được thấy tên người xem và quà, báo cáo và cảnh báo được gửi tới đâu, và ai xóa tệp sau khi dùng. Một danh sách ngắn nằm trong [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
