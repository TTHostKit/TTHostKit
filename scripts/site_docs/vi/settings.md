# Tài liệu tham khảo cài đặt

Mọi cài đặt đều nằm ở trang **Settings** và được lưu ngay khi bạn thay đổi. Trang này được tạo từ `tthostkit/settings_schema.py`.

Cài đặt **theo từng tài khoản** có thể được ghi đè cho một tài khoản tại **Accounts → Overrides**. **Khởi động lại** nghĩa là thay đổi chỉ có hiệu lực sau khi khởi động lại ứng dụng.

## General

| Setting | Default | Notes |
|---|---|---|
| Language | auto | Ngôn ngữ của ứng dụng. Nút English bên cạnh luôn đưa bạn về tiếng Anh. |
| Theme | Dark | Màu tối hoặc sáng. 'Follow Windows' khớp với thiết lập Windows của bạn. |
| Sidebar | Pinned open | Pinned giữ menu luôn mở. Auto-hide thu menu thành các biểu tượng và mở ra khi bạn trỏ chuột vào. |
| Sidebar side | Follow the language | Đặt menu ở bên trái hoặc bên phải. 'Follow the language' đặt menu ở bên phải với tiếng Ả Rập và tiếng Urdu, còn lại ở bên trái. |
| Back and Forward bar | On | Cho thấy bạn vừa đến từ đâu, với Back và Forward ở góc trên bên phải. Alt+Left, Alt+Right và các nút bên của chuột cũng dùng được. |
| Start with Windows | On | Tự mở TT HostKit khi bạn đăng nhập Windows, để bạn không bỏ lỡ live nào. |
| Start minimised to tray | On | Khi khởi động cùng Windows, ứng dụng lặng lẽ chờ trong khay hệ thống thay vì mở cửa sổ. |
| Close button hides to tray | Off | On: nút X ẩn cửa sổ vào biểu tượng khay và tiếp tục theo dõi. Off: nút X đóng hẳn ứng dụng. |
| Ask before quitting | Off | Hỏi 'Are you sure?' trước khi thoát, để bạn không vô tình ngừng theo dõi. |
| Log level | Info | Mức chi tiết được ghi vào trang Logs. Để Info trừ khi bạn đang báo cáo sự cố. |
| Browse | On | Hiện Browse trong menu. Tắt nếu bạn không bao giờ xem TikTok trong ứng dụng; không có gì bị xóa. |
| Analytics | On | Hiện Analytics trong menu. Tắt nếu bạn chỉ ghi live; không có gì bị xóa. |
| Search | On | Hiện Search trong menu. Tắt nếu bạn không bao giờ tìm trong chat và người dùng; không có gì bị xóa. |
| Activity | On | Hiện Activity trong menu. Tắt nếu bạn không đọc danh sách sự kiện; chúng vẫn được giữ lại. |
| Recordings | On | Hiện Recordings trong menu. Tắt nếu bạn không ghi live; các tệp đã lưu vẫn còn. |
| Live co-pilot | On | Hiện các nút Co-pilot trên Analytics và trong trình xem live. Tắt nếu bạn không bao giờ tự live; không có gì bị xóa. |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | Tần suất kiểm tra hồ sơ của mỗi người để tìm người theo dõi mới, thay đổi tên, tiểu sử và ảnh đại diện. _(theo từng tài khoản)_ |
| Posts check interval | 1200 s | Tần suất tìm video và bài đăng ảnh mới. _(theo từng tài khoản)_ |
| Stories check interval | 1800 s | Tần suất tìm story mới. Story biến mất sau 24 giờ, nên cứ 30 phút một lần là đủ. _(theo từng tài khoản)_ |
| Follower / following list interval | 86400 s | Tần suất đọc lại danh sách người theo dõi và đang theo dõi. Các danh sách này rất lớn, nên mỗi ngày một lần là hợp lý. _(theo từng tài khoản)_ |
| Live check interval | 60 s | Tần suất kiểm tra xem ai đó đã bắt đầu live chưa. Ngắn hơn nghĩa là cảnh báo nhanh hơn nhưng nhiều lưu lượng hơn. _(theo từng tài khoản)_ |
| Check more often near usual live times | On | Vào khung giờ trong ngày mà một tài khoản thường live, việc kiểm tra diễn ra nhiều gấp đôi (không bao giờ dưới 30 giây). _(theo từng tài khoản)_ |
| Jitter | 20 % | Thêm một chút ngẫu nhiên vào thời điểm mỗi lần kiểm tra để ứng dụng bớt giống robot. |
| Stagger between accounts | 8 s | Dàn đều các lần kiểm tra đầu tiên khi ứng dụng khởi động, thay vì kiểm tra mọi người cùng lúc. |
| Concurrent requests | 3 | Số lần kiểm tra được chạy cùng lúc. Càng thấp càng nhẹ cho kết nối của bạn. |
| Request timeout | 30 s | Thời gian chờ TikTok trả lời trước khi bỏ lần kiểm tra đó. |
| Backoff base | 60 s | Sau một lần kiểm tra thất bại, chờ khoảng này rồi mới thử lại. Thời gian chờ nhân đôi mỗi lần thất bại. |
| Backoff ceiling | 600 s | Thời gian chờ lâu nhất giữa các lần thử lại khi có thứ gì đó liên tục thất bại. |
| Alert after consecutive failures | 5 | Báo cho bạn khi một tài khoản thất bại chừng này lần kiểm tra liên tiếp. |
| Follower milestone step | 1000 | Cảnh báo khi số người theo dõi vượt một mốc tròn, ví dụ mỗi 1,000. Đặt 0 để tắt. _(theo từng tài khoản)_ |
| Minimum gap between history points | 600 s | Tần suất một điểm được lưu vào biểu đồ người theo dõi khi không có gì thay đổi. Khi có thay đổi thì luôn được lưu. |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | On | Khi ai đó bắt đầu live, lặng lẽ vào chat (không đăng nhập) để ghi bình luận, quà và khách mời. _(theo từng tài khoản)_ |
| Auto-open live viewer | Off | Tự mở cửa sổ trình xem live ngay khi ai đó bắt đầu live. _(theo từng tài khoản)_ |
| Auto-record lives | Off | Tự động ghi mọi live thành tệp video trên máy tính của bạn. _(theo từng tài khoản)_ |
| Viewer starts muted | On | Trình xem live mở ra khi đang tắt tiếng. Bấm vào loa để bật tiếng. |
| Viewer volume | 60 % | Âm lượng ban đầu của trình xem live. |
| Stream quality | Best available | Chất lượng video khi xem và ghi. Thấp hơn thì dùng ít internet và dung lượng ổ đĩa hơn. |
| Save chat logs | On | Giữ một bản sao chat, quà và khách mời của mỗi live để bạn đọc sau. _(theo từng tài khoản)_ |
| Log viewer joins | Off | Ghi cả mọi người vào live. Hữu ích để phát hiện người, nhưng làm nhật ký lớn hơn nhiều. |
| Chat lines kept in viewer | 2000 | Số tin nhắn chat mà trình xem giữ trên màn hình. Tin cũ hơn sẽ cuộn đi. |
| Reconnect attempts | 5 | Nếu kết nối live bị ngắt khi họ vẫn đang live, thử kết nối lại chừng này lần. |
| End-of-live grace | 90 s | Sau khi kết nối bị ngắt, chờ khoảng này rồi mới quyết định live đã thực sự kết thúc. |
| Chat keywords to alert on | auto | Các từ hoặc tên cần lắng nghe trong chat live, cách nhau bằng dấu phẩy. Bạn nhận cảnh báo khi có người nói một từ trong đó. _(theo từng tài khoản)_ |
| Keyword alert cooldown | 120 s | Sau một cảnh báo từ khóa, im lặng về cùng từ đó trong cùng live trong khoảng thời gian này. |
| ffmpeg | auto | Công cụ miễn phí dùng để ghi live. Để trống và ứng dụng sẽ tự tìm giúp bạn. |
| Recordings to keep per account | 0 recordings | Chỉ giữ các bản ghi mới nhất của mỗi tài khoản; bản cũ hơn đi vào Thùng rác. 0 là giữ tất cả. _(theo từng tài khoản)_ |
| Make recordings smaller | Off: keep as recorded | Sau khi live kết thúc, mã hóa lại bản ghi để nó chiếm ít dung lượng hơn. Dùng bộ xử lý của máy tính trong một lúc. _(theo từng tài khoản)_ |
| Custom: quality number | 29 | Dành cho Custom. 18 gần như giữ nguyên như đã ghi, 40 rất nhỏ và mờ. 26 đến 32 phù hợp với hầu hết các live. _(theo từng tài khoản)_ |
| Custom: picture size | Keep the size | Dành cho Custom. Làm nhỏ chính hình ảnh, giúp tiết kiệm dung lượng nhiều nhất. _(theo từng tài khoản)_ |
| Encode with | H.265: smallest | H.265 cho tệp nhỏ nhất. H.264 lớn hơn nhưng phát được trên mọi thiết bị, kể cả điện thoại cũ và phần mềm biên tập. |
| Recording format | MP4 (remux after) | Loại tệp của bản ghi. MP4 phát được ở mọi nơi. TS là tệp thô và an toàn nhất nếu máy tính bị sập. |
| Maximum recording length | 6.0 h | Dừng bản ghi sau khoảng thời gian này, để một live bị quên không làm đầy ổ đĩa của bạn. _(theo từng tài khoản)_ |
| Stop recording below free space | 5.0 GB | Dừng ghi nếu ổ đĩa của bạn sắp đầy đến mức này. |
| Warn when free space is below | 10.0 GB | Trạng thái ghi cảnh báo khi ổ chứa bản ghi còn ít dung lượng trống hơn mức này, trước khi việc ghi buộc phải dừng. |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | On | Cho thấy ai tham gia cùng host trên màn hình trong các live nhiều khách mời. _(theo từng tài khoản)_ |
| Alert on every guest | Off | Cảnh báo cho mọi khách mời. Off: chỉ cảnh báo khi người bạn theo dõi tham gia với tư cách khách mời. |
| Resolve guest names | On | Gắn tên cho khách mời bằng cách đối chiếu với những người đã thấy trong chat hoặc trong các live trước. |
| Audience spotting | On | Theo dõi chat live để tìm những người bạn quan tâm và báo cho bạn khi họ xuất hiện. |
| Spot watched accounts in audiences | On | Cũng phát hiện các tài khoản trong danh sách Accounts của bạn khi họ xuất hiện trong live của người khác. |
| Extra people to spot | auto | Các @username khác cần để mắt tới trong các live, cách nhau bằng dấu phẩy. Bạn không cần theo dõi họ. |
| Spot alert cooldown per person/room | 1800 s | Sau khi phát hiện ai đó, chờ khoảng này rồi mới cảnh báo về họ trong cùng live lần nữa. |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | On | Giữ một bản sao về ai theo dõi mỗi tài khoản và họ theo dõi ai, để bạn tìm kiếm và thấy các thay đổi. _(theo từng tài khoản)_ |
| Cache followers | On | Bao gồm danh sách những người theo dõi họ. _(theo từng tài khoản)_ |
| Cache following | On | Bao gồm danh sách những người họ theo dõi. _(theo từng tài khoản)_ |
| Most people kept per list | 20000 | Ngừng đọc một danh sách sau chừng này người. Danh sách khổng lồ mất rất nhiều thời gian và nhiều yêu cầu. _(theo từng tài khoản)_ |
| Pause between pages | 1.5 s | Tạm dừng ngắn giữa mỗi trang của danh sách, để TikTok không bị truy cập quá nhanh. |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Xấp xỉ một kim cương quà tặng kiếm được bao nhiêu, dùng cho ước tính thu nhập. Khoản chi trả thực tế có thể khác. _(theo từng tài khoản)_ |
| Currency symbol | $ | Ký hiệu tiền tệ hiện cạnh các ước tính thu nhập. _(theo từng tài khoản)_ |
| Clip lead-in | 15 s | Giữ bao nhiêu video trước một đoạn nổi bật khi bạn tạo clip. |
| Clip lead-out | 20 s | Giữ bao nhiêu video sau một đoạn nổi bật khi bạn tạo clip. |
| Clip export | Instant, lossless | Instant nhanh và giữ nguyên chất lượng nhưng có thể bắt đầu sớm một giây. Frame-accurate chính xác nhưng chậm hơn. |
| Chat subtitle display time | 4.0 s | Mỗi tin nhắn chat ở lại trên màn hình bao lâu trong phụ đề chat đã xuất. |
| Gone quiet after | 3 lives | Một người ủng hộ hàng đầu bị đánh dấu là 'gone quiet' sau khi vắng chừng này live liên tiếp của bạn. |
| Follower attribution window | 172800 s | Một người theo dõi mới hoặc đã mất được tính cho live hoặc bài đăng gần nhất trong khoảng thời gian này trước đó. |
| Highlight reel length | 60 s | Độ dài xấp xỉ của reel nổi bật tự động. |
| Captions on reel moments | On | Hiện một chú thích ngắn trên mỗi khoảnh khắc trong reel, chẳng hạn 'Gift burst'. |
| Vertical reel (9:16) | On | Làm reel theo chiều dọc (9:16) cho TikTok, Reels và Shorts. Off giữ nguyên khung hình của bản ghi. |

## Goals & reports

| Setting | Default | Notes |
|---|---|---|
| Monthly diamond goal | 0 | Analytics cho thấy tiến độ của bạn so với mục tiêu này. 0 = không có mục tiêu. Mỗi tài khoản có thể có mục tiêu riêng. _(theo từng tài khoản)_ |
| Monthly follower goal | 0 | Số người theo dõi mới cần đạt trong một tháng. 0 = không có mục tiêu. Mỗi tài khoản có thể có mục tiêu riêng. _(theo từng tài khoản)_ |
| Make a monthly report | On | Đầu mỗi tháng, một báo cáo một trang của tháng trước được lưu cho mọi host đã live. |
| Tell me about unusual lives | On | Sau một live: một kỷ lục, một người tặng quà hàng đầu quay lại sau một thời gian vắng, hoặc một live thấp hơn nhiều so với mức thường của bạn. |
| Raise the live goal when it is reached | Off | Mục tiêu của co-pilot tăng lên theo mức bước bên dưới mỗi khi bạn đạt được nó. _(theo từng tài khoản)_ |
| Raise it by | 25 % | Mục tiêu kế tiếp cao hơn bao nhiêu. _(theo từng tài khoản)_ |
| Never raise it past | 0 | 0 = không giới hạn. _(theo từng tài khoản)_ |
| Show take-home money | Off | Thêm số tiền bạn giữ lại sau phần của nền tảng và phí của agency, bên cạnh giá trị ước tính. _(theo từng tài khoản)_ |
| Platform's share | 0.0 % | Phần giá trị của một kim cương mà nền tảng giữ lại. 0 nếu giá trị kim cương của bạn đã là số tiền bạn nhận. _(theo từng tài khoản)_ |
| Agency's fee | 0.0 % | Được lấy từ phần còn lại sau phần của nền tảng. _(theo từng tài khoản)_ |
| Show the forecast | On | Ước tính số kim cương cho số giờ bạn dự định, ở Analytics → Overview. |
| Hours I plan to go live | 10.0 h | Dự báo được tính cho chừng này giờ. _(theo từng tài khoản)_ |
| Base it on my last | 12 lives | Ước tính dựa trên bao nhiêu live gần đây. |
| Ideal length: lives needed | 2 lives | Một đoạn của live chỉ được đánh giá khi có ít nhất chừng này live kéo dài đến mức đó. |
| Ideal length: tailing off means | 40 % | Tốc độ được coi là đã giảm khi nó nằm dưới tỷ lệ này so với đoạn tốt nhất của bạn. |
| Hosts side by side: measures | auto | Để trống để chọn tất cả. Chọn từ: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | @username của một host khác mà ứng dụng này theo dõi. Trống = host được theo dõi mà bạn có nhiều người xem chung nhất. _(theo từng tài khoản)_ |
| Posts: a live counts as following if within | 24 h | Số giờ giữa một bài đăng và lúc bắt đầu live kế tiếp. |
| Posts: compare with my last | 10 lives | Mức thường của bạn là tốc độ ở giữa của chừng này live trước đó. |
| Posts: a gap needs at least | 2 posts | Một khoảng cách giữa đăng bài và lên live chỉ được gọi là tốt nhất khi có ít nhất chừng này bài đăng. |
| Posts: your usual needs at least | 5 posts | Một bài đăng chỉ được gọi là trên hoặc dưới mức thường của bạn khi có ít nhất chừng này bài đăng khác có số đo ở cùng độ tuổi. |
| Posts: a best day or hour needs at least | 3 posts | Một ngày hoặc một giờ chỉ được gọi là thời điểm đăng bài tốt nhất khi có ít nhất chừng này bài đăng. |
| Posts: taking off means | 3.0 times usual | Một bài đăng gần đây được coi là bùng nổ khi lượt xem đạt chừng này lần mức thường của tài khoản ở cùng độ tuổi. Thấp hơn thì cảnh báo thường xuyên hơn. _(theo từng tài khoản)_ |
| Best times: diamonds per viewer hour | On | Thêm số đo này vào bản đồ nhiệt Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Được sao chép vào bộ nhớ tạm để bạn tự gửi. Bạn có thể dùng {name}, {username}, {host} và {days}. _(theo từng tài khoản)_ |

## Live helpers

| Setting | Default | Notes |
|---|---|---|
| Warn when the room is emptying | On | Co-pilot cảnh báo khi người xem hoặc chat giảm nhanh. |
| Warn at a fall of | 30 % | Mức giảm người xem hoặc chat lớn đến đâu thì được tính là sụt. |
| Measured over | 120 s | Khoảng thời gian dùng để đo mức giảm. |
| Then stay quiet for | 300 s | Để một đợt sụt không cảnh báo hết lần này đến lần khác. |
| Watch | Viewers and chat | Theo dõi số người xem, tốc độ chat, hay cả hai. |
| Tell me when a top supporter arrives | On | Hiện trên co-pilot khi ai đó thuộc các nhóm bên dưới vào live của bạn. |
| Which supporters | Whale, Regular | Các nhóm từ Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Một âm thanh khi người ủng hộ hàng đầu đến, phát trên máy tính này. |
| Show the battle gap | On | Dưới thanh battle: khoảng cách, tốc độ ghi điểm của mỗi bên, và những gì bạn cần để hòa. |
| Highlight the last | 30 s | Những giây cuối của một battle được làm nổi bật. |
| Scoring rate measured over | 30 s | Tốc độ ghi điểm dưới thanh battle được tính trung bình trong khoảng thời gian này. |
| Hide repeated messages | On | Một tin nhắn lặp lại quá nhiều lần sẽ bị loại khỏi các danh sách của co-pilot. |
| Repeated at least | 3 times | Cùng một tin nhắn phải xuất hiện bao nhiêu lần thì mới bị ẩn. |
| Within | 60 s | Các lần lặp phải xảy ra trong khoảng thời gian này. |
| My warn words | auto | Danh sách của riêng bạn. Co-pilot đánh dấu một bình luận có chứa một từ trong đó. Nó không nói gì về quy tắc của TikTok. |
| Moderator view | Off | Co-pilot không có số liệu tiền, dành cho người hỗ trợ trong phòng. |
| Panels to show | alerts, questions, returning, first, goal | Bất kỳ mục nào trong: alerts, questions, returning, first, goal. |
| Digest after every live | On | Những khoảnh khắc hàng đầu, những lần sụt lớn nhất, người tặng quà hàng đầu mới và vài gợi ý, được lưu khi live kết thúc. |
| Top moments to list | 5 | Bản tóm tắt liệt kê bao nhiêu khoảnh khắc hay nhất của live. |
| Drop-offs to list | 3 | Bản tóm tắt liệt kê bao nhiêu lần người xem sụt mạnh nhất. |
| A drop-off is a fall of | 20 % | Người xem giảm chừng này tỷ lệ từ phút này sang phút kế tiếp. |
| Top gifters to check for new faces | 5 | Bản tóm tắt nêu tên bất kỳ ai mới trong số chừng này người tặng quà hàng đầu. |
| Overlays for OBS | Off | Phục vụ năm trang nguồn trình duyệt chỉ trên máy tính này: thanh mục tiêu, bảng xếp hạng người tặng quà, quà gần đây, kết quả bình chọn và người thắng quà tặng. _(khởi động lại)_ |
| Port | 8765 | Các trang nằm tại http://127.0.0.1:<port>/ trên máy tính này. _(khởi động lại)_ |
| Leaderboard rows | 5 | Số người tặng quà mà overlay bảng xếp hạng hiển thị. |
| Recent gifts shown | 6 | Số quà mới nhất mà overlay quà gần đây hiển thị. |
| Gift-tier triggers | Off | Ghi một dòng vào Triggers/events.jsonl và vào máy chủ overlay khi một món quà đạt một mức, để các công cụ khác dùng. |
| Tiers (diamonds) | 100, 1000, 5000 | Một món quà kích hoạt mức cao nhất mà nó đạt tới. |
| Remind me before a planned live | 15 min | Một cảnh báo trước chừng này thời gian so với một khung trong kế hoạch tuần của bạn (co-pilot → Before you go live). 0 = không nhắc. |
| Speak alerts during a live | Off | Khi co-pilot đang mở cho một live, máy tính đọc to các sự kiện được chọn bên dưới. Không có gì được gửi vào chính live. |
| Mute voice alerts for now | Off | Tắt tiếng nói và âm thanh mà không đổi các lựa chọn của bạn. Nút loa trên co-pilot cũng làm điều tương tự. |
| A gift arrives | Say it | Điều xảy ra khi một món quà bằng hoặc lớn hơn mức bên dưới đến: người gửi và tên quà được đọc lên, hoặc một âm thanh ngắn được phát. |
| Only gifts worth at least | 100 diamonds | Quà nhỏ hơn sẽ im lặng, để một chuỗi hoa hồng không nói chồng lên bạn. |
| A top supporter arrives | Say it | Khi ai đó thuộc các nhóm bạn đã chọn (Supporter arrives, ở trên) vào live: 'Maya is here', hoặc một âm thanh ngắn. |
| A new follower | Nothing | Khi ai đó theo dõi trong lúc live. Mặc định tắt: trong một live đông, như vậy là nói quá nhiều. |
| A question in chat | Nothing | Khi một bình luận kết thúc bằng dấu chấm hỏi, nó được đọc lên. Mặc định tắt. |
| Voice volume | 80 % | Giọng đọc to đến mức nào. Âm thanh dùng âm lượng của hệ thống. |
| Voice speed | 0 | 0 là tốc độ bình thường của giọng đọc. Thấp hơn thì chậm hơn, cao hơn thì nhanh hơn. |
| Voice | auto | Tên của một giọng đọc đã cài. Trống = mặc định của hệ thống. Chọn từ danh sách trong Voice alerts của co-pilot. |
| Pause between lines | 1.5 s | Khoảng lặng sau mỗi câu được đọc, để các cảnh báo không bao giờ dính vào nhau. |
| Lines that may wait | 5 | Khi có nhiều hơn chừng này câu đang chờ, câu cũ nhất bị bỏ, để một đợt quà dồn dập không nói hàng phút. |

## Live co-pilot

| Setting | Default | Notes |
|---|---|---|
| Goal | Diamonds | Thanh tiến độ trong cửa sổ co-pilot đếm cái gì trong một live. |
| Goal target | 1000 | Con số bạn muốn đạt trong một live. 0 ẩn thanh mục tiêu. |
| Question stays open for | 180 s | Một câu hỏi chưa được trả lời ở lại trên co-pilot bao lâu trước khi biến mất. |
| Window opacity | 92 % | Cửa sổ co-pilot trong suốt đến mức nào, để bạn đặt nó lên trên các ứng dụng khác. |
| Text size | 13 px | Cỡ chữ trong cửa sổ co-pilot. |
| Open when my account goes live | Off | Tự mở co-pilot khi tài khoản bên dưới bắt đầu live. |
| My account | auto | @username của chính bạn. Co-pilot coi tài khoản này là host. |

## Weekly digest

| Setting | Default | Notes |
|---|---|---|
| Make a weekly digest | On | Mỗi tuần một lần, tạo bản tóm tắt một trang về tăng trưởng, live hay nhất, người ủng hộ hàng đầu và thời điểm tốt nhất. |
| Day | Monday | Ngày nào trong tuần thì bản tóm tắt tuần được tạo. |
| Time | 09:00 | Mấy giờ trong ngày thì bản tóm tắt tuần được tạo. |
| Send headline to phone | On | Cũng gửi các số liệu chính đến điện thoại của bạn, nếu cảnh báo điện thoại đang bật. |
| Open the digest when it is ready | Off | Mở trang tóm tắt trong trình duyệt của bạn ngay khi nó được tạo. |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | On | Theo dõi video và bài đăng ảnh mới. _(theo từng tài khoản)_ |
| Auto-download new posts | On | Lưu mọi bài đăng mới vào máy tính của bạn ngay khi nó xuất hiện. _(theo từng tài khoản)_ |
| Download existing posts at first check | Off | Cũng lưu những bài đăng đã có sẵn khi bạn thêm tài khoản. _(theo từng tài khoản)_ |
| Track stories | On | Theo dõi story mới. _(theo từng tài khoản)_ |
| Auto-download stories | On | Lưu story vào máy tính của bạn trước khi chúng biến mất sau 24 giờ. _(theo từng tài khoản)_ |
| Posts examined per check | 30 | Số bài đăng mới nhất được xem mỗi lần kiểm tra. 30 là nhiều trừ khi ai đó đăng rất nhiều. |
| yt-dlp format | bv*+ba/b | Nâng cao: trình tải chọn chất lượng video nào. Để nguyên trừ khi bạn biết mình cần đổi. |
| gallery-dl fallback for photo posts | On | Dùng một công cụ tải thứ hai cho các bài đăng ảnh dạng trình chiếu khi công cụ đầu không làm được. |
| Download timeout | 600 s | Bỏ một lần tải nếu nó mất lâu hơn mức này. |
| Download sub-folder | {handle} | Cách các bản tải được xếp vào thư mục, ví dụ một thư mục cho mỗi tài khoản. |
| Latest posts shown for an account | 12 posts | Số bài đăng mà Overview của một tài khoản hiển thị ban đầu. Xem thêm sẽ thêm cùng số lượng đó. Mỗi tài khoản có thể có thiết lập riêng. _(theo từng tài khoản)_ |
| Track post performance | On | Ghi lại lượt xem và lượt thích của mỗi bài đăng gần đây theo thời gian, để bạn thấy nó tăng nhanh thế nào. _(theo từng tài khoản)_ |
| Sample views and likes every | 3600 s | Tần suất ghi nhận lượt xem và lượt thích. Chúng được đọc trong lần kiểm tra bài đăng thông thường. _(theo từng tài khoản)_ |
| Track each post for | 14 days | Các bài đăng cũ hơn mức này không còn được lấy mẫu. |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Alerts on | On | Off: không có cửa sổ bật lên và không có cảnh báo điện thoại. Mỗi tài khoản có thể được tắt riêng; hoạt động của nó vẫn được ghi lại. _(theo từng tài khoản)_ |
| Windows toasts | On | Hiện thông báo bật lên trên máy tính này. |
| Toast sound | On | Phát âm thanh cùng mỗi thông báo bật lên. |
| Which sound | Windows default | Âm thanh mà một cảnh báo phát ra. Mỗi tài khoản có thể có âm riêng, để bạn biết là ai mà không cần nhìn. _(theo từng tài khoản)_ |
| My own sound file | auto | Một tệp .wav để phát khi chọn 'My own sound file'. Mỗi tài khoản có thể có tệp riêng. _(theo từng tài khoản)_ |
| ntfy push to phone | Off | Gửi cảnh báo đến điện thoại của bạn bằng ứng dụng ntfy miễn phí. Quét mã QR ở trên để thiết lập. |
| ntfy server | https://ntfy.sh | Dịch vụ ntfy được dùng. Để ntfy.sh trừ khi bạn tự chạy máy chủ riêng. |
| ntfy topic | auto | Tên kênh riêng của bạn cho cảnh báo điện thoại. Ai biết tên này đều đọc được chúng, nên hãy giữ bí mật. |
| ntfy access token | auto | Chỉ cần nếu bạn tự chạy một máy chủ ntfy được bảo vệ bằng mật khẩu. |
| Attach cover/avatar images | On | Thêm ảnh đại diện hoặc ảnh bìa video vào cảnh báo điện thoại. |
| Discord alerts for a team | Off | Gửi các cảnh báo được đánh dấu trong Events đến một kênh Discord. Mọi người trong kênh đó đều đọc được. |
| Discord webhook link | auto | Dán liên kết webhook từ phần cài đặt của kênh (Integrations, Webhooks). Giữ riêng tư: nó cho phép bất kỳ ai đăng ở đó. |
| Telegram alerts for a team | Off | Gửi các cảnh báo được đánh dấu trong Events đến một cuộc trò chuyện Telegram qua bot của riêng bạn. Mọi người trong cuộc trò chuyện đó đều đọc được. |
| Telegram bot token | auto | Token mà BotFather đưa cho bạn cho bot của bạn. Giữ riêng tư: nó cho phép bất kỳ ai gửi tin nhắn với tư cách bot. |
| Telegram chat ID | auto | Số của cuộc trò chuyện hoặc nhóm mà bot đăng vào (số của nhóm bắt đầu bằng -), hoặc một @channelname công khai. |
| Do not disturb | Off | Tắt tiếng mọi cảnh báo. Mọi thứ vẫn được ghi lại trong Activity. |
| Quiet hours | Off | Bật giờ yên lặng, ví dụ qua đêm. |
| Quiet from | 23:00 | Khi giờ yên lặng bắt đầu. |
| Quiet until | 07:30 | Khi giờ yên lặng kết thúc. |
| During quiet hours | Deliver silently | Điều xảy ra trong giờ yên lặng: cảnh báo đến mà không có âm thanh, bị giữ lại, hoặc chỉ các live được cho qua. |
| Toast 'Mute' button duration | 60 min | Nút Mute trên một thông báo bật lên tắt tiếng cảnh báo trong bao lâu. |

### Thông báo theo từng sự kiện

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Tài khoản bắt đầu live | On | On | 4 |
| Live kết thúc | Off | Off | 2 |
| Bài đăng mới | On | On | 3 |
| Một bài đăng đang bùng nổ | On | On | 3 |
| Story mới | On | On | 3 |
| Khách mời tham gia một host được theo dõi | On | Off | 3 |
| Tài khoản được theo dõi là khách mời ở nơi khác | On | On | 4 |
| Người được theo dõi bị phát hiện trong khán giả của một live | On | On | 3 |
| Từ khóa được nói trong chat live | On | Off | 3 |
| Biệt danh thay đổi | On | On | 3 |
| Tiểu sử thay đổi | On | Off | 2 |
| Ảnh đại diện thay đổi | On | Off | 2 |
| Mốc người theo dõi | On | Off | 2 |
| Ghi xong | On | Off | 2 |
| Bài đăng đã tải xong | Off | Off | 1 |
| Lỗi lặp lại / không thể truy cập tài khoản | On | Off | 3 |
| Có bản cập nhật TT HostKit | On | Off | 2 |
| Bản tóm tắt tuần đã sẵn sàng | On | On | 3 |
| Một live kỷ lục (nhiều kim cương hoặc người xem nhất từ trước đến nay) | On | On | 3 |
| Một người tặng quà hàng đầu quay lại sau một thời gian vắng | On | Off | 3 |
| Một live thấp hơn nhiều so với mức thường của bạn | Off | Off | 2 |
| Báo cáo tháng đã sẵn sàng | On | Off | 2 |
| Bản tóm tắt sau live đã sẵn sàng | On | Off | 2 |
| Một live không được ghi, hoặc chỉ ghi một phần | On | On | 4 |
| Một live đã lên kế hoạch sắp bắt đầu | On | On | 4 |

## Phone app

| Setting | Default | Notes |
|---|---|---|
| Phone app | Off | Phục vụ một TT HostKit cỡ điện thoại cho các điện thoại bạn ghép nối bằng cách quét mã. Chỉ trên Wi-Fi của chính bạn; mặc định tắt. |
| Let the phone make changes | On | On: điện thoại đã ghép nối có thể tạm dừng, kiểm tra, ghi và thêm tài khoản. Off: nó chỉ có thể xem. Nó không bao giờ xóa được. |
| Port | 8787 | Cổng mà ứng dụng điện thoại được phục vụ. Windows có thể hỏi một lần để cho phép nó trên mạng riêng tư: hãy đồng ý. |
| Pairing key | auto | Bí mật nằm trong mã ghép nối. Ai trên Wi-Fi của bạn có nó đều mở được ứng dụng điện thoại, nên hãy giữ riêng tư. |
| Show notes about viewers in the phone app | Off | On: ghi chú về người xem hiện trong ứng dụng điện thoại cho mọi người đã ghép nối. Off: chúng chỉ ở trên máy tính này. |
| View-only people may write notes | Off | On: người chỉ xem cũng có thể viết ghi chú về người xem và ghi chú bàn giao. Họ vẫn không thể thay đổi bất cứ thứ gì khác. |

## Capture

| Setting | Default | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Dùng được trong mọi cửa sổ của ứng dụng. Trống = không có phím tắt. |
| Copy each screenshot to the clipboard | On | Sẵn sàng để dán vào chat hoặc trình biên tập. |
| Screenshots folder | auto | Trống = <data>/Screenshots. Bên trong có một thư mục cho mỗi tài khoản. |
| Record shortcut | Ctrl+Shift+R | Bắt đầu và dừng ghi cửa sổ đang ở phía trước. Trống = không có phím tắt. |
| Record sound | On | Những gì máy tính đang phát (live hoặc bản xem lại như bạn nghe) được đưa vào bản ghi. |
| Recording shape | As the window | Một khung cố định sẽ đặt vừa cửa sổ vào trong khung đó. |
| Save the last | 30 s | Phím tắt 'Save the last seconds' cắt ra bao nhiêu của một live từ bản ghi đang chạy. |
| Save the last seconds shortcut | Ctrl+Shift+L | Trống = không có phím tắt. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Hình dạng của thẻ chia sẻ và thẻ hoạt hình. |
| Show the TikTok safe-zone guide | Off | Đánh dấu nơi các nút và chú thích của chính TikTok nằm, trong chế độ trình chiếu và trên bản xem trước thẻ. Không bao giờ có trong tệp đã lưu. |
| Presentation mode shortcut | Ctrl+Shift+P | Trống = không có phím tắt. Esc luôn thoát chế độ trình chiếu. |
| Text size in presentation mode | 125 % | Chữ lớn hơn đọc dễ hơn trên điện thoại. 100 % là cỡ bình thường. |
| Stamp captures with the brand | On | Thêm một dải mỏng với ảnh của host, handle và credit của bạn bên dưới ảnh chụp màn hình, ảnh bảng điều khiển và bản ghi của host đó. _(theo từng tài khoản)_ |
| Brand colour | #7C6CFF | Một màu dạng #RRGGBB. Dùng trên thẻ và dấu đóng. _(theo từng tài khoản)_ |
| Second brand colour | #22D3EE | Một màu dạng #RRGGBB. _(theo từng tài khoản)_ |
| Editor's credit | auto | Ví dụ: Edit by @yourname. Hiện nhỏ trên thẻ và dấu đóng. _(theo từng tài khoản)_ |
| Hashtags for captions | #tiktoklive #live | Được thêm vào mọi chú thích soạn sẵn. _(theo từng tài khoản)_ |

## TikTok account

| Setting | Default | Notes |
|---|---|---|
| Use my sign-in for checks | Off | Cho phép việc kiểm tra và tải xuống thấy những gì tài khoản của bạn thấy. Off là an toàn nhất: TikTok có thể hạn chế các tài khoản bị công cụ sử dụng. |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | Để trống nếu VPN của bạn bao phủ toàn bộ máy tính. Chỉ điền nếu bạn dùng một ứng dụng proxy. _(khởi động lại)_ |
| Browser impersonation | Chrome | Ứng dụng giả làm trình duyệt nào khi nói chuyện với TikTok. Chrome hoạt động tốt nhất. |
| Pause checks while offline | On | Nếu không kết nối được TikTok (ví dụ VPN đang tắt), tạm dừng kiểm tra thay vì để lỗi chồng chất. |
| Offline retry | 20 s | Khi đang ngoại tuyến, tần suất thử xem đã kết nối lại được TikTok chưa. |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | Thư mục chính chứa dữ liệu của ứng dụng. Để trống để dùng vị trí Windows tiêu chuẩn. _(khởi động lại)_ |
| Downloads folder | auto | Nơi các bài đăng và story đã lưu được đặt. Để trống để giữ chúng trong thư mục dữ liệu. _(khởi động lại)_ |
| Recordings folder | auto | Nơi các live đã ghi được đặt. Chọn một ổ lớn nếu bạn ghi nhiều. _(khởi động lại)_ |
| Chat logs folder | auto | Nơi các chat live đã lưu được đặt. _(khởi động lại)_ |
| Keep logs for | 14 days | Các tệp nhật ký cũ bị xóa sau chừng này ngày. |
| Keep cache for | 30 days | Các tệp tạm (ảnh, bản xem trước) được xóa sau chừng này ngày. |
| Keep activity for | 365 days | Các mục trong Activity cũ hơn mức này sẽ bị xóa. |
| Clean up automatically | Off | Tự áp dụng các quy tắc bên dưới vài lần mỗi ngày. Off: không có gì bên dưới bị xóa cho đến khi bạn tự dọn dẹp. |
| Keep recordings for | 0 days | Các bản ghi cũ hơn mức này đi vào Thùng rác. 0 là giữ mãi mãi. |
| Most space for recordings | 0 GB | Khi các bản ghi chiếm nhiều dung lượng hơn mức này, bản cũ nhất sẽ đi trước. 0 nghĩa là không giới hạn. |
| Keep saved posts for | 0 days | Các bài đăng và story đã lưu cũ hơn mức này đi vào Thùng rác. 0 là giữ mãi mãi. |
| Keep chat and gifts of lives for | 0 days | Các live cũ hơn mất chat và quà, nên chúng rời khỏi Replay, Search và Insights. 0 là giữ mãi mãi. |
| Keep clips for | 0 days | Các clip và reel nổi bật cũ hơn mức này đi vào Thùng rác. 0 là giữ mãi mãi. |
| Keep exports for | 0 days | Các tệp đã xuất cũ hơn mức này đi vào Thùng rác. 0 là giữ mãi mãi. |
| Keep screenshots and app recordings for | 0 days | Ảnh chụp màn hình, bản ghi ứng dụng và thẻ cũ hơn mức này đi vào Thùng rác. 0 là giữ mãi mãi. |
| Keep follower history for | 0 days | Các điểm biểu đồ người theo dõi cũ hơn mức này bị xóa. 0 là giữ toàn bộ lịch sử. |
| Keep post view samples for | 0 days | Các số đo lượt xem bài đăng cũ hơn mức này bị xóa. 0 là giữ tất cả. |
| Keep "no longer listed" followers for | 0 days | Những người đã rời khỏi danh sách người theo dõi bị quên sau chừng này thời gian. 0 là giữ mãi mãi. |
| Keep remembered viewers for | 0 days | Những người xem không xuất hiện trong live nào trong chừng này thời gian sẽ bị quên. 0 là giữ mãi mãi. |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | On | Kiểm tra phiên bản TT HostKit mới hơn mỗi ngày một lần. |
| Install app updates automatically | Off | Tự cài các phiên bản mới. Off: bạn được hỏi trước. Nó không bao giờ cập nhật giữa lúc đang ghi. |
| Include pre-releases | Off | Cũng đề xuất các phiên bản thử nghiệm trước khi hoàn thiện. Để tắt để ổn định. |
| Auto-update tools | On | Giữ các công cụ tải xuống luôn mới. TikTok thay đổi thường xuyên, nên điều này giúp mọi thứ hoạt động. |
| Check every | 24 h | Tần suất kiểm tra cập nhật. |
| Update yt-dlp | On | Giữ trình tải video luôn được cập nhật. |
| Update gallery-dl | On | Giữ trình tải ảnh luôn được cập nhật. |
| Update TikTokLive | Within 7.x only | Giữ công cụ chat live luôn được cập nhật. 'Within 7.x' tránh các thay đổi lớn có thể làm hỏng tính năng. |
