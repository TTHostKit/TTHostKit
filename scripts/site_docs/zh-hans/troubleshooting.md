# 故障排除

## 从这里开始：三项检查能解决大多数问题

1. **看 Logs。** About → **Open logs**（或 Ctrl+Shift+G）会用平实的话说明什么失败了、为什么。文件位于 `<data folder>\Logs`。
2. **看侧边栏底部。** 它会说明应用是在关注、已暂停、离线，还是被 TikTok 限制。
3. **查看版本。** **About** 会显示版本，并有更新按钮。很多故障在最新版本中已经修复。

请按问题发生的位置在下面查找。每一行都说明你看到的现象、原因和该怎么做。

- [安装和启动](#installing-and-starting)
- [语言](#language)
- [连接 TikTok](#connecting-to-tiktok)
- [电脑上的提醒](#alerts-on-the-pc)
- [手机上的提醒](#alerts-on-your-phone)
- [手机端](#the-phone-app)
- [录制](#recording)
- [观看和回放](#watching-and-replay)
- [人、列表和数字](#people-lists-and-numbers)
- [存储](#storage)
- [更新](#updating)
- [在 Mac 上](#on-a-mac)
- [重置设置](#reset-the-settings)
- [报告问题](#report-a-problem)

## 安装和启动

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 一个蓝色的框：**Windows protected your PC** | 安装程序没有用付费证书签名，所以 Windows 像对待小开发者的任何新程序一样发出警告 | 点击 **More info**，再点 **Run anyway**。你也可以先检查文件：见[下载页面](https://tthostkit.github.io/download.html)上的 "Check your download"。 |
| PowerShell 那一行下载了所有内容，之后什么都没有设置 | 旧版本的安装命令在使用 Windows 默认脚本策略的电脑上无法运行它的设置步骤 | 再运行同一行：它现在会以该策略允许的方式启动设置，某一步失败时也会明确说明。 |
| 安装好像卡住了好几分钟 | 第一次安装要下载应用运行所需的组件 | 别管它。它需要联网，通常要几分钟。 |
| 应用无法启动 | 它的文件或组件已损坏 | 再运行一次安装程序；它会修复应用，并保留你的数据和设置。然后查看 `Logs\tthostkit.log`。 |
| 桌面图标没反应，或者有两个 | 你的桌面通过 OneDrive 在多台电脑之间共享，而图标是在另一台电脑上创建的 | 使用名为 **TT HostKit (this PC's name)** 的图标，或开始菜单中的条目。从 2.0.6 版开始，安装程序会为每台电脑单独创建图标。 |
| 应用打开了，但没有显示账号或数据 | 它读取的是另一个数据文件夹 | Settings → Storage → **Data folder**：留空表示默认位置。把它指回存放你数据的文件夹，然后重启。 |
| 我用过的某个页面从菜单里不见了 | 它被 **Show these areas** 隐藏了 | Settings → Essentials → **Show these areas**：把它重新打开。没有任何内容被删除。 |
| 菜单里没有 Logs | 它移到了 About 里 | About → **Open logs**，或 Ctrl+Shift+G。 |
| Ctrl+数字 打开的页面与以前不同 | 数字是跟随菜单的，而菜单增加了 Recordings | Ctrl+1 到 Ctrl+9 依次是 Dashboard、Live、Browse、Accounts、Recordings、Activity、Analytics、Search、Settings；Ctrl+0 是 About。 |
| 窗口关了，但应用还在运行 | 这是 **Close button hides to tray** 这项设置的作用 | 右键点托盘图标 → **Quit**，或在 Settings → General 中把这项设置关掉。 |

## 语言

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 应用的语言我看不懂 | 误选了某种语言，或应用采用了电脑的语言 | 右键点托盘图标 → 带地球图标、以 "· Language" 结尾的那一项 → **English**，它是列表中的第一个。或者打开 Settings → General：第一项设置旁边标着 **English** 的按钮始终用英文书写。应用会立即切换。 |
| 文字显示成空方框 | 电脑没有该文字的字体。Windows 11 为应用的每种语言都有字体；较旧的 Windows 可能没有 | 按上一行的方法切回英文。在 Windows 设置 → Time & language 中添加该语言，可能会安装它的字体；然后再重新选择它。请[报告](#report-a-problem)，并附上语言和你的 Windows 版本。 |
| 有些文字仍是英文 | 聊天、名字和礼物名按 TikTok 发来的原样显示；少数系统按钮（Yes、No、Cancel）和输入的关键词仍是英文；帮助和网站只有英文 | 属于正常情况。如果应用中整句话还是英文，那是缺少翻译：请[报告](#report-a-problem)。见 [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| 某条翻译有误，或读起来别扭 | 译文由机器翻译，尚未经母语者校对 | [报告](#report-a-problem)，或自己更正：见 [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| 更改语言后，某个窗口仍是旧语言 | 单独打开的窗口（回放、co-pilot、直播查看器）会保留它的文字 | 关闭该窗口，再重新打开。 |
| Activity 里一条旧提醒是另一种语言 | 提醒按它生成时的语言存储 | 属于正常情况。新的提醒会使用新语言。 |
| 手机端的语言与电脑不同 | 那部手机上选了某种语言 | 在手机上：More → Language → **Same as the PC**。 |
| 某项设置不认我输入的词 | 在需要输入关键词的设置中，它只认识所显示的英文词 | 输入该设置一行说明中显示的英文词。 |

## 连接 TikTok

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 侧边栏显示 **Offline - TikTok unreachable** | VPN 没开，或者你的网络屏蔽了 TikTok | 连上 VPN，或在 Settings → Network 中设置代理。检查会自动恢复。 |
| 某个账号显示 **Issue** | 用户名有误、账号被删除或被封，或是暂时的屏蔽 | 打开该账号，阅读最近的问题，然后点击 **Check now**。如果用户名变了，请用新名字重新添加该账号。 |
| 每个账号的主页或作品检查都失败 | TikTok 改了它的网站 | About → **Update download tools**，然后重启。如果仍然如此，请[报告](#report-a-problem)。 |
| 侧边栏或某个账号显示 **TikTok is limiting checks** | TikTok 暂时不返回数据，通常是因为你的网络发出的请求太多 | 无需操作：这些检查会休息 15 分钟，之后更久，并自动恢复。休息状态在你重启应用后仍会保留，所以重启不会缩短它。直播、聊天和录制通常仍可正常工作。如果一再发生，请在 Settings → Monitoring 中调大间隔。 |
| 请求过多，或出现机器人验证页面 | 对于账号的数量来说，间隔太短 | 在 Settings → Monitoring 中调大间隔。 |
| **Add account** 提示 "Not a username" | 只接受 @用户名和 tiktok.com/@name 链接 | 粘贴用户名（字母、数字、_ 和 .，2 到 24 个字符）或主页链接。单个视频的链接或分享链接不行。 |
| 某个账号显示它**现在是私密账号** | 它的所有者把它设为私密 | 私密期间什么都读不到。应用会安静地继续检查，如果它重新公开就接着工作。 |

## 电脑上的提醒

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 完全没有弹窗 | Windows 的勿扰或专注模式开着，或这个应用的弹窗被关闭 | Windows 设置 → System → Notifications → **TT HostKit**：On。在应用中，检查 Settings → Notifications，并确认侧边栏底部的 **Quiet** 没有开启。 |
| 某一个账号没有弹窗 | 该账号的提醒是关的 | 打开该账号 → 它的设置 → **Alerts on**。 |
| 弹窗来了但没有声音 | **Toast sound** 是关的，或声音被设为无 | Settings → Notifications → **Toast sound** 和 **Which sound**。 |
| 我自己的声音文件不播放 | 文件被移动了，或者不是 .wav | 在 Settings → Notifications → **My own sound file** 中重新选择。文件丢失时会退回到 Windows 的声音。 |
| 夜里什么都收不到 | 免打扰时段 | Settings → Notifications → **Quiet**。 |
| 语音提醒不出声 | co-pilot 已关闭，语音提醒是关的或被静音，或电脑没有安装语音 | 语音提醒只在 co-pilot 为那场直播打开期间才工作。点击 co-pilot 中的喇叭按钮。没有安装语音时，请选择声音，或在 Windows 的语音设置中添加语音。 |
| Discord 或 Telegram 里什么都没收到 | 该频道是关的，链接或令牌有误，或那条提醒没有勾选 | Settings → Notifications → **Alerts for a team** → **Send a test message**。然后在 Advanced 下 Events 表的 Discord 或 Telegram 列中勾选该提醒。Do not disturb、免打扰时段和账号的 "Alerts on" 也会暂存这些提醒。 |

## 手机上的提醒

完整的指南和设置方法见[在手机上使用 TT HostKit](phone.md#part-1-phone-alerts)。

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 测试消息一直没到 | 手机没有订阅这个频道 | Settings → Notifications：在 ntfy 应用中重新扫描二维码，打开 **ntfy push to phone**，点击 **Send test to phone**。 |
| 测试消息到了，真实提醒没到 | 该事件的手机开关是关的 | Settings → Notifications：为你想要的事件打开手机那一列。 |
| Android 上提醒来得晚 | 手机为了省电让 ntfy 进入休眠 | Android 设置 → 应用 → ntfy → 电池 → **Unrestricted**。 |
| **New topic** 之后提醒停了 | 手机仍在监听旧频道 | 扫描新的二维码。 |

## 手机端

完整的指南和配对方法见[在手机上使用 TT HostKit](phone.md#part-2-the-phone-app)。

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 手机上页面一直加载不出来 | 网络不同、防火墙或 VPN | 与电脑连同一个 Wi-Fi（不是移动数据，也不是访客网络）。在 Windows 防火墙中允许 **Python** 访问 **Private** 网络。如果电脑使用 VPN，打开它的 "allow local network access"。 |
| 出现 **Pair this phone** | 这部手机没有密钥，或密钥被更改了 | 在 Settings → Phone app 中扫描二维码。 |
| 昨天能用，今天不行 | 电脑睡眠了、应用关闭了，或电脑的地址变了 | 唤醒电脑，打开应用，重新扫描二维码。 |
| Settings 提示 **could not start on this port** | 另一个程序占用了这个端口 | Settings → Phone app → **Port**：试试 8788。 |
| 一位协助者看到 **View only** 且没有按钮 | 他们是以仅查看的权限添加的 | Settings → Phone app → People who can connect → 他们名字旁边的 **Full access**。 |
| 手机上不显示关于观众的备注 | 在你共享之前，它们一直留在电脑上 | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**。之后所有已配对的人都能阅读它们。 |
| **Send to phone** 提示 "Not ready to send" | 手机端是关闭的，或没有在运行 | Settings → Phone app：打开它，并把手机配对一次。 |
| 一段录制在手机上无法播放 | 它不是 MP4，或手机无法解码 | Settings → Live → **Recording format** → MP4，对今后的录制生效。这一份请在电脑上播放。 |

## 录制

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 录制无法开始 | 缺少 ffmpeg | 在 PowerShell 中运行 `winget install Gyan.FFmpeg`，或在 Settings → Live 中设置它的路径。在 Mac 上：`brew install ffmpeg`。 |
| 在 Microsoft Store 版本中录制无法开始 | Store 版本自己从不安装 ffmpeg | 在 PowerShell 中运行一次 `winget install Gyan.FFmpeg`，然后重新启动应用。 |
| 直播没有自动录制 | Auto-record 是关的 | Settings → Live → **Auto-record lives**，或在某个账号的设置中只为它打开。Recordings → **Status and missed lives** 会说明哪些账号被录制，以及其他账号为什么没有。 |
| 我不知道某场直播有没有被录制 | 应用保存了一份清单 | Recordings → **Status and missed lives** 列出每一场没有录上或只录了一部分的直播，附上原因，以及应用无法查看的时间段。 |
| 列出了 "May have been missed"，但当时没人开播 | 应用只知道自己有二十分钟或更长时间无法查看 | 无需操作。它告诉你的是应用没在关注的时间，而不是确实发生了直播。 |
| 录制在几个小时后停止 | 达到了最长录制时长 | Settings → Live → **Maximum recording length**。可以按账号设置。 |
| 旧的录制消失了 | 设置了 **Recordings to keep per account**，或者清理规则把它们删了 | Settings → Live：0 表示全部保留。About → Manage data 会显示清理规则。在 Recordings 页面把一段录制标为 **Keep for ever**，就不会有任何规则删除它。 |
| 没有 **Clip with captions…**，或提示 ffmpeg 做不到 | 该直播没有录制，或这个 ffmpeg 没有字幕滤镜 | 剪辑需要那一段时间的录制。请安装完整版的 ffmpeg：`winget install Gyan.FFmpeg`。 |
| 录制文件非常大 | 它们按 TikTok 发来的原样保存 | Settings → Live → **Make recordings smaller**。应用会在直播结束后压缩每一个。 |
| 一场直播没有录上，Logs 显示来自旧版本的错误 | 已安装的版本过旧 | About → 更新，或运行最新的安装程序。 |

## 观看和回放

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 查看器显示 **Can't play this stream** | 直播流地址过期了，或直播已结束 | 关闭查看器，再重新打开。 |
| 回放有聊天但没有视频 | 那场直播，或其中一部分，没有被录制 | 打开 auto-record，今后就会保留视频。应用加入的每场直播，都会保存聊天、礼物和数字（Settings → Live → **Auto-connect to live chat**）。 |
| 一位嘉宾显示为 **Guest #123456** | TikTok 只用数字标识嘉宾 | 一旦他们发言、点赞或上榜，名字就会补上，此后在每场直播中都是如此。 |
| 对战条显示 **Host 1234**，而不是名字 | 应用是在对战进行中加入的；TikTok 在对战开始时才给出主播的名字 | 下一场对战开始时名字会出现，并在那场直播中被记住。 |
| 旧直播的回放里没有对战或游戏分数 | 1.4.0 版（对战）和 1.5.0 版（多嘉宾积分）之前没有保存分数 | 此后保存的直播有分数。 |
| 第一次打开 Browse 时窗口闪烁 | 旧版本 | 请更新：这个问题在 2.0.3 中已修复。 |

## 人、列表和数字

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 粉丝列表比主页上的数字短 | TikTok 只提供大列表的一部分，大约 10,000 人 | 属于正常情况。应用会保留它拿到的所有人，除非几乎整个列表都返回了，否则不会把任何人标记为已离开。 |
| 列表停在 100 行 | 长列表每次加载 100 条 | 点列表下方的 **Show more**。 |
| 金额数字看起来不对 | 钻石的价值是你可以设置的估算值 | Settings → Insights & clips → **Value of one diamond** 和 **Currency symbol**。每个账号可以有自己的设置。 |
| 某个数据分析视图提示没有可显示的内容 | 所选时间段内没有直播 | 在 Analytics 顶部选择更长的时间段。 |
| 缺少 Analytics 的按钮或标签 | 窗口太窄 | 它们在每一行末尾的 **More**、**More views** 或 **More lenses** 下面。 |
| 一个 TikTok Studio 文件导入的数字不对 | 应用猜错了某一列；TikTok 的列名并不统一 | **Remove imported numbers…**，重新导入，并在预览中自己设置每一列。 |
| 某个面板被挤成一条细缝 | 保存了旧的分隔条位置 | 拖动面板之间的缝隙。从 2.2.0 起，被挤压的面板不会再被记住。 |

## 存储

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 磁盘快满了 | 录制文件越积越多 | About → **Manage data**：删除超过若干天的录制，或限制它们的总大小。另见 **Make recordings smaller** 和 **Recordings to keep per account**。 |
| 我删除了一个账号，但它的文件还在 | 删除时，**Also remove its library** 这个框没有勾选 | 这些文件在数据文件夹的 Recordings、Downloads 和 ChatLogs 下，位于以该账号名命名的文件夹里。请删除这些文件夹，或者重新添加该账号，再勾选该框把它删除。 |
| 一条消息说**数据库已从备份中恢复** | 存放列表（账号、直播、活动）的文件损坏了，例如因为断电或磁盘已满 | 无需操作。最新的每日副本已经放回原处，损坏的文件保留在它旁边。录制和聊天文件是分开的，不受影响；那天副本之后列出的内容会在列表中缺失。 |
| 我想要数据库的一个更早的副本 | 应用每天保留一份，保留一周 | 关闭应用。在数据文件夹中，`Backups` 里每天有一个文件，名字里带日期（`tthostkit-<date>.sqlite3`；2.2 版之前创建的副本以旧名字开头，用法相同）。把你想要的那个复制到数据文件夹中，覆盖 `tthostkit.sqlite3`，然后启动应用。 |
| `Backups` 里有一对以 `-wal` 和 `-shm` 结尾的文件，不是我创建的 | 应用的另一个副本在看到空数据文件夹时启动，把它的附属文件留在了你的数据库旁边 | 无需操作。从 2.2.1 版起，应用会把这类附属文件移入 `Backups`，并且不带它们地打开你的数据库，因为把两者一起打开可能会把它清空。不会删除任何内容，你的数据库自己的附属文件也不会被动。 |
| 数据库叫 `tthostkit.sqlite3`，日志叫 `tthostkit.log`，不是以前的名字 | 2.2 版重命名了它们 | 应用在更新后第一次启动时会重命名旧文件。如果那时文件正在使用，它会在下次启动时再试；这期间不会丢失任何内容。 |
| 我想把所有内容放到另一个驱动器上 | 数据文件夹可以移动 | 关闭应用，移动该文件夹，然后把 Settings → Storage → **Data folder** 设为它的新位置。 |
| 我想把所有内容放到另一台电脑上 | 有一个工具可以做到 | Settings → Storage → **Move to another PC**。它只复制一次，并替换另一台电脑上的列表；不会合并。 |
| 导入另一台电脑的文件后，旧的列表没了 | 导入会替换账号、直播、作品、活动和人员 | 之前的数据库在数据文件夹的 `Backups` 中，名字里带有 "replaced"。关闭应用，把它复制过去覆盖 `tthostkit.sqlite3`，即可恢复。录制和聊天文件没有被动过。 |

## 更新

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| 更新按钮失败 | 下载被中断或与校验和不符，或某个组件无法安装 | 不会丢失任何内容：更新失败时会恢复旧版本。再试一次，或运行最新的安装程序。 |
| "This release is not signed with the project's key; nothing was installed" | 应用会检查每个更新的签名，而这一个没有签名，或签名有误 | 没有安装任何内容，也没有丢失任何内容。稍后再试。如果一直如此，不要手动安装那个版本：请[报告](#report-a-problem)。 |
| 更新后应用回到了旧版本 | 新版本在这台电脑上无法启动，所以应用撤销了更新 | 它在一周内不会自己再安装那个版本。请在 Logs 中查看原因并[报告](#report-a-problem)；About 页面上的 **Install and restart** 会在你选择时再试一次。 |
| 应用仍显示旧版本 | 它还没有重启 | 右键点托盘图标 → **Quit**，然后重新打开应用。 |

## 在 Mac 上

Mac 版是尚未在真实 Mac 上试过的测试版。见 [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| 你看到的 | 原因 | 怎么做 |
|---|---|---|
| "No Mac download for this chip yet" | 那个版本没有 Mac 文件 | 使用最新版本；从 2.0.6 起包含 Mac 文件。 |
| 应用在 Apple 芯片的 Mac 上打不开 | 该构建是为 Intel 准备的，需要 Rosetta | 在终端中：`softwareupdate --install-rosetta` |
| 录制无法开始 | 没有安装 ffmpeg | 在终端中：`brew install ffmpeg`（Homebrew 在 brew.sh）。 |
| 录制应用失败，或画面是黑的 | 这台 Mac 没有被允许录制屏幕 | 系统设置 → Privacy & Security → Screen Recording → 允许 TT HostKit，然后重新启动。 |
| 下载的 .dmg 被拦截 | 它没有签名 | 改用终端里的那一行命令来安装。 |
| 退出演示模式时应用自己关闭了 | 已在 2.2.3 中修复 | 更新到最新版本。这个问题只在自动化的 Mac 检查中出现过。 |

## 重置设置

关闭应用，重命名 `%APPDATA%\TTHostKit\settings.json`（在 Mac 上：`~/Library/Application Support/TTHostKit/settings.json`），然后重新启动应用。你的账号、录制和历史记录不在这个文件里，不会受到影响。

## 报告问题

[提交一个 issue](https://github.com/tthostkit/tthostkit/issues/new/choose)，并包含：

1. 应用版本，来自 **About**；
2. Windows 还是 Mac，以及它的版本；
3. 你做了什么、你期望什么，以及实际发生了什么；
4. `Logs\tthostkit.log` 的最后 50 行。请删除任何你不想公开的用户名。
