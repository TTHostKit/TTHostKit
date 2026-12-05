# 設定參考

每項設定都在 **Settings** 頁面上，變更時自動儲存。本頁由 `tthostkit/settings_schema.py` 產生。

標示 **每個帳號** 的設定可在 **Accounts → Overrides** 下為單一帳號覆寫。標示 **重新啟動** 表示變更需重新啟動應用程式後才生效。

## General

| Setting | 預設值 | 說明 |
|---|---|---|
| Language | auto | 應用程式的語言。旁邊的 English 按鈕隨時可切回英文。 |
| Theme | Dark | 深色或淺色配色。'Follow Windows' 會與你的 Windows 設定一致。 |
| Sidebar | Pinned open | Pinned 讓選單保持展開。Auto-hide 會縮成圖示，滑鼠指到時再展開。 |
| Sidebar side | Follow the language | 將選單放在左側或右側。'Follow the language' 在阿拉伯文和烏爾都文時放右側，其他語言放左側。 |
| Back and Forward bar | On | 在右上角顯示你從哪裡來，以及 Back 和 Forward。Alt+Left、Alt+Right 和滑鼠側邊按鍵也可用。 |
| Start with Windows | On | 登入 Windows 時自動開啟 TT HostKit，讓你不會錯過任何直播。 |
| Start minimised to tray | On | 隨 Windows 啟動時，安靜地待在系統匣，不開啟視窗。 |
| Close button hides to tray | Off | 開啟：按 X 會把視窗收到系統匣圖示並繼續監看。關閉：按 X 會完全關閉應用程式。 |
| Ask before quitting | Off | 結束前先問「確定嗎？」，避免你不小心停止監看。 |
| Log level | Info | Logs 頁面記錄的詳細程度。除非要回報問題，否則維持 Info。 |
| Browse | On | 在選單中顯示 Browse。如果你從不在應用程式內瀏覽 TikTok，可關閉；不會刪除任何內容。 |
| Analytics | On | 在選單中顯示 Analytics。如果你只錄製直播，可關閉；不會刪除任何內容。 |
| Search | On | 在選單中顯示 Search。如果你從不搜尋聊天和人物，可關閉；不會刪除任何內容。 |
| Activity | On | 在選單中顯示 Activity。如果你不看事件清單，可關閉；事件仍會保留。 |
| Recordings | On | 在選單中顯示 Recordings。如果你不錄製直播，可關閉；已儲存的檔案會保留。 |
| Live co-pilot | On | 在 Analytics 和直播檢視器中顯示 Co-pilot 按鈕。如果你從不自己開直播，可關閉；不會刪除任何內容。 |

## Monitoring

| Setting | 預設值 | 說明 |
|---|---|---|
| Profile check interval | 900 s | 多久檢查一次每個人的個人檔案，看新粉絲、名稱、簡介和頭像有沒有變動。_(每個帳號)_ |
| Posts check interval | 1200 s | 多久查看一次有沒有新影片和相片貼文。_(每個帳號)_ |
| Stories check interval | 1800 s | 多久查看一次有沒有新限時動態。限時動態 24 小時後消失，所以每 30 分鐘就夠了。_(每個帳號)_ |
| Follower / following list interval | 86400 s | 多久重新讀取一次粉絲和追蹤清單。這些清單很大，所以一天一次比較合理。_(每個帳號)_ |
| Live check interval | 60 s | 多久檢查一次某人是否開播。越短提醒越快，但流量越多。_(每個帳號)_ |
| Check more often near usual live times | On | 在帳號平常開播的時段前後，檢查頻率加倍（不會低於 30 秒）。_(每個帳號)_ |
| Jitter | 20 % | 在每次檢查時間上加一點隨機變化，讓應用程式不那麼像機器人。 |
| Stagger between accounts | 8 s | 應用程式啟動時錯開第一輪檢查，而不是同時檢查所有人。 |
| Concurrent requests | 3 | 同時可進行幾項檢查。數字越低，對你的網路越溫和。 |
| Request timeout | 30 s | 等待 TikTok 回應多久，逾時就放棄該次檢查。 |
| Backoff base | 60 s | 檢查失敗後，等待這麼久再重試。每次失敗，等待時間加倍。 |
| Backoff ceiling | 600 s | 持續失敗時，兩次重試之間最長的等待時間。 |
| Alert after consecutive failures | 5 | 帳號連續失敗這麼多次檢查時通知你。 |
| Follower milestone step | 1000 | 粉絲數超過整數關卡時提醒，例如每 1,000。設為 0 即關閉。_(每個帳號)_ |
| Minimum gap between history points | 600 s | 沒有變動時，多久在粉絲圖表上存一個點。有變動時一定會儲存。 |

## Live

| Setting | 預設值 | 說明 |
|---|---|---|
| Auto-connect to live chat | On | 有人開播時，靜靜加入聊天室（無需登入），記錄留言、禮物和來賓。_(每個帳號)_ |
| Auto-open live viewer | Off | 有人一開播，就自動開啟直播檢視器視窗。_(每個帳號)_ |
| Auto-record lives | Off | 自動把每場直播錄成你電腦上的影片檔。_(每個帳號)_ |
| Viewer starts muted | On | 直播檢視器開啟時沒有聲音。點喇叭即可取消靜音。 |
| Viewer volume | 60 % | 直播檢視器的起始音量。 |
| Stream quality | Best available | 觀看和錄製的影片畫質。較低的畫質用較少的網路和磁碟空間。 |
| Save chat logs | On | 保留每場直播的聊天、禮物和來賓副本，方便你日後閱讀。_(每個帳號)_ |
| Log viewer joins | Off | 同時記錄每位進入直播的人。有助於發現人物，但記錄會大很多。 |
| Chat lines kept in viewer | 2000 | 檢視器在畫面上保留多少則聊天訊息。較舊的會捲出去。 |
| Reconnect attempts | 5 | 對方仍在直播時如果連線中斷，嘗試重新連線這麼多次。 |
| End-of-live grace | 90 s | 連線中斷後，等待這麼久才判定直播真的結束。 |
| Chat keywords to alert on | auto | 在直播聊天中要留意的字詞或名字，以逗號分隔。有人說到時你會收到提醒。_(每個帳號)_ |
| Keyword alert cooldown | 120 s | 關鍵字提醒後，同一場直播中同一個詞在這段時間內不再提醒。 |
| ffmpeg | auto | 錄製直播用的免費工具。留空的話，應用程式會自己找到它。 |
| Recordings to keep per account | 0 recordings | 每個帳號只保留最新的幾份錄影；較舊的會移到資源回收筒。0 表示全部保留。_(每個帳號)_ |
| Make recordings smaller | Off: keep as recorded | 直播結束後，重新編碼錄影以減少佔用的空間。會用掉電腦處理器一段時間。_(每個帳號)_ |
| Custom: quality number | 29 | 用於 Custom。18 幾乎等同原始錄影，40 則非常小且偏模糊。26 到 32 適合大多數直播。_(每個帳號)_ |
| Custom: picture size | Keep the size | 用於 Custom。把畫面本身縮小，最能節省空間。_(每個帳號)_ |
| Encode with | H.265: smallest | H.265 產生最小的檔案。H.264 檔案較大，但任何裝置都能播放，包括舊手機和剪輯軟體。 |
| Recording format | MP4 (remux after) | 錄影的檔案類型。MP4 到處都能播放。TS 是原始檔，電腦當機時最安全。 |
| Maximum recording length | 6.0 h | 錄影達到這個時間就停止，避免被遺忘的直播塞滿你的磁碟。_(每個帳號)_ |
| Stop recording below free space | 5.0 GB | 磁碟接近這麼滿時停止錄影。 |
| Warn when free space is below | 10.0 GB | 錄影碟的可用空間低於這個值時，Recording 狀態會發出警告，早於錄影必須停止的時候。 |

## Guests & audience

| Setting | 預設值 | 說明 |
|---|---|---|
| Detect guests in watched rooms | On | 在多來賓直播中，於畫面上顯示誰加入了主播。_(每個帳號)_ |
| Alert on every guest | Off | 每位來賓都提醒。關閉：只有你關注的人以來賓身分加入時才提醒。 |
| Resolve guest names | On | 將來賓與聊天中或先前直播中見過的人對應起來，補上名字。 |
| Audience spotting | On | 在直播聊天中留意你在意的人，他們出現時通知你。 |
| Spot watched accounts in audiences | On | 你 Accounts 清單中的帳號出現在別人的直播中時，也會發現。 |
| Extra people to spot | auto | 要在直播中留意的其他 @username，以逗號分隔。你不需要關注他們。 |
| Spot alert cooldown per person/room | 1800 s | 發現某人後，同一場直播中等待這麼久才會再次提醒。 |

## Followers & following

| Setting | 預設值 | 說明 |
|---|---|---|
| Cache follower and following lists | On | 保留每個帳號的粉絲和追蹤對象副本，讓你能搜尋並查看變動。_(每個帳號)_ |
| Cache followers | On | 包含追蹤他們的人的清單。_(每個帳號)_ |
| Cache following | On | 包含他們所追蹤的人的清單。_(每個帳號)_ |
| Most people kept per list | 20000 | 一份清單讀取到這麼多人就停止。超大清單要花很久，也需要很多請求。_(每個帳號)_ |
| Pause between pages | 1.5 s | 清單每一頁之間的短暫停頓，避免對 TikTok 請求太快。 |

## Insights & clips

| Setting | 預設值 | 說明 |
|---|---|---|
| Value of one diamond | 0.005 | 一顆禮物鑽石大約的收入，用於收入估算。實際撥款會有出入。_(每個帳號)_ |
| Currency symbol | $ | 顯示在收入估算旁的貨幣符號。_(每個帳號)_ |
| Clip lead-in | 15 s | 製作剪輯時，精彩時刻之前要保留多少影片。 |
| Clip lead-out | 20 s | 製作剪輯時，精彩時刻之後要保留多少影片。 |
| Clip export | Instant, lossless | Instant 速度快且保留完整畫質，但可能提早一秒開始。Frame-accurate 很精確但較慢。 |
| Chat subtitle display time | 4.0 s | 匯出的聊天字幕中，每則聊天訊息在畫面上停留多久。 |
| Gone quiet after | 3 lives | 頂級支持者連續錯過你這麼多場直播後，會被標為「gone quiet」。 |
| Follower attribution window | 172800 s | 新增或流失的粉絲，會歸因於此時間內最近的一場直播或貼文。 |
| Highlight reel length | 60 s | 自動精華集錦大約的長度。 |
| Captions on reel moments | On | 在集錦的每個時刻上顯示簡短字幕，例如 'Gift burst'。 |
| Vertical reel (9:16) | On | 讓集錦成為直式（9:16），適合 TikTok、Reels 和 Shorts。關閉則保持錄影原本的比例。 |

## Goals & reports

| Setting | 預設值 | 說明 |
|---|---|---|
| Monthly diamond goal | 0 | Analytics 會顯示你相對於它的進度。0 = 無目標。每個帳號可以有自己的目標。_(每個帳號)_ |
| Monthly follower goal | 0 | 一個月內要新增的粉絲數。0 = 無目標。每個帳號可以有自己的目標。_(每個帳號)_ |
| Make a monthly report | On | 每月初，為每位有開播的主播儲存上個月的一頁報告。 |
| Tell me about unusual lives | On | 直播結束後通知：破紀錄、頂級送禮者隔一陣子回來，或遠低於你平常水準的直播。 |
| Raise the live goal when it is reached | Off | 每次達成目標後，co-pilot 的目標會按下面的幅度調高。_(每個帳號)_ |
| Raise it by | 25 % | 下一個目標調高多少。_(每個帳號)_ |
| Never raise it past | 0 | 0 = 無上限。_(每個帳號)_ |
| Show take-home money | Off | 在估計價值旁，加上扣除平台分成和經紀公司費用後你實際保留的金額。_(每個帳號)_ |
| Platform's share | 0.0 % | 平台留下的鑽石價值比例。如果你的鑽石價值已經是你實際收到的金額，就設為 0。_(每個帳號)_ |
| Agency's fee | 0.0 % | 從扣除平台分成後剩下的金額中收取。_(每個帳號)_ |
| Show the forecast | On | 在 Analytics → Overview 上，依你計畫的時數估算鑽石數。 |
| Hours I plan to go live | 10.0 h | 預測以這麼多小時計算。_(每個帳號)_ |
| Base it on my last | 12 lives | 估算使用最近幾場直播。 |
| Ideal length: lives needed | 2 lives | 至少有這麼多場直播持續到某個時段，才會評估該時段。 |
| Ideal length: tailing off means | 40 % | 速率持續低於你最佳時段的這個比例時，就算是減弱了。 |
| Hosts side by side: measures | auto | 留空表示全部。可選：lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows。 |
| Rival to compare with | auto | 本應用程式正在關注的另一位主播的 @username。留空 = 與你共有最多觀眾的受關注主播。_(每個帳號)_ |
| Posts: a live counts as following if within | 24 h | 貼文與下一場直播開始之間相隔的小時數。 |
| Posts: compare with my last | 10 lives | 你的平常水準是之前這麼多場直播的中間速率。 |
| Posts: a gap needs at least | 2 posts | 發文與開播之間的間隔，至少要有這麼多則貼文，才會被稱為最佳。 |
| Posts: your usual needs at least | 5 posts | 同樣貼文時間點上至少還有這麼多則其他貼文有數據，才會說一則貼文高於或低於你的平常水準。 |
| Posts: a best day or hour needs at least | 3 posts | 某一天或某一小時至少有這麼多則貼文，才會被稱為最佳發文時間。 |
| Posts: taking off means | 3.0 times usual | 近期貼文的觀看數達到該帳號同一時間點平常水準的這麼多倍時，就算是爆紅。數字越低，提醒越頻繁。_(每個帳號)_ |
| Best times: diamonds per viewer hour | On | 在 Best times 熱度圖上加入這項指標。 |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | 複製到剪貼簿，由你自己傳送。可使用 {name}、{username}、{host} 和 {days}。_(每個帳號)_ |

## Live helpers

| Setting | 預設值 | 說明 |
|---|---|---|
| Warn when the room is emptying | On | 觀眾或聊天快速下降時，co-pilot 會警告。 |
| Warn at a fall of | 30 % | 觀眾或聊天下降多少算是一次下滑。 |
| Measured over | 120 s | 衡量下降的時間範圍。 |
| Then stay quiet for | 300 s | 讓同一次低潮不會一再警告。 |
| Watch | Viewers and chat | 要監看觀眾人數、聊天速率，還是兩者。 |
| Tell me when a top supporter arrives | On | 下面分類中的人加入你的直播時，在 co-pilot 上顯示。 |
| Which supporters | Whale, Regular | 來自 Analytics → Gifters 的分類：Whale、Regular、New、Lapsed、One-time、Occasional。 |
| Sound | No sound | 頂級支持者到來時，在這台電腦上播放的聲音。 |
| Show the battle gap | On | 在對戰進度條下方：差距、雙方各自的得分速度，以及你要追平需要多少。 |
| Highlight the last | 30 s | 對戰的最後幾秒會被突顯。 |
| Scoring rate measured over | 30 s | 對戰進度條下方的得分速率，以這麼長的時間取平均。 |
| Hide repeated messages | On | 重複太多次的訊息，不會出現在 co-pilot 的清單中。 |
| Repeated at least | 3 times | 同一則訊息要出現幾次才會被隱藏。 |
| Within | 60 s | 重複必須在這段時間內發生。 |
| My warn words | auto | 你自己的清單。留言包含其中一個詞時，co-pilot 會標記。它不代表 TikTok 的規則。 |
| Moderator view | Off | 不含金額數字的 co-pilot，給在直播間協助的人使用。 |
| Panels to show | alerts, questions, returning, first, goal | 可選：alerts, questions, returning, first, goal。 |
| Digest after every live | On | 直播結束時儲存：精彩時刻、最大的流失、新的頂級送禮者，以及幾項建議。 |
| Top moments to list | 5 | 摘要列出該場直播最精彩的幾個時刻。 |
| Drop-offs to list | 3 | 摘要列出觀眾減少最多的幾次。 |
| A drop-off is a fall of | 20 % | 觀眾從一分鐘到下一分鐘減少這個比例。 |
| Top gifters to check for new faces | 5 | 摘要會在這麼多位頂級送禮者中，指出新面孔。 |
| Overlays for OBS | Off | 只在這台電腦上提供五個瀏覽器來源頁面：目標進度條、送禮者排行榜、最近禮物、投票結果和抽獎得主。_(重新啟動)_ |
| Port | 8765 | 頁面位於這台電腦上的 http://127.0.0.1:<port>/。_(重新啟動)_ |
| Leaderboard rows | 5 | 排行榜疊加層顯示幾位送禮者。 |
| Recent gifts shown | 6 | 最近禮物疊加層顯示幾份最新的禮物。 |
| Gift-tier triggers | Off | 禮物達到某個等級時，在 Triggers/events.jsonl 和疊加層伺服器寫入一行，供其他工具使用。 |
| Tiers (diamonds) | 100, 1000, 5000 | 一份禮物會觸發它所達到的最高等級。 |
| Remind me before a planned live | 15 min | 在你的每週計畫中的時段前這麼久發出提醒（co-pilot → Before you go live）。0 = 不提醒。 |
| Speak alerts during a live | Off | co-pilot 為直播開啟時，電腦會朗讀下面選定的事件。不會向直播本身傳送任何內容。 |
| Mute voice alerts for now | Off | 不改變你的選擇，直接靜音語音和聲音。co-pilot 上的喇叭按鈕作用相同。 |
| A gift arrives | Say it | 收到達到或超過下面大小的禮物時：朗讀送禮者和禮物名稱，或播放一個短音。 |
| Only gifts worth at least | 100 diamonds | 較小的禮物保持安靜，這樣一連串玫瑰就不會蓋過你說話。 |
| A top supporter arrives | Say it | 你選定分類中的人（上面的 Supporter arrives）加入時：「Maya is here」，或一個短音。 |
| A new follower | Nothing | 直播期間有人追蹤時。預設關閉：直播熱鬧時會講太多話。 |
| A question in chat | Nothing | 留言以問號結尾時，會被朗讀出來。預設關閉。 |
| Voice volume | 80 % | 語音的音量。聲音使用你系統的音量。 |
| Voice speed | 0 | 0 是語音的正常速度。越低越慢，越高越快。 |
| Voice | auto | 已安裝語音的名稱。留空 = 你系統的預設值。可從 co-pilot 的 Voice alerts 清單中選擇。 |
| Pause between lines | 1.5 s | 每句朗讀之後留下的靜默，讓提醒不會混在一起。 |
| Lines that may wait | 5 | 等待中的句子超過這個數量時，最舊的會被丟棄，所以禮物狂潮不會讓它講上好幾分鐘。 |

## Live co-pilot

| Setting | 預設值 | 說明 |
|---|---|---|
| Goal | Diamonds | 直播期間，co-pilot 視窗中的進度條計算什麼。 |
| Goal target | 1000 | 你想在一場直播中達到的數字。0 會隱藏目標進度條。 |
| Question stays open for | 180 s | 未回答的問題在掉出清單前，在 co-pilot 上停留多久。 |
| Window opacity | 92 % | co-pilot 視窗的透明程度，讓你可以把它放在其他應用程式上方。 |
| Text size | 13 px | co-pilot 視窗中文字的大小。 |
| Open when my account goes live | Off | 下面的帳號開播時，自動開啟 co-pilot。 |
| My account | auto | 你自己的 @username。co-pilot 會把這個帳號視為主播。 |

## Weekly digest

| Setting | 預設值 | 說明 |
|---|---|---|
| Make a weekly digest | On | 每週一次，製作一頁摘要，包含成長、最佳直播、頂級支持者和最佳時段。 |
| Day | Monday | 每週摘要在星期幾製作。 |
| Time | 09:00 | 每週摘要在一天中的幾點製作。 |
| Send headline to phone | On | 如果手機提醒已開啟，也會把重點數字傳到你的手機。 |
| Open the digest when it is ready | Off | 摘要一製作好，就在瀏覽器中開啟摘要頁面。 |

## Posts

| Setting | 預設值 | 說明 |
|---|---|---|
| Track posts | On | 留意新影片和相片貼文。_(每個帳號)_ |
| Auto-download new posts | On | 新貼文一出現，就儲存到你的電腦。_(每個帳號)_ |
| Download existing posts at first check | Off | 也儲存你新增帳號時已經存在的貼文。_(每個帳號)_ |
| Track stories | On | 留意新限時動態。_(每個帳號)_ |
| Auto-download stories | On | 在限時動態 24 小時後消失之前，把它們儲存到你的電腦。_(每個帳號)_ |
| Posts examined per check | 30 | 每次檢查查看多少則最新貼文。除非有人貼文很頻繁，否則 30 就足夠。 |
| yt-dlp format | bv*+ba/b | 進階：下載工具選擇哪種影片畫質。除非你確定需要更改，否則保持原樣。 |
| gallery-dl fallback for photo posts | On | 當第一個工具無法下載相片輪播時，改用第二個下載工具。 |
| Download timeout | 600 s | 單一下載超過這個時間就放棄。 |
| Download sub-folder | {handle} | 下載內容如何分到資料夾，例如每個帳號一個資料夾。 |
| Latest posts shown for an account | 12 posts | 帳號的 Overview 一開始顯示多少則貼文。按更多會再增加相同數量。每個帳號可以有自己的設定。_(每個帳號)_ |
| Track post performance | On | 記錄每則近期貼文隨時間的觀看數和按讚數，讓你看出它成長得多快。_(每個帳號)_ |
| Sample views and likes every | 3600 s | 多久記錄一次觀看數和按讚數。它們在一般的貼文檢查時讀取。_(每個帳號)_ |
| Track each post for | 14 days | 比這更舊的貼文不再取樣。 |

## Notifications

| Setting | 預設值 | 說明 |
|---|---|---|
| Alerts on | On | 關閉：沒有彈出通知，也沒有手機提醒。每個帳號可以單獨關閉；它的活動仍會被記錄。_(每個帳號)_ |
| Windows toasts | On | 在這台電腦上顯示彈出通知。 |
| Toast sound | On | 每則彈出通知都播放聲音。 |
| Which sound | Windows default | 提醒播放的聲音。每個帳號可以有自己的聲音，讓你不用看就知道是誰。_(每個帳號)_ |
| My own sound file | auto | 選擇 'My own sound file' 時要播放的 .wav 檔。每個帳號可以有自己的檔案。_(每個帳號)_ |
| ntfy push to phone | Off | 用免費的 ntfy 應用程式把提醒傳到你的手機。掃描上方的 QR 碼即可設定。 |
| ntfy server | https://ntfy.sh | 要使用的 ntfy 服務。除非你自己架設，否則維持 ntfy.sh。 |
| ntfy topic | auto | 手機提醒用的私人頻道名稱。知道它的人都能讀到這些提醒，所以請保密。 |
| ntfy access token | auto | 只有在你自己架設了有密碼保護的 ntfy 伺服器時才需要。 |
| Attach cover/avatar images | On | 在手機提醒中加入個人頭像或影片封面。 |
| Discord alerts for a team | Off | 把 Events 下勾選的提醒傳到 Discord 頻道。該頻道中的每個人都能讀到。 |
| Discord webhook link | auto | 貼上頻道設定中的 webhook 連結（Integrations, Webhooks）。請保密：任何人都能用它在那裡發文。 |
| Telegram alerts for a team | Off | 透過你自己的機器人，把 Events 下勾選的提醒傳到 Telegram 聊天。該聊天中的每個人都能讀到。 |
| Telegram bot token | auto | BotFather 給你的機器人權杖。請保密：任何人都能用它以機器人的身分傳送訊息。 |
| Telegram chat ID | auto | 機器人發文所在聊天或群組的編號（群組的以 - 開頭），或公開的 @channelname。 |
| Do not disturb | Off | 讓所有提醒靜音。所有內容仍會記錄在 Activity。 |
| Quiet hours | Off | 開啟勿擾時段，例如整夜。 |
| Quiet from | 23:00 | 勿擾時段開始的時間。 |
| Quiet until | 07:30 | 勿擾時段結束的時間。 |
| During quiet hours | Deliver silently | 勿擾時段內的處理方式：提醒靜音送達、被扣下，或只有直播能通過。 |
| Toast 'Mute' button duration | 60 min | 彈出通知上的 Mute 按鈕讓提醒靜音多久。 |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| Setting | 預設值 | 說明 |
|---|---|---|
| Phone app | Off | 向你以掃碼配對的手機，提供手機尺寸的 TT HostKit。只限你自己的 Wi-Fi；預設關閉。 |
| Let the phone make changes | On | 開啟：配對的手機可以暫停、檢查、錄影和新增帳號。關閉：它只能查看。它永遠不能刪除。 |
| Port | 8787 | 手機 App 使用的連接埠。Windows 可能會問一次是否允許它在私人網路上使用：請選是。 |
| Pairing key | auto | 配對碼內的秘密。你 Wi-Fi 上任何拿到它的人都能開啟手機 App，所以請保密。 |
| Show notes about viewers in the phone app | Off | 開啟：關於觀眾的備註會顯示給所有已配對的人。關閉：只在這台電腦上。 |
| View-only people may write notes | Off | 開啟：僅檢視的人也可以寫觀眾備註和交接備註。他們仍然不能更改其他任何內容。 |

## Capture

| Setting | 預設值 | 說明 |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | 在應用程式的每個視窗都有效。留空 = 沒有快速鍵。 |
| Copy each screenshot to the clipboard | On | 隨時可貼到聊天或編輯器中。 |
| Screenshots folder | auto | 留空 = <data>/Screenshots。其中每個帳號一個資料夾。 |
| Record shortcut | Ctrl+Shift+R | 開始和停止錄製最前面的視窗。留空 = 沒有快速鍵。 |
| Record sound | On | 電腦正在播放的聲音（你聽到的直播或重播）會錄進錄影中。 |
| Recording shape | As the window | 固定的形狀會把視窗放進該畫框內。 |
| Save the last | 30 s | 'Save the last seconds' 快速鍵會從正在進行的錄影中剪下直播的多少秒。 |
| Save the last seconds shortcut | Ctrl+Shift+L | 留空 = 沒有快速鍵。 |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | 分享卡和動態卡片的形狀。 |
| Show the TikTok safe-zone guide | Off | 在簡報模式和卡片預覽中，標出 TikTok 自己的按鈕和說明文字的位置。絕不會出現在儲存的檔案中。 |
| Presentation mode shortcut | Ctrl+Shift+P | 留空 = 沒有快速鍵。Esc 永遠可以離開簡報模式。 |
| Text size in presentation mode | 125 % | 較大的文字在手機上較容易閱讀。100 % 是正常大小。 |
| Stamp captures with the brand | On | 在該主播的螢幕截圖、面板圖片和錄影下方加上一條細條，內含主播的頭像、帳號名稱和你的署名。_(每個帳號)_ |
| Brand colour | #7C6CFF | 以 #RRGGBB 表示的顏色。用於卡片和標記。_(每個帳號)_ |
| Second brand colour | #22D3EE | 以 #RRGGBB 表示的顏色。_(每個帳號)_ |
| Editor's credit | auto | 例如：Edit by @yourname。以小字顯示在卡片和標記上。_(每個帳號)_ |
| Hashtags for captions | #tiktoklive #live | 加到每一則草擬的說明文字中。_(每個帳號)_ |

## TikTok account

| Setting | 預設值 | 說明 |
|---|---|---|
| Use my sign-in for checks | Off | 讓檢查和下載能看到你的帳號所能看到的內容。關閉最安全：TikTok 可能會限制被工具使用的帳號。 |

## Network

| Setting | 預設值 | 說明 |
|---|---|---|
| Proxy | auto | 如果你的 VPN 涵蓋整台電腦，請留空。只有在你使用代理應用程式時才填寫。_(重新啟動)_ |
| Browser impersonation | Chrome | 應用程式與 TikTok 溝通時，假裝成哪個瀏覽器。Chrome 效果最好。 |
| Pause checks while offline | On | 如果連不上 TikTok（例如 VPN 關閉），就暫停檢查，而不是累積一堆錯誤。 |
| Offline retry | 20 s | 離線期間，多久測試一次是否又能連上 TikTok。 |

## Storage

| Setting | 預設值 | 說明 |
|---|---|---|
| Data folder | auto | 應用程式資料的主要資料夾。留空則使用標準的 Windows 位置。_(重新啟動)_ |
| Downloads folder | auto | 儲存貼文和限時動態的位置。留空則保留在資料資料夾內。_(重新啟動)_ |
| Recordings folder | auto | 錄製的直播存放的位置。如果你錄很多，請選容量大的磁碟。_(重新啟動)_ |
| Chat logs folder | auto | 儲存的直播聊天存放的位置。_(重新啟動)_ |
| Keep logs for | 14 days | 舊的記錄檔在這麼多天後刪除。 |
| Keep cache for | 30 days | 暫存檔（圖片、預覽）在這麼多天後清除。 |
| Keep activity for | 365 days | Activity 中比這更舊的項目會被移除。 |
| Clean up automatically | Off | 每天自動套用下面的規則幾次。關閉：在你手動清理之前，下面的內容都不會被移除。 |
| Keep recordings for | 0 days | 比這更舊的錄影會移到資源回收筒。0 表示永久保留。 |
| Most space for recordings | 0 GB | 錄影佔用的空間超過這個值時，最舊的先移除。0 表示沒有上限。 |
| Keep saved posts for | 0 days | 比這更舊的已儲存貼文和限時動態會移到資源回收筒。0 表示永久保留。 |
| Keep chat and gifts of lives for | 0 days | 較舊的直播會失去它們的聊天和禮物，因此會從 Replay、Search 和 Insights 中消失。0 表示永久保留。 |
| Keep clips for | 0 days | 比這更舊的剪輯和精華集錦會移到資源回收筒。0 表示永久保留。 |
| Keep exports for | 0 days | 比這更舊的匯出檔案會移到資源回收筒。0 表示永久保留。 |
| Keep screenshots and app recordings for | 0 days | 比這更舊的螢幕截圖、應用程式錄影和卡片會移到資源回收筒。0 表示永久保留。 |
| Keep follower history for | 0 days | 比這更舊的粉絲圖表點會被移除。0 表示保留整份歷史。 |
| Keep post view samples for | 0 days | 比這更舊的貼文觀看數讀數會被移除。0 表示全部保留。 |
| Keep "no longer listed" followers for | 0 days | 離開粉絲清單的人，在這麼久之後就會被遺忘。0 表示永久保留。 |
| Keep remembered viewers for | 0 days | 這麼久沒有在直播中出現的觀眾會被遺忘。0 表示永久保留。 |

## Updates

| Setting | 預設值 | 說明 |
|---|---|---|
| Check GitHub for app updates | On | 每天檢查一次 TT HostKit 有沒有較新的版本。 |
| Install app updates automatically | Off | 自動安裝新版本。關閉：會先詢問你。它絕不會在錄影途中更新。 |
| Include pre-releases | Off | 也提供尚未完成的測試版本。為了穩定，請保持關閉。 |
| Auto-update tools | On | 讓下載工具保持最新。TikTok 常常變動，所以這樣能維持正常運作。 |
| Check every | 24 h | 多久檢查一次更新。 |
| Update yt-dlp | On | 讓影片下載工具保持最新。 |
| Update gallery-dl | On | 讓相片下載工具保持最新。 |
| Update TikTokLive | Within 7.x only | 讓直播聊天工具保持最新。'Within 7.x' 可避免可能破壞功能的大幅變動。 |
