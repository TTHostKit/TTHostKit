# TT HostKit trên điện thoại của bạn

Có hai thứ riêng biệt, và bạn có thể dùng một trong hai hoặc cả hai. [Phần 3](#part-3-privacy-when-a-team-uses-it) dành cho khi có người khác giúp bạn live: ai xem được gì, và cách làm tốt cho một nhóm.

| | Cảnh báo trên điện thoại | Ứng dụng điện thoại |
|---|---|---|
| Đó là gì | Một tin nhắn trên điện thoại của bạn ngay khi có chuyện xảy ra | Một ứng dụng đồng hành với ứng dụng trên máy tính của bạn: chính TT HostKit, cỡ điện thoại, trong bất kỳ trình duyệt nào |
| Dùng để | "Nova is LIVE", bài đăng mới, một bản ghi đã xong | Tra cứu, xem lại một live cùng chat, người tặng quà, phân tích, bắt đầu ghi |
| Hoạt động ở đâu | Bất cứ nơi nào điện thoại của bạn có internet | Ở nhà, trên cùng Wi-Fi với máy tính của bạn |
| Cần gì trên điện thoại | Ứng dụng **ntfy** miễn phí | Không cần cài gì: chỉ cần một trình duyệt. Máy tính bảng hay máy tính khác cũng được |
| Cần gì trên máy tính | TT HostKit đang chạy | TT HostKit đang chạy |
| Thiết lập tại | Settings → **Notifications** | Settings → **Phone app** |

Máy tính làm toàn bộ công việc trong cả hai trường hợp. Nếu máy tính tắt hoặc đang ngủ, hoặc TT HostKit đã đóng, thì không có gì được kiểm tra và cả hai đều không có gì để hiển thị.

---

## Phần 1. Cảnh báo trên điện thoại

Cảnh báo được gửi qua **ntfy**, một dịch vụ thông báo miễn phí. Máy tính của bạn đăng mỗi cảnh báo lên một kênh riêng, và ứng dụng ntfy trên điện thoại hiển thị nó.

### Thiết lập

1. Trên điện thoại, cài **ntfy** từ Play Store (Android) hoặc App Store (iPhone).
2. Trên máy tính, mở TT HostKit → **Settings** → **Notifications**. Một mã được hiện ở đầu trang.
3. Trong ứng dụng ntfy, bấm **+** và quét mã. Nếu camera điện thoại mở ra một trang web thay vì thế, hãy bấm **Subscribe** trên trang đó.
4. Quay lại máy tính, bật **ntfy push to phone**.
5. Bấm **Send test to phone**. Điện thoại của bạn sẽ rung trong vài giây.

### Xem mà không cần điện thoại

Settings → Notifications → **See it on a phone** hiện màn hình khóa của một chiếc điện thoại với các ví dụ về cảnh báo mà các công tắc của bạn sẽ gửi, bằng chính lời của ứng dụng. Không có gì được gửi đi. Giao diện chính xác phụ thuộc vào điện thoại; **Send test to phone** kiểm tra trên một chiếc thật.

### Chọn những gì đến điện thoại của bạn

- **Sự kiện nào.** Settings → Notifications có một hàng cho mỗi loại sự kiện, với một công tắc cho máy tính và một cho điện thoại.
- **Tài khoản nào.** Mở một tài khoản → cài đặt riêng của nó → **Alerts on**, để tắt tiếng một tài khoản mà không động đến các tài khoản còn lại.
- **Khi nào.** **Quiet hours** giữ cảnh báo lại qua đêm; **Do not disturb** giữ mọi thứ lại cho đến khi bạn tắt nó.
- **To đến đâu.** Mỗi sự kiện có mức ưu tiên từ 1 đến 5. Ứng dụng ntfy có thể xử lý các mức ưu tiên cao theo cách khác, ví dụ cho chúng vượt qua chế độ không làm phiền của chính điện thoại.

### Giữ riêng tư

Tên kênh dài và ngẫu nhiên, và nó hoạt động như một mật khẩu: **ai biết nó đều đọc được cảnh báo của bạn**. Đừng đăng ảnh chụp màn hình của mã. Nếu nó có thể đã bị lộ, bấm **New topic** trong Settings → Notifications và quét mã mới.

Cảnh báo đi qua dịch vụ ntfy.sh trên internet. Chúng chứa những gì bạn thấy trong cảnh báo: tên tài khoản và điều đã xảy ra. Nếu bạn không muốn dùng dịch vụ công cộng, ntfy có thể chạy trên máy chủ của riêng bạn; hãy điền địa chỉ của nó vào **ntfy server**.

### Cảnh báo trên điện thoại: khi có gì đó sai

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Tin nhắn thử không bao giờ đến | Điện thoại chưa đăng ký kênh này | Quét lại mã trong ứng dụng ntfy, và kiểm tra kênh trong danh sách của ứng dụng khớp với liên kết hiện trên máy tính. |
| Tin nhắn thử đến, cảnh báo thật thì không | Công tắc điện thoại của sự kiện đó đang tắt, hoặc cảnh báo của tài khoản đang tắt | Settings → Notifications: bật cột điện thoại cho các sự kiện bạn muốn. Kiểm tra **Alerts on** riêng của tài khoản. |
| Không có gì đến vào một số thời điểm | Quiet hours hoặc Do not disturb trong TT HostKit | Settings → Notifications → **Quiet**. **Quiet** ở cuối thanh bên cho biết Do not disturb có đang bật không. |
| Cảnh báo đến trễ trên Android | Điện thoại tiết kiệm pin bằng cách cho ntfy ngủ | Android Settings → Apps → ntfy → Battery → **Unrestricted**. Trong ntfy, cài đặt của kênh cũng có thể dùng "instant delivery". |
| Cảnh báo đến mà không có âm thanh | Cài đặt thông báo của điện thoại cho ntfy | Phone Settings → Notifications → ntfy: cho phép âm thanh. Trong ntfy, kiểm tra kênh không bị tắt tiếng. |
| Không có gì cả, và máy tính hiện "ntfy failed" trong Logs | Máy tính không kết nối được với máy chủ ntfy | Kiểm tra internet của máy tính. Nếu bạn dùng VPN hoặc proxy, kiểm tra nó cho phép ntfy.sh. |
| Cảnh báo dừng sau "New topic" | Điện thoại vẫn nghe kênh cũ | Quét mã mới. Xóa kênh cũ trong ứng dụng ntfy. |

---

## Phần 2. Ứng dụng điện thoại

Bật nó lên và điện thoại của bạn có thể mở TT HostKit trong trình duyệt: không cần cửa hàng ứng dụng, không cài gì, và không có gì được gửi lên internet. Điện thoại của bạn chỉ nói chuyện với máy tính của chính bạn.

Nó là một ứng dụng **đồng hành** với ứng dụng trên máy tính của bạn, không phải một ứng dụng riêng có dữ liệu riêng. Máy tính vẫn làm việc theo dõi, ghi và lưu; ứng dụng đồng hành là một ô cửa nhìn vào đó. Vì nó là một trang web do máy tính của bạn phục vụ, **mọi trình duyệt hiện đại trong mạng gia đình của bạn đều mở được**: điện thoại, máy tính bảng, laptop hay một máy tính khác.

### Bạn làm được gì trong đó

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | Có gì ở đó |
|---|---|
| **Home** | Ai đang live, với đồng hồ chạy. Các nút Check all, Pause và Quiet. Sau đó là các mục giống Dashboard trên máy tính, theo thứ tự bạn chọn ở đó bằng **Customise**: đã ghi và đã bỏ lỡ, live gần nhất so với mức thường, tuần này, người ủng hộ cần cảm ơn, dung lượng còn lại, xu hướng người theo dõi, hoạt động gần đây. |
| **Accounts** | Mọi tài khoản bạn theo dõi. Mở một tài khoản để xem xu hướng người theo dõi, các live, bài đăng mới nhất và ba công tắc của nó: theo dõi, cảnh báo, ghi mọi live. Thêm tài khoản bằng **+**. |
| **Replays** | Mọi live đã lưu. Mở một live để **phát bản ghi cùng chat, quà và battle cuộn khớp với video**. Bấm vào bất kỳ dòng chat, đoạn nổi bật hay khách mời nào để nhảy video tới đó. |
| **Insights** | Phân tích từ máy tính: tổng quan, mục tiêu, tặng quà, người ủng hộ, ai cần kéo lại, thời điểm tặng quà, battle, điều gì hiệu quả, độ dài tốt nhất, từng bài đăng hiệu quả ra sao, tăng trưởng bài đăng, thời điểm đăng tốt nhất, danh sách cảm ơn, thu nhập theo tháng, số liệu nhập từ TikTok Studio và nhiều hơn nữa, cho bất kỳ giai đoạn nào. |
| **More** | Toàn bộ hoạt động có tìm kiếm, tìm trong các tài khoản và người dùng, dung lượng đã dùng, tối hoặc sáng, ngôn ngữ, và "Forget this phone". |

**Ngôn ngữ.** Ứng dụng điện thoại dùng ngôn ngữ của ứng dụng trên máy tính, và đổi theo nó: chọn ở máy tính tại Settings → General → **Language**. Để một điện thoại dùng ngôn ngữ khác, mở **More → Language** trên điện thoại đó và chọn một ngôn ngữ; **Same as the PC** đưa về lại. Chỉ điện thoại đó thay đổi, và lựa chọn được giữ trên đó. Các con số và báo cáo được tính trên máy tính vẫn ở ngôn ngữ của máy tính. English đứng đầu danh sách và luôn được viết là "English". Tiếng Ả Rập và tiếng Urdu được bố trí từ phải sang trái. Các bản dịch do máy thực hiện và chưa được người bản ngữ đọc lại; chat, tên và tên quà được hiển thị đúng như TikTok gửi.

Khi một tài khoản đang live, bấm vào nó trên Home sẽ mở **live room** của nó: người xem, kim cương, lượt thích và quà khi chúng thay đổi, những người tặng quà hàng đầu cho đến lúc đó, chat khi nó đến, và các nút **Record** và **Mark moment**.

### Bạn cần gì

- TT HostKit 2.1 trở lên, đang mở trên máy tính. Liên kết riêng cho từng người hỗ trợ, quyền chỉ xem và ghi chú chung cần bản 2.2.
- Điện thoại và máy tính trên **cùng một Wi-Fi hoặc mạng gia đình**.
- Bất kỳ trình duyệt hiện đại nào: Chrome trên Android, Safari trên iPhone hoặc iPad, hoặc Edge, Chrome hay Safari trên máy tính khác.

### Ghép nối điện thoại của bạn

1. Trên máy tính: **Settings** → **Phone app** → bật **Phone app**.
2. Nếu Windows hiện một hộp **Windows Defender Firewall** màu xanh, đánh dấu **Private networks** và bấm **Allow access**. Đây là điều cho phép điện thoại của bạn kết nối với máy tính; để trống "Public networks".
3. Một mã xuất hiện ở đầu trang đó. Hướng **camera** của điện thoại vào mã và bấm vào liên kết hiện ra.
4. TT HostKit mở trong trình duyệt của điện thoại. Điện thoại đó giờ đã được ghép nối và giữ nguyên như vậy.

Mỗi điện thoại chỉ ghép nối một lần. Để ghép nối một điện thoại khác hoặc một máy tính bảng, quét cùng mã đó trên thiết bị ấy.

### Mở trên máy tính bảng hoặc máy tính khác

Máy tính bảng ghép nối như điện thoại: quét mã bằng camera của nó. Máy tính không có camera để hướng vào, nên hãy dùng liên kết.

1. Trên máy tính chạy TT HostKit: Settings → Phone app → **Copy link**.
2. Gửi liên kết cho chính bạn, ví dụ trong một email hoặc một ghi chú mà chỉ bạn đọc được.
3. Trên máy tính kia, mở liên kết trong trình duyệt của nó. Giờ nó đã được ghép nối, giống như một điện thoại.

Máy tính kia phải ở cùng mạng. Liên kết chứa khóa ghép nối, nên chỉ gửi nó đến các thiết bị của chính bạn. Trên màn hình rộng, ứng dụng đồng hành vẫn là một cột gọn ở giữa cửa sổ.

### Thử trên máy tính trước

Settings → Phone app → **Try it on this PC** mở ứng dụng điện thoại trong một cửa sổ cỡ điện thoại trên máy tính, với dữ liệu của chính bạn. Không cần điện thoại, nên đây là cách nhanh để xem nó làm gì, và để phân biệt lỗi của ứng dụng với lỗi của mạng: nếu nó chạy ở đây mà không chạy trên điện thoại, nguyên nhân là Wi-Fi, tường lửa hoặc VPN (xem bảng bên dưới).

Cửa sổ dùng Edge hoặc Chrome nếu đã cài một trong hai, nếu không thì dùng trình duyệt thường dùng của bạn.

### Đặt nó lên màn hình chính

Sau đó nó mở toàn màn hình từ một biểu tượng, như mọi ứng dụng khác.

- **Android (Chrome):** bấm **⋮** ở góc trên bên phải → **Add to Home screen**.
- **iPhone (Safari):** bấm nút **Share** → **Add to Home Screen**.

### Chỉ xem, hoặc xem và điều khiển

Settings → Phone app → **Let the phone make changes** (nằm dưới **Advanced** trên trang đó).

- **On:** điện thoại có thể tạm dừng và tiếp tục kiểm tra, kiểm tra ngay, tắt tiếng cảnh báo, bắt đầu và dừng ghi, đánh dấu một khoảnh khắc, thêm tài khoản, và bật tắt ba công tắc của một tài khoản.
- **Off:** điện thoại chỉ có thể xem.

Dù thế nào, điện thoại **không thể xóa bất cứ thứ gì**, không thể thay đổi các cài đặt khác của ứng dụng, và không thể thấy các tệp của bạn: nó chỉ được cấp ảnh và video do chính TT HostKit lưu.

### Gửi một bản ghi đến điện thoại

Trên trang **Recordings** của máy tính, bấm ba chấm trên một bản ghi → **Send to phone…** và quét mã bằng một điện thoại đã ghép nối trên cùng Wi-Fi. Bản ghi phát ở đó, và trình duyệt của điện thoại có thể lưu nó. Mã không chứa khóa: điện thoại chưa ghép nối sẽ được yêu cầu ghép nối trước. Chỉ bản ghi và clip mới gửi được theo cách này.

### Chia sẻ với người hỗ trợ: một liên kết cho mỗi người

Mã ở đầu Settings → Phone app là **của bạn**. Nếu có người khác giúp bạn live, đừng đưa mã của bạn cho họ: hãy đưa cho mỗi người một liên kết riêng, có tên của họ. Khi đó bạn thấy ai đang kết nối, cho một số người chỉ xem, và chặn một người mà không ảnh hưởng ai khác.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Thêm một người**

1. Trên máy tính: Settings → Phone app → **People who can connect**.
2. Nhập tên của họ, chọn **Full access** hoặc **View only**, và bấm **Add a person**.
3. Một mã và một liên kết xuất hiện, **một lần duy nhất**. Họ quét mã bằng điện thoại, hoặc bạn gửi liên kết cho họ. Họ phải ở cùng Wi-Fi với máy tính.

Ứng dụng chỉ giữ một dạng đã được xáo trộn của khóa mỗi người, nên liên kết không thể hiện lần thứ hai. Nếu bị mất, bấm **New link** bên cạnh tên của họ; liên kết cũ ngừng hoạt động ngay lập tức.

**Mỗi loại người làm được gì**

| | Bạn (mã của chính bạn) | Full access | View only |
|---|---|---|---|
| Xem ai đang live, xem lại, chat, người tặng quà, người ủng hộ, phân tích, hoạt động | Có | Có | Có |
| Đọc ghi chú bàn giao trên một tài khoản | Có | Có | Có |
| Đọc các ghi chú về người xem | Chỉ khi bạn bật | Chỉ khi bạn bật | Chỉ khi bạn bật |
| Tạm dừng, kiểm tra ngay, tắt tiếng cảnh báo, ghi, đánh dấu một khoảnh khắc, thêm tài khoản, bật tắt công tắc của tài khoản | Có | Có | **Không** |
| Viết ghi chú bàn giao, và ghi chú về người xem khi chúng được chia sẻ | Có | Có | Không, trừ khi bạn cho phép |
| Xóa bất cứ thứ gì, thay đổi các cài đặt khác, xem các tệp của bạn, thêm hoặc xóa người | Không. Việc đó làm trên máy tính | Không | Không |

Người View only thấy **View only** ở đầu mọi màn hình, và các nút thay đổi một thứ gì đó không có ở đó. Quy tắc này do máy tính giữ, không phải trang web: một thay đổi gửi từ điện thoại View only sẽ bị từ chối dù điện thoại đó hiển thị gì. Tắt **Let the phone make changes** sẽ chặn mọi thay đổi từ mọi điện thoại, kể cả của bạn, và bao gồm cả việc viết ghi chú. Khi đó điện thoại của bạn nói dưới **More** rằng các thay đổi từ điện thoại đã bị tắt trên máy tính.

Màn hình của mỗi người cho biết họ là ai: **More** → **Signed in as Maya · view only**.

**Đổi hoặc xóa một người**

- **Đổi quyền của họ:** chọn Full access hoặc View only bên cạnh tên họ. Nó áp dụng ngay từ lần bấm kế tiếp của họ.
- **Cho họ liên kết mới:** **New link**. Liên kết họ có ngừng hoạt động ngay lập tức.
- **Xóa họ:** biểu tượng thùng rác bên cạnh tên họ, rồi **Remove**. Liên kết của họ ngừng hoạt động và một điện thoại họ đang mở bị ngắt trong vài giây. Các ghi chú họ đã viết được giữ lại, kèm tên của họ. Không ảnh hưởng ai khác.

**New key** (bên cạnh mã của chính bạn) chỉ đổi mã của riêng bạn. Nó không xóa những người trong danh sách: hãy xóa họ ở đó.

Danh sách cho thấy lần kết nối gần nhất của mỗi người. Trỏ vào dòng đó để xem địa chỉ trong mạng của bạn mà họ đã kết nối từ đó.

### Ghi chú mà nhóm của bạn chia sẻ

Có hai loại ghi chú, và chúng được chia sẻ khác nhau.

- **Ghi chú bàn giao** dành cho nhóm. Mọi người đã ghép nối luôn đọc được.
- **Ghi chú về người xem** ở lại trên máy tính. Không điện thoại nào đọc hay viết được cho đến khi bạn bật **Show notes about viewers in the phone app**. Mặc định tắt, để các ghi chú bạn viết cho riêng mình không vô tình bị người hỗ trợ thấy.

**Một ghi chú về người xem.** Khi bạn đã bật mục đó, mở một người ủng hộ trong ứng dụng điện thoại (một tài khoản → **Supporters** → một người) để đọc ghi chú về họ, và để viết nếu bạn được phép: một ngày sinh nhật, họ thích gì, đã hứa gì. Đó là cùng ghi chú mà ứng dụng trên máy tính hiện khi bạn mở người ủng hộ đó, và máy tính cho biết nó thuộc loại nào: "Private note (only on this PC)" hoặc một ghi chú mà những người đã ghép nối đọc được. Bên dưới là ai đã sửa lần cuối và khi nào, ví dụ "Last edited by Maya, 2 h ago", và **History** liệt kê mọi phiên bản trước. Một cây bút nhỏ bên cạnh một cái tên trong danh sách Supporters nghĩa là người đó có ghi chú.

Nếu hai người sửa cùng một ghi chú cùng lúc, lần lưu sau là lần được hiển thị. Nội dung trước đó **không bị mất**: nó nằm trong History, và người lưu sau được báo rằng ghi chú đã thay đổi trong lúc họ đang viết. Trên máy tính, ứng dụng hỏi trước: nếu ai đó đã đổi một ghi chú về người xem trong lúc bạn đang mở nó, ứng dụng hiện ghi chú của họ và của bạn và không lưu gì cho đến khi bạn chọn **Keep theirs**, **Keep mine** hoặc **Go back** để tiếp tục sửa.

**Một ghi chú bàn giao trên một tài khoản.** Một ghi chú ngắn "cho người trực tiếp theo", ở đầu màn hình của tài khoản đó: điều gì đã lên kế hoạch, cần để ý gì. Mọi người đã ghép nối đều đọc được, bất kể công tắc ghi chú về người xem đặt thế nào. Trên máy tính, nó nằm ở đầu Overview của tài khoản. Nó có cùng dòng "last edited by" và History.

Ghi chú là văn bản thuần, tối đa 2,000 ký tự cho một người xem và 500 cho một ghi chú bàn giao.

Hai công tắc trong Settings → Phone app → **Notes** (dưới **Advanced** trên trang đó):

- **Show notes about viewers in the phone app.** Mặc định tắt: các ghi chú về người xem ở lại trên máy tính, và không điện thoại nào đã ghép nối đọc hay viết được. Bật nó lên và mọi người đã ghép nối đọc được chúng trên trang của một người ủng hộ. Hãy đọc các ghi chú của bạn trước: bất cứ điều gì viết chỉ cho mắt bạn sẽ bị những người hỗ trợ của bạn thấy.
- **View-only people may write notes.** Mặc định tắt. Bật nó để cho người chỉ xem viết ghi chú bàn giao và, khi chúng được chia sẻ, ghi chú về người xem. Họ vẫn không thể thay đổi bất cứ thứ gì khác.

### Ai xem được gì

Nói thẳng, để không có bất ngờ:

- **Bất kỳ ai bạn đã ghép nối**, bằng mã của bạn hoặc một liên kết riêng của họ, thấy những gì ứng dụng đã lưu về các tài khoản bạn theo dõi: live, chat, quà, người ủng hộ, bản ghi, bài đăng, phân tích, hoạt động, dung lượng ổ đĩa đã dùng, và các ghi chú bàn giao. View only giới hạn những gì một người có thể **thay đổi**, không phải những gì họ có thể **thấy**.
- **Ghi chú về người xem** không ai thấy trên điện thoại cho đến khi bạn bật "Show notes about viewers in the phone app". Khi đã bật, mọi người đã ghép nối đều thấy.
- **Tên của một người** được hiển thị bên cạnh các ghi chú họ viết, cho mọi người đã ghép nối.
- **Bạn**, trên máy tính, thấy tên của mỗi người, quyền của họ, lần kết nối gần nhất và địa chỉ trong mạng của bạn mà họ đã kết nối từ đó. Không có gì khác về điện thoại của họ được ghi lại.
- **Không ai ngoài mạng của bạn** thấy bất cứ điều gì. Ứng dụng điện thoại chỉ trả lời các thiết bị trong cùng mạng với máy tính, và không có gì trong đó được gửi lên internet. Một người hỗ trợ ở nhà khác không dùng được; với họ, hãy dùng cảnh báo điện thoại hoặc cảnh báo cho nhóm trong Settings → Notifications.
- **Xóa một người** theo yêu cầu (dữ liệu của họ, từ máy tính) cũng xóa ghi chú về họ và mọi phiên bản trước của nó.

### Nó được giữ an toàn như thế nào

- Nó **tắt** cho đến khi bạn bật.
- Nó chỉ trả lời các thiết bị trong mạng riêng của máy tính này. Một cuộc gọi từ internet, hoặc từ phía bên kia của một VPN, bị từ chối dù nó có khóa nào.
- Không gì mở được nếu không có **khóa ghép nối**, nằm trong mã bạn quét. Hãy coi ảnh chụp của mã đó như một mật khẩu.
- Khóa dài đến mức không thể đoán. Sau mười khóa sai từ một địa chỉ trong mạng của bạn trong vòng mười phút, địa chỉ đó bị yêu cầu chờ mười phút; khóa đúng vẫn dùng được ngay, nên không ai có thể khóa bạn ra ngoài.
- Để hủy ghép nối một điện thoại: trên điện thoại đó, **More** → **Forget this phone**.
- Để hủy ghép nối cùng lúc mọi điện thoại đã dùng **mã của chính bạn**: trên máy tính, Settings → Phone app → **New key**. Một điện thoại đang kết nối vào lúc đó bị ngắt trong vài giây. Sau đó quét mã mới trên những điện thoại bạn còn muốn.
- Để chặn một người bạn đã thêm: Settings → Phone app → **People who can connect** → biểu tượng thùng rác bên cạnh tên họ. Họ bị ngắt trong vài giây. Khóa của mỗi người là của riêng họ, và chỉ một dạng đã được xáo trộn của nó được giữ trên máy tính.
- Để chặn tất cả cùng lúc: tắt **Phone app**.

Một điều cần biết: bên trong mạng gia đình của bạn, kết nối không được mã hóa, giống như một máy in hay một chiếc TV thông minh. Hãy dùng nó trên một mạng bạn tin tưởng. Đừng bật nó khi máy tính đang ở Wi-Fi công cộng như quán cà phê hay khách sạn.

### Ứng dụng điện thoại: khi có gì đó sai

| Bạn thấy gì | Vì sao | Cần làm gì |
|---|---|---|
| Trang không bao giờ tải ("site can't be reached") | Điện thoại và máy tính không cùng mạng | Đặt điện thoại vào cùng Wi-Fi với máy tính. Dữ liệu di động sẽ không được. Mạng Wi-Fi **khách** thường không kết nối được với các thiết bị khác: hãy dùng mạng chính. |
| Nó không bao giờ tải, và cả hai cùng một Wi-Fi | Windows Firewall đang chặn nó | Trên máy tính: Start → gõ **Allow an app through Windows Firewall** → Change settings → tìm **Python** (TT HostKit chạy trên nó) → đánh dấu **Private** → OK. Rồi thử lại. |
| Nó không bao giờ tải, và tường lửa đã cho phép | Một VPN trên máy tính đang cắt nó khỏi mạng gia đình | Trong ứng dụng VPN, bật "allow local network access" (có thể gọi là LAN access hoặc split tunnelling). Nếu không, VPN giấu máy tính khỏi điện thoại của bạn. |
| Trước đó chạy được, giờ không tải | Máy tính đã ngủ, TT HostKit đã đóng, hoặc router đã cấp cho máy tính một địa chỉ mới | Đánh thức máy tính và mở TT HostKit. Nếu vẫn lỗi, quét lại mã: địa chỉ bên trong nó luôn là địa chỉ hiện tại. |
| Trang "Pair this phone" xuất hiện | Điện thoại này không có khóa, hoặc khóa đã bị đổi bằng **New key** | Quét lại mã trong Settings → Phone app. |
| "That code is no longer valid" | Mã được quét từ một ảnh cũ hoặc một liên kết cũ | Quét mã đúng như đang hiện trên màn hình máy tính bây giờ. |
| "Too many wrong tries" | Mười khóa sai đến từ điện thoại này, thường từ một liên kết cũ | Quét mã đúng như đang hiện trên màn hình máy tính bây giờ. Khóa đúng dùng được ngay. |
| Settings báo "could not start on this port" | Một chương trình khác dùng số cổng đó | Settings → Phone app → **Port**: thử 8788 hoặc 8790. Mã tự cập nhật; quét lại nó. |
| Không có mã nào được hiện | Ứng dụng điện thoại đang tắt | Bật **Phone app** trên trang đó. |
| Một bản xem lại có chat nhưng "No recording for this live" | Live đó không được ghi | Bật **Record every live** cho tài khoản. Chat, quà và số liệu được lưu cho mọi live ứng dụng vào (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Nó được lưu ở dạng MKV, điện thoại không phát được | Settings → Live → **Recording format** → MP4. Các bản ghi làm từ đó trở đi phát được trên điện thoại. |
| Video đen hoặc không chạy, trên một điện thoại cũ | Bản ghi dùng định dạng video mới hơn mà điện thoại không giải mã được | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, cho các bản ghi làm từ đó trở đi. Phát bản này trên máy tính. |
| Các nút như Record bị thiếu | Điều khiển đang bị tắt | Settings → Phone app → Advanced → **Let the phone make changes**. |
| "View only" ở đầu trang, và các nút bị thiếu | Điện thoại này được ghép nối bằng liên kết view-only | Chủ sở hữu đổi nó trên máy tính: Settings → Phone app → People who can connect → **Full access** bên cạnh tên bạn. |
| Một người hỗ trợ đột nhiên thấy "Pair this phone" | Họ đã bị xóa, hoặc được cấp liên kết mới | Gửi cho họ liên kết mới, hoặc thêm lại họ trong People who can connect. |
| Không có ghi chú nào trên trang của một người ủng hộ | Ghi chú về người xem ở lại trên máy tính cho đến khi bạn chia sẻ | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Khi đó mọi người đã ghép nối sẽ đọc được. |
| "Too many wrong tries" chỉ trên điện thoại của một người hỗ trợ | Điện thoại đó cứ mở một liên kết cũ | Cấp cho họ một **New link**. Những người khác không bị ảnh hưởng: số lần được tính riêng cho mỗi địa chỉ trong mạng của bạn. |
| Live room báo "not connected to this live's chat" | Ứng dụng chưa vào phòng đó | Settings → Live → **Auto-connect to live chat**, hoặc mở live trong trình xem trên máy tính. |
| Ứng dụng điện thoại ở một ngôn ngữ tôi không đọc được | Ngôn ngữ của máy tính đã bị đổi, hoặc một ngôn ngữ đã được chọn trên điện thoại này | Trên điện thoại: **More** (tab cuối) → mở danh sách thả xuống trên màn hình đó → **English**. Nó ở gần đầu danh sách và luôn được viết là "English". Để đổi máy tính và mọi điện thoại theo nó, xem [Khắc phục sự cố](troubleshooting.md#language). |
| Các con số trông cũ | Trang đã ở chế độ nền | Mở lại; nó tự làm mới. Nếu không, kéo xuống hoặc mở lại tab. |
| Nó không hoạt động khi ở xa nhà | Theo thiết kế | Ứng dụng điện thoại dành cho mạng gia đình của bạn. Khi ở xa nhà, dùng cảnh báo điện thoại (Phần 1). |

Vẫn bị kẹt? Xem [Khắc phục sự cố](troubleshooting.md), hoặc [mở một issue](https://github.com/tthostkit/tthostkit/issues/new/choose) kèm những gì bạn đã thử.

---

## Phần 3. Quyền riêng tư khi một nhóm sử dụng

TT HostKit lưu những gì người khác đã làm trong các live công khai: tên, bình luận, quà của họ, và các bản ghi mà họ xuất hiện. Khi dùng một mình, những thứ đó ở lại trên máy tính của bạn. Với một nhóm, một phần trong đó đến tay người khác. Phần này nói chính xác là gì, và cách giữ cho gọn gàng.

### Mọi cách để một thứ đến tay người khác

| Bạn bật hoặc làm gì | Gì rời khỏi máy tính | Ai sau đó thấy được | Cách ngăn |
|---|---|---|---|
| Ứng dụng điện thoại, với mã của chính bạn | Không có gì đi lên internet. Các thiết bị trong mạng của bạn có khóa của bạn đọc được những gì ứng dụng đã lưu | Bạn, trên các thiết bị của chính bạn | **New key** (nó chỉ đổi mã của riêng bạn; người hỗ trợ giữ liên kết của họ), hoặc tắt ứng dụng điện thoại |
| Một liên kết cho người hỗ trợ (full access hoặc view only) | Tương tự, cho thiết bị của người đó | Người đó: live, chat, quà, người ủng hộ, bản ghi, bài đăng, phân tích, hoạt động, ghi chú bàn giao | Biểu tượng thùng rác bên cạnh tên họ |
| **Show notes about viewers in the phone app** (mặc định tắt) | Các ghi chú về người xem của bạn, đến các thiết bị đã ghép nối | Mọi người đã ghép nối, kèm tên của người viết mỗi ghi chú | Tắt lại |
| Cảnh báo điện thoại (ntfy) | Nội dung của mỗi cảnh báo, qua dịch vụ ntfy | Bất kỳ ai biết tên kênh của bạn | **New topic** |
| **Alerts for a team** (Discord hoặc Telegram) | Nội dung của mỗi cảnh báo bạn đã đánh dấu, và liên kết của nó nếu có. Không có ảnh, không có tệp | Mọi người trong kênh hoặc cuộc trò chuyện đó, và chính Discord hoặc Telegram | Tắt kênh; xóa webhook hoặc thu hồi token của bot |
| Một **Report** của một live, một danh sách cảm ơn, một danh sách đã xuất | Một tệp hoặc văn bản mà bạn tự gửi | Người bạn gửi cho, và người họ chuyển tiếp tiếp | Không thể rút lại khi đã gửi |
| **Send to phone…** | Một bản ghi, đến một điện thoại đã ghép nối trong mạng của bạn | Người cầm điện thoại đó, người có thể lưu tệp | Không thể rút lại khi đã lưu |
| **Move to another PC** | Một tệp zip chứa cơ sở dữ liệu và những gì bạn đã đánh dấu | Bất kỳ ai giữ tệp. Nó không có mật khẩu | Xóa tệp sau khi chuyển |

Không có gì trong bảng này được bật cho đến khi bạn bật hoặc làm. Ứng dụng không có máy chủ riêng, và không có đo từ xa.

### View only có nghĩa và không có nghĩa là gì

**View only** ngăn một người thay đổi mọi thứ: họ không thể tạm dừng, ghi, đánh dấu một khoảnh khắc, thêm tài khoản hoặc, trừ khi bạn cho phép, viết ghi chú. Nó không ẩn bất cứ điều gì. Một người hỗ trợ view-only đọc cùng chat, quà, người ủng hộ và phân tích như bạn, kể cả các số liệu tiền. Nếu ai đó không nên thấy điều đó, đừng ghép nối họ; hãy gửi cho họ một báo cáo hoặc dùng cảnh báo cho nhóm.

### Bạn, chủ sở hữu, thấy gì về người hỗ trợ

Tên của mỗi người, quyền của họ, lần kết nối gần nhất và địa chỉ trong mạng của bạn mà họ đã kết nối từ đó. Không có gì khác về điện thoại của họ được ghi lại. Tên của họ được hiển thị bên cạnh các ghi chú họ viết, cho mọi người đã ghép nối, và nó vẫn ở trên các ghi chú đó sau khi bạn xóa họ.

### Cái gì được giữ ở đâu

- **Khóa ghép nối.** Ứng dụng chỉ giữ một dạng đã được xáo trộn của khóa mỗi người hỗ trợ, nên một liên kết không thể hiện hai lần. Khóa ghép nối của chính bạn, và các khóa Discord và Telegram, được giữ trong tệp cài đặt trên máy tính nguyên như vậy: bất kỳ ai mở được tài khoản Windows của bạn đều đọc được chúng.
- **Trên mạng của bạn**, kết nối của ứng dụng điện thoại không được mã hóa. Hãy dùng nó trên một mạng bạn tin tưởng.
- **Một tệp cho máy tính khác** không chứa danh sách người hỗ trợ hay bất kỳ khóa ghép nối nào. Nhập một tệp để nguyên các ghép nối của máy tính đó, nên trên một máy tính mới bạn bật ứng dụng điện thoại và thêm lại những người hỗ trợ của bạn.

### Khi một người xem yêu cầu được xóa

Trên máy tính, bấm chuột phải vào người đó → **Erase this person's data…**. Nó xóa những gì ứng dụng đã lưu về họ, kể cả ghi chú của bạn về họ và mọi phiên bản trước của nó, và có thể ngăn họ bị lưu lại lần nữa. Nó không thể chạm tới những gì đã rời khỏi máy tính: một báo cáo ai đó đã được gửi, một tin nhắn Discord hoặc Telegram, một bản ghi đã lưu trên điện thoại của người hỗ trợ, một tệp làm cho máy tính khác. Hãy nhờ những người giữ chúng xóa đi. Các bản ghi, clip và ảnh chụp màn hình có người đó cũng không bị thay đổi; hãy xóa các tệp nếu chúng cần bỏ. Chi tiết nằm trong [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Cách làm tốt cho một nhóm

1. **Một liên kết cho mỗi người.** Đừng bao giờ chia sẻ mã của bạn hay liên kết của một người hỗ trợ cho người thứ hai. Khi đó xóa một người không ảnh hưởng ai khác, và mọi ghi chú mang đúng tên.
2. **Bắt đầu bằng View only.** Chỉ cấp Full access cho những người thực sự cần tạm dừng, ghi hoặc thêm tài khoản.
3. **Đọc các ghi chú của bạn trước khi chia sẻ.** Chỉ bật ghi chú về người xem khi mọi thứ trong đó phù hợp để cả nhóm đọc. Hãy viết ghi chú như thể một ngày nào đó người xem có thể yêu cầu xem chúng.
4. **Xóa người khi họ rời nhóm,** ngay trong ngày. Thỉnh thoảng nhìn vào "last connected"; xóa bất kỳ ai bạn không nhận ra và bấm **New key** cho mã của chính bạn.
5. **Giữ cảnh báo cho nhóm trong một kênh riêng tư.** Dùng một kênh Discord hoặc cuộc trò chuyện Telegram chỉ có nhóm trong đó, và chỉ đánh dấu những cảnh báo nhóm cần. Cảnh báo có thể chứa tên hoặc lời của người xem.
6. **Coi liên kết, mã và khóa như mật khẩu.** Gửi liên kết ghép nối thẳng cho người đó, không bao giờ trong một nhóm. Đừng đăng ảnh chụp màn hình của trang Phone app hay Notifications.
7. **Chỉ gửi báo cáo cho host và những người host nêu tên.** Chúng liệt kê người xem và những gì mỗi người đã tặng.
8. **Xóa những gì chỉ cần dùng một lần:** một tệp làm cho máy tính khác, một bản ghi đã gửi đến điện thoại, một danh sách đã xuất.
9. **Bản ghi của người khác là trách nhiệm của bạn.** Việc bạn có được ghi, giữ hay đăng live của người khác hay không tùy thuộc vào luật ở nơi bạn sống và quyền của họ. Hãy thống nhất trong nhóm ai được đăng gì, và xóa một bản ghi khi người trong đó yêu cầu.
10. **Chỉ trên một mạng bạn tin tưởng.** Tắt ứng dụng điện thoại khi máy tính đang ở Wi-Fi công cộng.
