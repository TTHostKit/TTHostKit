# 设置参考

每项设置都在 **Settings** 页面中，更改后立即保存。本页由 `tthostkit/settings_schema.py` 生成。

**按账号** 的设置可以在 **Accounts → Overrides** 下为单个账号单独覆盖。**重启** 表示更改在重启应用后生效。

## General

| Setting | Default | 说明 |
|---|---|---|
| Language | auto | 应用的语言。旁边的 English 按钮始终可以切回英文。 |
| Theme | Dark | 深色或浅色。'Follow Windows' 与你的 Windows 设置一致。 |
| Sidebar | Pinned open | Pinned 让菜单保持展开。Auto-hide 把它收成图标，鼠标指过去时再展开。 |
| Sidebar side | Follow the language | 把菜单放在左侧或右侧。'Follow the language' 在阿拉伯语和乌尔都语下放在右侧，其他语言放在左侧。 |
| Back and Forward bar | On | 显示你从哪里来，右上角有 Back 和 Forward。Alt+Left、Alt+Right 和鼠标侧键同样有效。 |
| Start with Windows | On | 你登录 Windows 时自动打开 TT HostKit，这样不会错过任何直播。 |
| Start minimised to tray | On | 随 Windows 启动时，安静地待在托盘里，不打开窗口。 |
| Close button hides to tray | Off | 开启：点 X 把窗口隐藏到托盘图标，并继续关注。关闭：点 X 完全关闭应用。 |
| Ask before quitting | Off | 退出前询问 'Are you sure?'，避免你不小心停止关注。 |
| Log level | Info | Logs 页面记录多少细节。除非要报告问题，否则保持 Info。 |
| Browse | On | 在菜单中显示 Browse。如果你从不在应用里看 TikTok，可以关闭；不会删除任何内容。 |
| Analytics | On | 在菜单中显示 Analytics。如果你只录制直播，可以关闭；不会删除任何内容。 |
| Search | On | 在菜单中显示 Search。如果你从不搜索聊天和人，可以关闭；不会删除任何内容。 |
| Activity | On | 在菜单中显示 Activity。如果你不看事件列表，可以关闭；事件仍会保留。 |
| Recordings | On | 在菜单中显示 Recordings。如果你不录制直播，可以关闭；已保存的文件会保留。 |
| Live co-pilot | On | 在 Analytics 和直播查看器中显示 Co-pilot 按钮。如果你从不自己开播，可以关闭；不会删除任何内容。 |

## Monitoring

| Setting | Default | 说明 |
|---|---|---|
| Profile check interval | 900 s | 多久检查一次每个人的主页，看有没有新粉丝，以及名字、简介和头像的变化。_(按账号)_ |
| Posts check interval | 1200 s | 多久查找一次新视频和图片作品。_(按账号)_ |
| Stories check interval | 1800 s | 多久查找一次新快拍。快拍 24 小时后消失，所以每 30 分钟一次就足够。_(按账号)_ |
| Follower / following list interval | 86400 s | 多久重新读取一次粉丝和关注列表。这些列表很大，所以一天一次比较合适。_(按账号)_ |
| Live check interval | 60 s | 多久检查一次某人是否开播。间隔越短，提醒越快，但流量越多。_(按账号)_ |
| Check more often near usual live times | On | 在某账号通常开播的时段前后，检查频率加倍（但间隔不会短于 30 秒）。_(按账号)_ |
| Jitter | 20 % | 给每次检查的时间加一点随机性，让应用的行为不那么像机器人。 |
| Stagger between accounts | 8 s | 应用启动时把第一轮检查错开，而不是一次检查所有人。 |
| Concurrent requests | 3 | 同时最多可以运行多少个检查。数值越低，对你的网络越温和。 |
| Request timeout | 30 s | 等待 TikTok 回应多久，超时就放弃这次检查。 |
| Backoff base | 60 s | 检查失败后，等待这么久再重试。每失败一次，等待时间翻倍。 |
| Backoff ceiling | 600 s | 持续失败时，应用两次重试之间等待的最长时间。 |
| Alert after consecutive failures | 5 | 当一个账号连续失败这么多次检查时通知你。 |
| Follower milestone step | 1000 | 粉丝数越过整数关口时提醒，例如每 1,000 一次。设为 0 则关闭。_(按账号)_ |
| Minimum gap between history points | 600 s | 数据没有变化时，粉丝图表多久保存一个点。有变化时总会保存。 |

## Live

| Setting | Default | 说明 |
|---|---|---|
| Auto-connect to live chat | On | 有人开播时，悄悄加入聊天（无需登录），记录评论、礼物和嘉宾。_(按账号)_ |
| Auto-open live viewer | Off | 有人一开播，就自动打开直播查看器窗口。_(按账号)_ |
| Auto-record lives | Off | 自动把每场直播录成视频文件保存在你的电脑上。_(按账号)_ |
| Viewer starts muted | On | 直播查看器打开时没有声音。点击喇叭即可取消静音。 |
| Viewer volume | 60 % | 直播查看器的起始音量。 |
| Stream quality | Best available | 观看和录制的视频画质。较低的画质占用更少的网络和磁盘空间。 |
| Save chat logs | On | 保存每场直播的聊天、礼物和嘉宾，方便你之后阅读。_(按账号)_ |
| Log viewer joins | Off | 同时记录每个进入直播的人。便于发现某些人，但会让日志大很多。 |
| Chat lines kept in viewer | 2000 | 查看器在屏幕上保留多少条聊天消息。更早的会滚出去。 |
| Reconnect attempts | 5 | 如果对方仍在直播而连接断开，尝试重新连接这么多次。 |
| End-of-live grace | 90 s | 连接断开后，再等这么久才判定直播真的结束了。 |
| Chat keywords to alert on | auto | 在直播聊天中监听的词或名字，用逗号分隔。有人说到时你会收到提醒。_(按账号)_ |
| Keyword alert cooldown | 120 s | 一次关键词提醒之后，同一场直播里在这么长时间内不再为同一个词提醒。 |
| ffmpeg | auto | 录制直播的免费工具。留空，应用会自己找到它。 |
| Recordings to keep per account | 0 recordings | 每个账号只保留最新的这些录制；更早的进入回收站。0 表示全部保留。_(按账号)_ |
| Make recordings smaller | Off: keep as recorded | 直播结束后重新编码录制文件，让它占用更少空间。会让电脑的处理器忙一阵子。_(按账号)_ |
| Custom: quality number | 29 | 用于 Custom。18 几乎与原录制一样，40 非常小且画面发软。大多数直播适合 26 到 32。_(按账号)_ |
| Custom: picture size | Keep the size | 用于 Custom。缩小画面本身，最能节省空间。_(按账号)_ |
| Encode with | H.265: smallest | H.265 文件最小。H.264 更大，但任何设备都能播放，包括旧手机和剪辑软件。 |
| Recording format | MP4 (remux after) | 录制文件的类型。MP4 到处都能播放。TS 是原始文件，电脑崩溃时最安全。 |
| Maximum recording length | 6.0 h | 录制达到这个时长后停止，免得被遗忘的直播占满磁盘。_(按账号)_ |
| Stop recording below free space | 5.0 GB | 磁盘剩余空间接近这个值时停止录制。 |
| Warn when free space is below | 10.0 GB | 录制所在磁盘的剩余空间低于这个值时，录制状态会发出警告，早于录制不得不停止的时候。 |

## Guests & audience

| Setting | Default | 说明 |
|---|---|---|
| Detect guests in watched rooms | On | 在多嘉宾直播中，显示谁在屏幕上和主播同台。_(按账号)_ |
| Alert on every guest | Off | 每位嘉宾都提醒。关闭：只在你关注的人作为嘉宾加入时提醒。 |
| Resolve guest names | On | 通过与聊天中或以往直播中见过的人匹配，为嘉宾补上名字。 |
| Audience spotting | On | 在直播聊天中留意你关心的人，他们出现时告诉你。 |
| Spot watched accounts in audiences | On | 你的 Accounts 列表中的账号出现在别人的直播里时，也会被发现。 |
| Extra people to spot | auto | 要在直播中留意的其他 @用户名，用逗号分隔。不需要关注他们。 |
| Spot alert cooldown per person/room | 1800 s | 发现某人之后，在同一场直播中等这么久才会再次为他提醒。 |

## Followers & following

| Setting | Default | 说明 |
|---|---|---|
| Cache follower and following lists | On | 保存每个账号的粉丝和关注对象的副本，方便搜索和查看变化。_(按账号)_ |
| Cache followers | On | 包括关注他们的人的列表。_(按账号)_ |
| Cache following | On | 包括他们关注的人的列表。_(按账号)_ |
| Most people kept per list | 20000 | 一个列表读到这么多人就停止。超大的列表要花很长时间和很多请求。_(按账号)_ |
| Pause between pages | 1.5 s | 列表每一页之间的短暂停顿，免得对 TikTok 请求过快。 |

## Insights & clips

| Setting | Default | 说明 |
|---|---|---|
| Value of one diamond | 0.005 | 一颗礼物钻石大致的收入，用于收入估算。实际结算会有差异。_(按账号)_ |
| Currency symbol | $ | 收入估算旁边显示的货币符号。_(按账号)_ |
| Clip lead-in | 15 s | 制作剪辑时，在精彩时刻之前保留多少秒视频。 |
| Clip lead-out | 20 s | 制作剪辑时，在精彩时刻之后保留多少秒视频。 |
| Clip export | Instant, lossless | Instant 很快且保持完整画质，但可能提前一秒左右开始。Frame-accurate 精确，但较慢。 |
| Chat subtitle display time | 4.0 s | 在导出的聊天字幕中，每条聊天消息停留在屏幕上多久。 |
| Gone quiet after | 3 lives | 一位头部支持者连续错过你这么多场直播后，会被标记为“沉默”。 |
| Follower attribution window | 172800 s | 新增或流失的粉丝，会归因到此时间范围内最近的一场直播或一条作品。 |
| Highlight reel length | 60 s | 自动生成的精彩集锦大约多长。 |
| Captions on reel moments | On | 在集锦的每个时刻上显示一条简短字幕，例如 'Gift burst'。 |
| Vertical reel (9:16) | On | 把集锦做成竖屏（9:16），适合 TikTok、Reels 和 Shorts。关闭则保持录制文件的比例。 |

## Goals & reports

| Setting | Default | 说明 |
|---|---|---|
| Monthly diamond goal | 0 | Analytics 会显示你相对于它的进度。0 = 没有目标。每个账号可以有自己的目标。_(按账号)_ |
| Monthly follower goal | 0 | 一个月内要新增的粉丝数。0 = 没有目标。每个账号可以有自己的目标。_(按账号)_ |
| Make a monthly report | On | 每月初，为每位上个月开过播的主播保存一页上月报告。 |
| Tell me about unusual lives | On | 直播结束后提示：创下纪录、一位头部送礼者隔了一段时间回来，或某场直播远低于你的常规水平。 |
| Raise the live goal when it is reached | Off | 每次达成目标，co-pilot 的目标就按下面的幅度上调。_(按账号)_ |
| Raise it by | 25 % | 下一个目标高出多少。_(按账号)_ |
| Never raise it past | 0 | 0 = 没有上限。_(按账号)_ |
| Show take-home money | Off | 在估算价值旁边，加上扣除平台分成和经纪公司费用后你实际留下的金额。_(按账号)_ |
| Platform's share | 0.0 % | 平台留下的那部分钻石价值。如果你设置的钻石价值已经是你实际收到的金额，就填 0。_(按账号)_ |
| Agency's fee | 0.0 % | 从扣除平台分成后剩下的金额中抽取。_(按账号)_ |
| Show the forecast | On | 在 Analytics → Overview 上，按你计划的时长估算钻石数。 |
| Hours I plan to go live | 10.0 h | 预测按这么多小时计算。_(按账号)_ |
| Base it on my last | 12 lives | 估算使用最近多少场直播。 |
| Ideal length: lives needed | 2 lives | 至少有这么多场直播达到某个时长，才会对直播中的这一段做出评判。 |
| Ideal length: tailing off means | 40 % | 速率持续低于你最佳时段的这个比例，就算作已经减弱。 |
| Hosts side by side: measures | auto | 留空表示全部。可选：lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows。 |
| Rival to compare with | auto | 本应用正在关注的另一位主播的 @用户名。留空 = 与你共享观众最多的那位被关注主播。_(按账号)_ |
| Posts: a live counts as following if within | 24 h | 一条作品与下一场直播开始之间相隔的小时数。 |
| Posts: compare with my last | 10 lives | 你的常规水平，是此前这么多场直播的中间速率。 |
| Posts: a gap needs at least | 2 posts | 发布与开播之间的间隔，至少有这么多条作品，才会被称为最佳。 |
| Posts: your usual needs at least | 5 posts | 同一时间点上至少有这么多条其他作品有读数，一条作品才会被称为高于或低于你的常规水平。 |
| Posts: a best day or hour needs at least | 3 posts | 某一天或某一小时至少有这么多条作品，才会被称为最佳发布时间。 |
| Posts: taking off means | 3.0 times usual | 一条近期作品的播放量达到该账号同一时间点常规水平的这么多倍，就算爆起来了。数值越低，提醒越频繁。_(按账号)_ |
| Best times: diamonds per viewer hour | On | 在 Best times 热力图中加入这项指标。 |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | 复制到剪贴板，由你自己发送。可以使用 {name}、{username}、{host} 和 {days}。_(按账号)_ |

## Live helpers

| Setting | Default | 说明 |
|---|---|---|
| Warn when the room is emptying | On | 观众或聊天快速下降时，co-pilot 会发出警告。 |
| Warn at a fall of | 30 % | 观众或聊天下降多少算作下滑。 |
| Measured over | 120 s | 衡量下降所用的时间段。 |
| Then stay quiet for | 300 s | 这样一次下滑不会反复警告。 |
| Watch | Viewers and chat | 监视观众人数、聊天速率，还是两者都监视。 |
| Tell me when a top supporter arrives | On | 当下面所选分类中的人进入你的直播时，在 co-pilot 上显示。 |
| Which supporters | Whale, Regular | 来自 Analytics → Gifters 的分类：Whale, Regular, New, Lapsed, One-time, Occasional。 |
| Sound | No sound | 头部支持者到来时，在这台电脑上播放的声音。 |
| Show the battle gap | On | 在对战条下方显示：分差、双方各自的得分速度，以及追平所需的分数。 |
| Highlight the last | 30 s | 突出显示对战的最后几秒。 |
| Scoring rate measured over | 30 s | 对战条下方的得分速率，按这么长的时间取平均。 |
| Hide repeated messages | On | 重复过多的消息不会出现在 co-pilot 的列表中。 |
| Repeated at least | 3 times | 同一条消息出现多少次之后才会被隐藏。 |
| Within | 60 s | 重复必须发生在这么长的时间内。 |
| My warn words | auto | 你自己的列表。co-pilot 会标出包含其中某个词的评论。它不代表 TikTok 的规则。 |
| Moderator view | Off | 不显示金额数字的 co-pilot，供在房间里帮忙的人使用。 |
| Panels to show | alerts, questions, returning, first, goal | 可选：alerts, questions, returning, first, goal。 |
| Digest after every live | On | 精彩时刻、观众流失最大的时段、新的头部送礼者和几条建议，在直播结束时保存。 |
| Top moments to list | 5 | 摘要列出这场直播中最精彩的多少个时刻。 |
| Drop-offs to list | 3 | 摘要列出观众人数下降最大的多少次。 |
| A drop-off is a fall of | 20 % | 观众从一分钟到下一分钟减少的比例。 |
| Top gifters to check for new faces | 5 | 摘要会点出这些头部送礼者中的新面孔。 |
| Overlays for OBS | Off | 只在这台电脑上提供五个浏览器源页面：目标进度条、送礼者排行榜、最近礼物、投票结果和抽奖中奖者。_(重启)_ |
| Port | 8765 | 这些页面位于这台电脑上的 http://127.0.0.1:<port>/。_(重启)_ |
| Leaderboard rows | 5 | 排行榜叠加层显示多少位送礼者。 |
| Recent gifts shown | 6 | 最近礼物叠加层显示最新的多少份礼物。 |
| Gift-tier triggers | Off | 当一份礼物达到某个档位时，向 Triggers/events.jsonl 和叠加层服务器写入一行，供其他工具使用。 |
| Tiers (diamonds) | 100, 1000, 5000 | 一份礼物会触发它所达到的最高档位。 |
| Remind me before a planned live | 15 min | 在你每周计划中的某个时段开始前这么久发出提醒（co-pilot → Before you go live）。0 = 不提醒。 |
| Speak alerts during a live | Off | co-pilot 为直播打开期间，电脑会朗读下面所选的事件。不会向直播本身发送任何内容。 |
| Mute voice alerts for now | Off | 在不改变你的选择的情况下，关掉语音和声音。co-pilot 上的喇叭按钮作用相同。 |
| A gift arrives | Say it | 当达到下面大小的礼物到来时发生什么：朗读送礼者和礼物名，或播放一个短促的声音。 |
| Only gifts worth at least | 100 diamonds | 更小的礼物保持安静，这样一连串玫瑰不会盖过你的声音。 |
| A top supporter arrives | Say it | 当你所选分类（上面的 Supporter arrives）中的人进入时：'Maya is here'，或一个短促的声音。 |
| A new follower | Nothing | 直播期间有人关注时。默认关闭：在热闹的直播里会说个不停。 |
| A question in chat | Nothing | 当一条评论以问号结尾时，朗读出来。默认关闭。 |
| Voice volume | 80 % | 语音有多大声。声音使用系统音量。 |
| Voice speed | 0 | 0 是语音的正常速度。越低越慢，越高越快。 |
| Voice | auto | 已安装语音的名称。留空 = 你系统的默认语音。可在 co-pilot 的 Voice alerts 中从列表里选择。 |
| Pause between lines | 1.5 s | 每句朗读后留出的静默时间，让提醒不会连成一片。 |
| Lines that may wait | 5 | 等待的句子超过这个数量时，最旧的会被丢弃，这样礼物暴增时不会连说好几分钟。 |

## Live co-pilot

| Setting | Default | 说明 |
|---|---|---|
| Goal | Diamonds | 直播期间，co-pilot 窗口中的进度条统计什么。 |
| Goal target | 1000 | 你希望在一场直播中达到的数字。0 会隐藏目标进度条。 |
| Question stays open for | 180 s | 一个未回答的问题在 co-pilot 上保留多久才消失。 |
| Window opacity | 92 % | co-pilot 窗口有多透明，这样你可以把它放在其他应用上面。 |
| Text size | 13 px | co-pilot 窗口中文字的大小。 |
| Open when my account goes live | Off | 下面这个账号开播时，自动打开 co-pilot。 |
| My account | auto | 你自己的 @用户名。co-pilot 会把这个账号当作主播。 |

## Weekly digest

| Setting | Default | 说明 |
|---|---|---|
| Make a weekly digest | On | 每周一次，生成一页摘要：增长、最佳直播、头部支持者和最佳时段。 |
| Day | Monday | 在星期几生成每周摘要。 |
| Time | 09:00 | 每周摘要在一天中的什么时间生成。 |
| Send headline to phone | On | 如果开启了手机提醒，也把要点数字发到你的手机。 |
| Open the digest when it is ready | Off | 摘要一生成，就在浏览器中打开摘要页面。 |

## Posts

| Setting | Default | 说明 |
|---|---|---|
| Track posts | On | 关注新视频和图片作品。_(按账号)_ |
| Auto-download new posts | On | 每条新作品一出现，就保存到你的电脑。_(按账号)_ |
| Download existing posts at first check | Off | 同时保存你添加该账号时已经存在的作品。_(按账号)_ |
| Track stories | On | 关注新快拍。_(按账号)_ |
| Auto-download stories | On | 在快拍 24 小时后消失之前，把它们保存到你的电脑。_(按账号)_ |
| Posts examined per check | 30 | 每次检查查看最新的多少条作品。除非有人发得很多，否则 30 就足够。 |
| yt-dlp format | bv*+ba/b | 高级：下载器选择哪种视频画质。除非你知道需要更改，否则保持原样。 |
| gallery-dl fallback for photo posts | On | 图片幻灯片作品在第一个工具无法下载时，使用第二个下载工具。 |
| Download timeout | 600 s | 单个下载超过这个时间就放弃。 |
| Download sub-folder | {handle} | 下载内容如何分到各个文件夹，例如每个账号一个文件夹。 |
| Latest posts shown for an account | 12 posts | 一个账号的 Overview 一开始显示多少条作品。点 More 会再增加同样的数量。每个账号可以有自己的设置。_(按账号)_ |
| Track post performance | On | 记录每条近期作品的播放量和点赞数随时间的变化，让你看到它增长得多快。_(按账号)_ |
| Sample views and likes every | 3600 s | 多久记录一次播放量和点赞数。它们在常规的作品检查中读取。_(按账号)_ |
| Track each post for | 14 days | 超过这个天数的作品不再采样。 |

## Notifications

| Setting | Default | 说明 |
|---|---|---|
| Alerts on | On | 关闭：没有弹窗，也没有手机提醒。每个账号可以单独关闭；它的活动仍会被记录。_(按账号)_ |
| Windows toasts | On | 在这台电脑上显示弹出通知。 |
| Toast sound | On | 每次弹窗时播放声音。 |
| Which sound | Windows default | 提醒播放的声音。每个账号可以有自己的声音，这样不用看就知道是谁。_(按账号)_ |
| My own sound file | auto | 选择 'My own sound file' 时播放的 .wav 文件。每个账号可以有自己的文件。_(按账号)_ |
| ntfy push to phone | Off | 通过免费的 ntfy 应用把提醒发到你的手机。扫描上面的二维码即可设置。 |
| ntfy server | https://ntfy.sh | 使用的 ntfy 服务。除非你自己架设了服务器，否则保持 ntfy.sh。 |
| ntfy topic | auto | 你的手机提醒专用的私密频道名。知道它的人都能读到提醒，所以请保密。 |
| ntfy access token | auto | 只有当你运行自己的、有密码保护的 ntfy 服务器时才需要。 |
| Attach cover/avatar images | On | 在手机提醒中加上头像或视频封面。 |
| Discord alerts for a team | Off | 把在 Events 下勾选的提醒发到一个 Discord 频道。该频道里的所有人都能读到。 |
| Discord webhook link | auto | 粘贴频道设置中的 webhook 链接（Integrations, Webhooks）。请保密：有了它，任何人都能在那里发帖。 |
| Telegram alerts for a team | Off | 通过你自己的机器人，把在 Events 下勾选的提醒发到一个 Telegram 聊天。该聊天里的所有人都能读到。 |
| Telegram bot token | auto | BotFather 给你的机器人的令牌。请保密：有了它，任何人都能以这个机器人的名义发送消息。 |
| Telegram chat ID | auto | 机器人发帖所在的聊天或群组的编号（群组的以 - 开头），或公开的 @频道名。 |
| Do not disturb | Off | 静音所有提醒。所有内容仍会记录在 Activity 中。 |
| Quiet hours | Off | 开启免打扰时段，例如夜间。 |
| Quiet from | 23:00 | 免打扰时段何时开始。 |
| Quiet until | 07:30 | 免打扰时段何时结束。 |
| During quiet hours | Deliver silently | 免打扰时段内如何处理：提醒静默送达、被暂存，或只放行开播提醒。 |
| Toast 'Mute' button duration | 60 min | 弹窗上的 Mute 按钮让提醒静音多久。 |

### 按事件设置通知

| 事件 | Windows 弹窗 | 手机 (ntfy) | ntfy 优先级 |
|---|---|---|---|
| 账号开播 | On | On | 4 |
| 直播结束 | Off | Off | 2 |
| 新作品 | On | On | 3 |
| 一条作品正在爆起来 | On | On | 3 |
| 新快拍 | On | On | 3 |
| 嘉宾加入了被关注的主播 | On | Off | 3 |
| 被关注的账号在别处作为嘉宾出现 | On | On | 4 |
| 在直播观众中发现被关注的人 | On | On | 3 |
| 直播聊天中有人说了关键词 | On | Off | 3 |
| 昵称已更改 | On | On | 3 |
| 简介已更改 | On | Off | 2 |
| 头像已更改 | On | Off | 2 |
| 粉丝里程碑 | On | Off | 2 |
| 录制完成 | On | Off | 2 |
| 作品已下载 | Off | Off | 1 |
| 重复出错 / 账号无法访问 | On | Off | 3 |
| TT HostKit 有可用更新 | On | Off | 2 |
| 每周摘要已就绪 | On | On | 3 |
| 一场纪录直播（钻石或观众数迄今最多） | On | On | 3 |
| 一位头部送礼者隔了一段时间回来 | On | Off | 3 |
| 一场远低于你常规水平的直播 | Off | Off | 2 |
| 月度报告已就绪 | On | Off | 2 |
| 直播后摘要已就绪 | On | Off | 2 |
| 一场直播没有录上，或只录了一部分 | On | On | 4 |
| 计划中的直播即将开始 | On | On | 4 |

## Phone app

| Setting | Default | 说明 |
|---|---|---|
| Phone app | Off | 向你通过扫码配对的手机提供手机尺寸的 TT HostKit。仅限你自己的 Wi-Fi；默认关闭。 |
| Let the phone make changes | On | 开启：已配对的手机可以暂停、检查、录制和添加账号。关闭：它只能查看。它永远不能删除。 |
| Port | 8787 | 手机端使用的端口。Windows 可能会询问一次是否在专用网络上允许它：请选择是。 |
| Pairing key | auto | 配对二维码里的密钥。你 Wi-Fi 里任何拿到它的人都能打开手机端，所以请保密。 |
| Show notes about viewers in the phone app | Off | 开启：关于观众的备注会显示给所有已配对的人。关闭：它们只在这台电脑上。 |
| View-only people may write notes | Off | 开启：仅查看的人也可以写观众备注和交接备注。他们仍然不能更改其他任何内容。 |

## Capture

| Setting | Default | 说明 |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | 在应用的每个窗口中都有效。留空 = 没有快捷键。 |
| Copy each screenshot to the clipboard | On | 可以直接粘贴到聊天或编辑器中。 |
| Screenshots folder | auto | 留空 = <data>/Screenshots。里面每个账号一个文件夹。 |
| Record shortcut | Ctrl+Shift+R | 开始和停止录制最前面的窗口。留空 = 没有快捷键。 |
| Record sound | On | 电脑正在播放的内容（你听到的直播或回放）会录进录制文件。 |
| Recording shape | As the window | 固定的形状会把窗口放进这个画框里。 |
| Save the last | 30 s | 'Save the last seconds' 快捷键从正在进行的录制中截取一场直播的最后多少秒。 |
| Save the last seconds shortcut | Ctrl+Shift+L | 留空 = 没有快捷键。 |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | 分享卡片和动画卡片的形状。 |
| Show the TikTok safe-zone guide | Off | 在演示模式和卡片预览中，标出 TikTok 自带按钮和文案所在的位置。绝不会出现在保存的文件里。 |
| Presentation mode shortcut | Ctrl+Shift+P | 留空 = 没有快捷键。Esc 始终可以退出演示模式。 |
| Text size in presentation mode | 125 % | 更大的文字在手机上更易读。100 % 是正常大小。 |
| Stamp captures with the brand | On | 在该主播的截图、面板图片和录制文件下方，加一条细条，上面有主播的头像、账号名和你的署名。_(按账号)_ |
| Brand colour | #7C6CFF | 格式为 #RRGGBB 的颜色。用于卡片和水印条。_(按账号)_ |
| Second brand colour | #22D3EE | 格式为 #RRGGBB 的颜色。_(按账号)_ |
| Editor's credit | auto | 例如：Edit by @yourname。在卡片和水印条上以小字显示。_(按账号)_ |
| Hashtags for captions | #tiktoklive #live | 添加到每条起草的文案中。_(按账号)_ |

## TikTok account

| Setting | Default | 说明 |
|---|---|---|
| Use my sign-in for checks | Off | 让检查和下载能看到你的账号所能看到的内容。关闭最安全：TikTok 可能会限制被工具使用的账号。 |

## Network

| Setting | Default | 说明 |
|---|---|---|
| Proxy | auto | 如果你的 VPN 覆盖整台电脑，就留空。只有使用代理应用时才填写。_(重启)_ |
| Browser impersonation | Chrome | 应用与 TikTok 通信时假装成哪种浏览器。Chrome 效果最好。 |
| Pause checks while offline | On | 如果无法连接 TikTok（例如 VPN 没开），就暂停检查，而不是堆积错误。 |
| Offline retry | 20 s | 离线期间，多久测试一次 TikTok 是否又能连上。 |

## Storage

| Setting | Default | 说明 |
|---|---|---|
| Data folder | auto | 应用数据的主文件夹。留空则使用标准的 Windows 位置。_(重启)_ |
| Downloads folder | auto | 保存的作品和快拍存放的位置。留空则放在数据文件夹里。_(重启)_ |
| Recordings folder | auto | 录制的直播存放的位置。如果你录制很多，请选一个大容量的磁盘。_(重启)_ |
| Chat logs folder | auto | 保存的直播聊天存放的位置。_(重启)_ |
| Keep logs for | 14 days | 旧日志文件在这么多天后删除。 |
| Keep cache for | 30 days | 临时文件（图片、预览）在这么多天后清除。 |
| Keep activity for | 365 days | Activity 中比这更旧的条目会被移除。 |
| Clean up automatically | Off | 每天自动执行几次下面的规则。关闭：在你手动清理之前，下面的内容都不会被移除。 |
| Keep recordings for | 0 days | 比这更旧的录制会进入回收站。0 表示永久保留。 |
| Most space for recordings | 0 GB | 录制占用的空间超过这个值时，最旧的先被清掉。0 表示没有上限。 |
| Keep saved posts for | 0 days | 比这更旧的已保存作品和快拍会进入回收站。0 表示永久保留。 |
| Keep chat and gifts of lives for | 0 days | 更旧的直播会失去聊天和礼物，因此会从 Replay、Search 和 Insights 中消失。0 表示永久保留。 |
| Keep clips for | 0 days | 比这更旧的剪辑和精彩集锦会进入回收站。0 表示永久保留。 |
| Keep exports for | 0 days | 比这更旧的导出文件会进入回收站。0 表示永久保留。 |
| Keep screenshots and app recordings for | 0 days | 比这更旧的截图、应用录制和卡片会进入回收站。0 表示永久保留。 |
| Keep follower history for | 0 days | 比这更旧的粉丝图表数据点会被移除。0 表示保留全部历史。 |
| Keep post view samples for | 0 days | 比这更旧的作品播放量读数会被移除。0 表示全部保留。 |
| Keep "no longer listed" followers for | 0 days | 离开粉丝列表的人，在这么久之后会被忘掉。0 表示永久保留。 |
| Keep remembered viewers for | 0 days | 在这么久的直播中都没出现过的观众会被忘掉。0 表示永久保留。 |

## Updates

| Setting | Default | 说明 |
|---|---|---|
| Check GitHub for app updates | On | 每天检查一次 TT HostKit 有没有新版本。 |
| Install app updates automatically | Off | 自动安装新版本。关闭：会先询问你。它绝不会在录制过程中更新。 |
| Include pre-releases | Off | 也提供尚未完成的测试版本。为了稳定，请保持关闭。 |
| Auto-update tools | On | 让下载工具保持最新。TikTok 经常变化，所以这样能保证一切正常工作。 |
| Check every | 24 h | 多久检查一次更新。 |
| Update yt-dlp | On | 让视频下载器保持最新。 |
| Update gallery-dl | On | 让图片下载器保持最新。 |
| Update TikTokLive | Within 7.x only | 让直播聊天工具保持最新。'Within 7.x' 可避免可能破坏功能的大改动。 |
