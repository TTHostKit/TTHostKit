# 常见问题：我该怎么做…？

简短的回答，按你想做的事分组。每条都会告诉你该点哪里。

有三件事几乎在所有地方都适用，值得先学会：

1. **箭头和三个点**位于每一行的末端：箭头用来打开这一行，三个点打开它的菜单。右键单击会打开同一个菜单。
2. **Ctrl+K** 输入几个字母，就能跳到任何账号、观众、粉丝、页面或操作。
3. 把鼠标**悬停**在任何按钮或设置上，会显示一行提示。

## 目录

1. [开始设置](#1-getting-set-up)
2. [账号](#2-accounts)
3. [提醒](#3-alerts)
4. [观看直播](#4-watching-a-live)
5. [录制](#5-recording)
6. [PK 和游戏](#6-battles-and-games)
7. [回放过去的直播](#7-replaying-a-past-live)
8. [人物：送礼者、观众和粉丝](#8-people-gifters-viewers-and-followers)
9. [主播数据](#9-numbers-for-hosts)
10. [搜索](#10-searching)
11. [作品和故事](#11-posts-and-stories)
12. [剪辑、集锦和导出](#12-clips-reels-and-exports)
13. [操作导航](#13-getting-around)
14. [存储、清理和隐私](#14-storage-clean-up-and-privacy)
15. [更新](#15-updates)
16. [出了问题怎么办](#16-when-something-is-wrong)
17. [关于本应用](#17-about-the-app)
18. [截取和分享](#18-capturing-and-sharing)
19. [数据分析和报告](#19-analytics-and-reports)
20. [直播助手和主播工具](#20-live-helpers-and-host-tools)
21. [团队协作](#21-working-with-a-team)

---

## 1. 开始设置

### 如何安装？
最简单的方法：下载 [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe)，打开后点击 **Install**。Windows 会显示蓝色警告，因为该文件没有用付费证书签名：点击 **More info**，再点击 **Run anyway**。

或者把下面这行粘贴到 PowerShell 中，然后按回车：

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

它会安装应用，在桌面和开始菜单中放一个图标，并启动应用。参见[开始使用](getting-started.md)。

### 能在 Mac 上使用吗？
可以，但这是**尚未在真实 Mac 上试过的测试版**。它只在 GitHub 的 Mac 机器上构建和测试过，所以请把你的发现反馈给我们。打开**终端**，粘贴下面这一行，然后按回车：

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

它会把 TT HostKit 装进你自己用户的“应用程序”文件夹，Launchpad 和聚焦搜索都能找到。它不要求输入密码，也不会安装其他任何东西。想更新就再运行同一行。要删除它，在这一行末尾加上 ` -s -- --uninstall`；你的录制、数据和设置会保留。

Mac 上的不同之处：

- 它位于屏幕顶部的**菜单栏**，而不是托盘。
- 提醒有标题、文字和声音，但没有按钮和图片，Mac 会把它们列在“Script Editor”名下。第一条提醒可能会请你允许通知。
- 录制需要 **ffmpeg**，它不会自动安装。用 Homebrew：`brew install ffmpeg`。
- 对应用本身的录制只包含直播、回放和作品播放器的声音。
- 第一次录制应用时，Mac 会询问是否允许 TT HostKit 录制屏幕：请在 System Settings → Privacy & Security → Screen Recording 中允许，然后重新开始录制。
- 该版本适用于 Intel Mac。Apple 芯片的 Mac 通过 Rosetta 运行它，Apple 会提示你安装。
- **Start with Windows** 在 Mac 上叫 **Start at login**。

### 我的桌面上有两个“TT HostKit”图标，或者图标点了没反应。为什么？
你的桌面通过 OneDrive 在几台电脑之间共享。在一台电脑上创建的图标指向那台电脑的文件，所以在另一台上点了没反应。从 2.0.6 版起，安装程序不再动另一台电脑的图标，而是给每台电脑各建一个，名为 **TT HostKit (name of the PC)**。请使用带有本机名称的那个，或者开始菜单中的条目，它从不共享。

### 我需要 TikTok 账号吗？
不需要。所有功能都在公开页面上运行，无需登录。登录是可选的；参见[如何登录 TikTok？](#how-do-i-sign-in-to-tiktok)

### 如何让它随 Windows 启动？
Settings → General → **Start with Windows**。**Start minimised to tray** 决定窗口是打开，还是安静地在托盘中启动。Microsoft Store 版也适用。

### 如何在关闭窗口后让它继续运行？
Settings → General → **Close button hides to tray**。关闭该选项后，关闭窗口就会退出应用。要从托盘退出，右键单击托盘图标并选择 **Quit**。

### 如何在深色和浅色之间切换？
点击侧边栏底部的 **Light** 或 **Dark**，或者选择 Settings → General → **Theme**。

### 应用能用我的语言吗？
可以，只要它是这 26 种之一：英语、古吉拉特语、尼泊尔语、阿拉伯语、孟加拉语、简体中文、繁体中文、荷兰语、菲律宾语、法语、德语、印地语、印度尼西亚语、意大利语、日语、韩语、马来语、波兰语、葡萄牙语、俄语、西班牙语、泰语、土耳其语、乌克兰语、乌尔都语和越南语。可以在三个地方选择：

1. 设置向导的第一个界面，也就是应用第一次启动时；
2. Settings → General → **Language**；
3. 右键单击托盘图标 → **Language**。

应用立即切换，无需重启，手机端也会跟着变。阿拉伯语和乌尔都语从右向左排版。日期、数字和复数形式都跟随语言。已经单独打开的窗口，例如回放或副驾驶，要重新打开才会显示新语言。参见用户指南中的[语言](user-guide.md#language)。

### 如何切回英语？
点击语言列表旁标有 **English** 的按钮（Settings → General，或设置向导的第一个界面）。它始终用英文书写，上面有一个地球图标。或者右键单击托盘图标 → **Language** → **English**，也就是第一项。

### 某个翻译有误。怎么改正？
这些翻译由机器完成，尚未经每种语言的母语者校对，欢迎指正。有两种方式：

1. [提交一个 issue](https://github.com/tthostkit/tthostkit/issues)，写明语言、应用中显示的文字、它所在的位置，以及应该怎么写。
2. 自己修改：每种语言是一个文件 `tthostkit/locale/<code>.json`，每条英文文字旁边就是它的译文。改正文字后提交 pull request。[其他语言版本的应用](translating.md#8-translating-a-language)中有步骤和规则，例如要原样保留每个 `{placeholder}`。

### 为什么有些文字仍是英文？
有几样东西是特意保留英文或保持原样的：

1. **聊天、名字、礼物名称和直播标题**按 TikTok 发来的样子显示。应用不翻译别人写的内容，你自己的备注也保持你输入的样子。
2. **系统自带的少数按钮**，例如 Yes、No 和 Cancel，保持英文。
3. **你输入的关键词。** 当设置要求你从所列内容中输入关键词时，关键词就是显示的那个英文词：应用只认这些词。
4. **名称** TT HostKit、TikTok、Discord、Telegram、ntfy 和 ffmpeg，以及文件和文件夹名称。
5. **网站、本帮助和安装程序**只有英文。
6. **旧条目。** 已在 Activity 中的提醒保持写入时的语言。

如果应用本身的整句话是英文，而其余都已翻译，说明那条翻译缺失，或因有错误而被拒用：请[报告它](https://github.com/tthostkit/tthostkit/issues)。

### 如何隐藏或固定侧边栏？
点击侧边栏顶部的图钉。取消固定后，它会缩成图标，鼠标悬停时再滑开。

### 设置太多了。哪些最重要？
打开 Settings → **Essentials**：大多数人需要的二十来项，集中在一页。其余的都在 **Advanced** 下各自的分区里。搜索框会查找每一项设置，并告诉你找到了多少个。

### 如何隐藏我从不使用的部分？
Settings → Essentials → **Show these areas**。关闭 Browse、Analytics、Search、Activity、Recordings 或直播副驾驶，它就从菜单中消失。不会删除任何东西；随时可以重新打开。

### 如何再看一次首次运行的设置向导？
Settings → Essentials → **Run setup again**，位于该页底部。它修改的是与 Settings 页面相同的设置。

### 我只有用 VPN 才能访问 TikTok。需要设置什么吗？
连上 VPN，应用就会使用它。如果你用的是代理，请在 Settings → Network → **Proxy** 中输入。当无法访问 TikTok 时，侧边栏显示 **Offline**，检查会等待而不是失败。

### 如何登录 TikTok？
1. 进入 Settings → **TikTok account**，点击 **Sign in to TikTok**。
2. 在 TikTok 自己的页面上登录，该页面在应用内打开。应用不会看到也不会保存你的密码。
3. 可选：打开 **Use my sign-in for checks**，让下载和检查使用你的登录会话。

要退出登录，在同一位置操作。

---

## 2. 账号

### 如何在所有地方只看一个账号？
在任何页面顶部、返回按钮旁的账号开关中选择它。此后每个页面都只显示该账号，直到你点击开关旁的 **✕** 或选择 **All accounts**。提醒仍会为每个账号发出。参见[一个账号，或全部账号](user-guide.md#one-account-or-all-of-them)。

### 如何添加要关注的账号？
1. 打开 **Accounts**，点击 **Add account**。
2. 粘贴 @用户名 或个人主页链接。可以一次粘贴多个。

只接受用户名和 TikTok 个人主页链接。粘贴时，输入框会告诉你将添加哪些账号，以及哪些部分不是用户名。第一次检查是静默的：已有的作品只做记录，不发提醒。

### 如何让某个账号始终排在每个列表的最前面？
打开它并点击 **Pin**，或右键单击它 → **Pin to the top of every list**。置顶的账号在每个账号列表中排在最前。同样的位置可以 **Unpin**。

### 如何添加我在列表中看到的某个人？
在任何地方右键单击他们（送礼者、粉丝、嘉宾、聊天名字），选择 **Start watching this account**。

### 如何停止关注一个账号？
1. 要暂停它，打开该账号并关闭 **Monitoring**，或右键单击它并选择 **Pause monitoring**。
*2.3.1 版更改（2026 年 12 月 5 日）：垃圾桶现在位于账号的 **More** → **Stop watching and remove…** 下。*

2. 要移除它，打开该账号并点击垃圾桶图标。对话框会统计它已保存的文件；勾选 **Also remove its library**，这些文件会进入回收站。含有标为 Keep for ever 的录制的文件夹会留在原处。

### 如何立即检查一个账号？
打开它并点击 **Check now**，或右键单击它并选择 **Check now**。**F5** 会检查每个账号。

### 如何给某个账号单独的设置？
*2.3.1 版更改（2026 年 12 月 5 日）：**Overrides** 现在位于账号的 **More** 下，此处和下面的回答中都是如此。*

打开该账号并点击 **Overrides**。你可以设置它自己的检查时间、录制、下载和提醒。Settings 页面上标有 **per account** 的设置就是可以单独覆盖的。

### 如何查看账号的粉丝历史？
打开该账号。**Overview** 标签页有粉丝图表；可选择 24 小时、7 天、30 天或全部。

### 为什么账号显示“Issue”？
打开它，阅读按钮下方的那一行。常见原因是用户名有误、账号变成私密或被移除，或者 TikTok 暂时限制了检查。参见[出了问题怎么办](#16-when-something-is-wrong)。

---

## 3. 提醒

### 如何关闭某个账号的提醒？
Accounts → 选择该账号 → **Overrides** → **Notifications** → 把 **Alerts on** 切换到 Custom 并关闭。该账号仍会出现在 Activity 中；只是不再弹窗和发手机提醒。

### 如何给某个账号单独的提醒声音？
Accounts → 选择该账号 → **Overrides** → **Notifications**。把 **Which sound** 切换到 Custom，选择一个 Windows 声音、**My own sound file**（在下方选择一个 .wav）或 **No sound**。顶部的 **Hear its alert** 会播放它。其他所有账号的声音在 Settings → Notifications 中。

### 如何在手机上收到提醒？
1. 从 Play Store 或 App Store 安装免费的 **ntfy** 应用。
2. 在 Settings → **Notifications** 中，用手机扫描二维码并点击 Subscribe。
3. 打开 **ntfy push to phone**，点击 **Send test to phone**。

如果测试没有收到，参见[手机提醒：出了问题怎么办](phone.md#phone-alerts-when-something-is-wrong)。

### 能在手机上使用 TT HostKit 吗？
可以，在你家的 Wi-Fi 上。Settings → **Phone app** → 打开 **Phone app**，然后用手机摄像头对准二维码并打开链接。手机浏览器会显示谁在直播、每场已保存的直播及其录制和聊天、送礼者和数据分析，还可以开始录制。无需安装任何东西，也不会向互联网发送任何内容。分步指南见[在手机上使用 TT HostKit](phone.md#part-2-the-phone-app)。

### 手机端是一个独立的应用吗？能在平板或另一台电脑上打开吗？
它是你电脑上应用的搭档，而不是独立的应用：电脑负责关注和录制，搭档负责显示。它是你的电脑提供的网页，所以你家庭网络中的任何现代浏览器都能打开。平板像手机一样扫描二维码。在另一台电脑上，点击 Settings → Phone app 中的 **Copy link**，把链接发给自己，再在那里打开。参见[在平板或另一台电脑上打开](phone.md#open-it-on-a-tablet-or-another-computer)。

### 如何配对手机？
1. Settings → **Phone app** → 打开 **Phone app**。如果 Windows 防火墙询问，请在 **Private** 网络上允许。
2. 让手机和电脑连上同一个 Wi-Fi。
3. 用手机摄像头对准该页面上的二维码，点击链接。

要放到主屏幕上：在 Chrome 中点击 **⋮** → **Add to Home screen**；在 Safari 中点击 **Share** → **Add to Home Screen**。

### 我的手机打不开手机端。为什么？
几乎总是三种情况之一：手机用的是移动数据或访客 Wi-Fi，而不是电脑所在的 Wi-Fi；Windows 防火墙拦截了它（在 **Private** 网络上允许 **Python**）；或者电脑上的 VPN 把它从你的家庭网络中隐藏了（打开 VPN 的“允许访问本地网络”）。每种情况及其解决办法见[手机端：出了问题怎么办](phone.md#the-phone-app-when-something-is-wrong)。

### 别人能打开我的手机端吗？
只有持有配对密钥，并且只能从你自己的网络。你自己的密钥就在你扫描的二维码里：不要分享它的照片。如果它可能已经泄露，请在 Settings → Phone app 中点击 **New key**：这只会更换你自己的二维码，用它配对的手机要扫描新的，而你添加的人保留各自的链接。要让帮手进来，不要交出你的二维码：[给他们一个单独的链接](#how-do-i-let-a-helper-use-the-phone-app)。手机端永远不能删除任何东西，关闭 **Let the phone make changes** 后它只能查看。

### 如何在手机上回放直播？
在手机端打开 **Replays**，点击标有 **Recorded** 的直播，然后按播放。聊天、礼物和 PK 与视频同步滚动；点击任意一行、精彩时刻或嘉宾可跳到那里。保存为 MP4 的录制可以在手机上播放。

### 如何选择要收到哪些提醒？
Settings → Notifications 中每一种事件各有一行，带有一个 Windows 弹窗开关和一个手机开关。事件有：开播、直播结束、新作品、新故事、嘉宾加入、被关注的账号在别处做嘉宾、在观众中发现被关注的人、聊天中说了某个关键词、昵称、简介或头像变化、粉丝里程碑、录制完成、一场未被录制的直播、作品爆红、计划的直播即将开始、作品已下载、重复出错、应用更新、每周摘要。有些行在该页的 **Advanced** 下。

### 如何暂时静音提醒？
点击侧边栏底部的 **Quiet**，或右键单击托盘图标并选择 **Do not disturb**。检查照常进行；只有提醒停止。

### 如何在直播聊天里有人说了某个词时收到提醒？
Settings → Live → **Chat keywords to alert on**。输入用逗号分隔的词，例如你的名字或“collab”。日语、中文、阿拉伯语或乌尔都语键盘上的逗号和普通逗号一样有效。

### 如何在某个特定的人出现在别人的直播中时收到提醒？
Settings → **Guests & audience** → **Extra people to spot**。输入他们的 @用户名。你已经关注的人会被自动发现。应用能看到发聊天、送礼、点赞、关注、分享或上榜的人；除非 TikTok 报告他们进入，否则它无法按名字看到沉默的观众。

### 如何在有人以嘉宾身份加入直播时收到提醒？
被关注的主播的嘉宾会被自动检测。要接到每一位嘉宾的通知，请打开 Settings → Guests & audience → **Alert on every guest**。

### 如何改变它发现事情的速度？
*更正，2026 年 12 月 5 日：自 2.2.1 版起，默认每分钟检查一次直播，而不是下一行所说的每 2 分钟。*

Settings → **Monitoring**。默认每 2 分钟检查一次直播，每 15 分钟检查一次个人资料，每 20 分钟检查一次作品，每 30 分钟检查一次故事。在很多账号上缩短时间，有被 TikTok 限制的风险。

在某个账号通常开播的时段前后（按它过去四周的直播算，从开播前半小时到开播后一小时），它的直播检查会加倍频繁，但不会比每 30 秒一次更频繁。可以用 Settings → Monitoring → **Check more often near usual live times** 关闭。一次查找直播失败后，15 秒后会重试；反复失败后，最长等待时间是 10 分钟。当完全无法访问 TikTok 时，应用每 20 秒测试一次连接。

**更新到 2.2.1 后，我的间隔变了。** 如果你的设置仍是旧默认值（直播 120 秒，最长等待 3600 秒，连接测试 60 秒），它们会一次性改为新的值。你自己选择的值不会改动，你可以在 Settings → Monitoring 中把旧值设回去。

### 我在 Windows 上没有弹窗。为什么？
检查 Windows Settings → System → Notifications → TT HostKit，并关闭勿扰或专注模式。然后点击 Settings → Notifications 中的 **Test Windows toast**。

---

## 4. 观看直播

### 如何观看直播？
1. 打开 **Live**。正在直播的人在列表顶部。
2. 点击其中一位。视频在左边播放，右边是各个标签页。

当有人正在直播时，Dashboard、提醒和每个右键菜单中也会出现 **Watch** 按钮。

### 视频旁边的标签页是什么？
| 标签页 | 显示内容 |
|---|---|
| Chat | 实时的评论、礼物、关注和加入 |
| Gifts | 每一份礼物，最新的在前 |
| Top gifters | 应用连接后所有送过礼的人，含钻石、礼物和占比 |
| Ranking | TikTok 自己的直播间排行榜 |
| People | 在直播间看到的每个人，以及他们各自做了什么 |
| Guests | 谁和主播一起在屏幕上 |
| Stats | 当前观看、峰值、总观众数、时间、评论、礼物、钻石、送礼者、关注、点赞 |

### 如何查看整场录制直播的礼物榜和完整数据？
打开回放并选择 **Whole live** 标签页。它有最终数据、完整的送礼者排名、送礼如何分布、最大的礼物、礼物类型、PK、游戏和最活跃的聊天者。在 **Top gifters** 标签页中，把 **Up to this moment** 切换到 **Whole live**，查看最终排名。

### 为什么 Top gifters 和 Ranking 不一样？
它们衡量的是不同的东西。**Top gifters** 是应用自己对连接之后看到的礼物钻石的统计。**Ranking** 是 TikTok 的排行榜，用的是 TikTok 的积分，可能包含应用加入之前的送礼。TikTok 只发来当前的前几名；应用会保留它排过名的所有人。

### 能看到所有正在观看的人吗？
没有任何工具能列出每一位沉默的观众。**People** 标签页列出 TikTok 报告的所有人：发聊天、送礼、点赞、关注、分享、加入或上榜的人。可按 Gifters、Chatters、Followed or shared、Likers 或 Only watched 筛选。

### 如何从聊天中查看某个人？
在聊天中点击或右键单击他们的名字。菜单提供他们的个人主页、他们的 Gifter profile、他们的评论和礼物，以及 Start watching。

### 如何标记一个以后要回看的时刻？
在观看窗口中点击 **Mark**，或按 **Ctrl+M**。标记会作为该场直播的精彩时刻显示。

### 如何打开他们的 TikTok 页面？
点击 **Profile**，或观看窗口中的指南针按钮。它会在应用自己的浏览器（**Browse** 页面）中打开。

### 如何让观看窗口在有人开播时自动打开？
Settings → Live → **Auto-open live viewer**。用 Overrides 可以只对一个账号这样做。

---

## 5. 录制

### 如何让录制占用更少空间？
Settings → Live → **Make recordings smaller**。直播结束后，应用会按你选的级别重新编码录制：Light、Balanced、Strong、Smallest，或用你自己的数值的 Custom。这会占用处理器一段时间，而且在较小的文件完整生成之前，绝不会动原录制。要只对一个账号这样做，请在该账号的 Overrides → Live & recording 中设置。

### 如何只保留某个账号最近的几个录制？
Settings → Live → **Recordings to keep per account**。0 表示全部保留。设为 5 时，每次新录制之后，第六新及更早的会进入回收站。每个账号可以在它的 Overrides 中设置自己的数字。

### 如何录制直播？
在观看窗口中点击 **Record**。录制开启时，按钮会清楚地显示。再按一次停止。

### 如何自动录制每场直播？
Settings → Live → **Auto-record lives**。要只录制部分账号，请保持它关闭，并在每个账号的 **Overrides** 中打开。

### 录制保存在哪里？
你的数据文件夹里的 `Recordings\<username>`。在应用中：**Recordings** 页面列出每个账号的每个录制，账号自己的 **Recordings** 标签页列出它自己的录制。About → Locations 显示该文件夹。

### 录制需要什么？
ffmpeg。如果录制无法开始，运行 `winget install Gyan.FFmpeg`，或在 Settings → Live → **ffmpeg** 中设置路径。

Microsoft Store 版从不自己安装 ffmpeg（Store 应用不得下载程序），所以在那个版本上要用上面那一行安装一次。

### 如何防止录制占满我的磁盘？
1. Settings → Live → **Maximum recording length** 和 **Stop recording below free space**。
2. [数据管理](#how-do-i-free-up-space)可以删除超过若干天的录制，或让录制总量保持在某个大小以内。

### 录制时可以重启应用吗？
可以。从托盘退出，或更新后重启，会先完成录制文件。应用重新连接时开始一个新文件，Replay 把两个文件接在同一条时间线上。

### 在哪里看到所有录制？
在菜单中打开 **Recordings**（Ctrl+5）：所有账号的所有录制，最新的在前。可按名称或日期搜索，或选择一个账号。**Play** 会连同聊天和礼物一起打开它。

### 如何知道录制是否正常？
Recordings → **Status and missed lives**。卡片用一句话说明是 **Recording**、**Armed** 还是 **Not armed**，列出哪些账号会自动录制、其他账号为什么不录，并显示录制所在磁盘的剩余空间。

### 如何确保某个录制永远不被删除？
在 **Recordings** 页面选中它并点击 **Keep for ever**（三点菜单中也有，账号的 Recordings 标签页里也有）。无论规则怎么写，任何清理都不会删除它，也不会删除那场直播的聊天和礼物，“Recordings to keep per account”也会跳过它。手动删除它时，会先按名称问你。

### 如何知道某场直播没有被录制？
你会收到一条说明原因的提醒，例如磁盘已满或找不到 ffmpeg，该场直播还会列在 **Recordings → Status and missed lives** 和 Dashboard 上。只录制了一部分的直播也会列出，并说明缺了什么。

### 应用昨晚是关着的。我错过直播了吗？
应用无法知道，所以会如实说明：你录制的账号会在 Recordings → Status and missed lives 下得到一条“可能错过”的备注，写明应用关闭的时间。只有当应用离开了二十分钟或更久才会记录，并且不会发提醒。

### 如何把一个录制放到手机上？
在 Recordings 页面点击该录制的三点 → **Send to phone…**，然后用已与手机端配对、并且在同一 Wi-Fi 上的手机扫描二维码。它会在手机上播放，手机浏览器可以保存它。该二维码中没有密钥，所以未配对的手机会先被要求配对。必须打开手机端。

---

## 6. PK 和游戏

### 如何查看 PK 比分？
打开直播。当主播在 PK 时，视频上方会出现一个比分条，显示双方比分、剩余时间和各方的最大支持者。PK 结束时它会显示结果。

### 团队 PK 呢？
比分条把每个团队当作一方，以其主播命名，下面是团队总分和每位主播自己的得分。有三位或更多主播或团队时，它变成一个排名列表。TikTok 在 PK 开始时才给出主播名字，所以如果你在 PK 中途加入，没有名字的主播会显示为“Host”并带有其 id 的末尾，直到下一场 PK 开始。

### 多嘉宾直播中的榜单是什么？
当屏幕上有好几个人时，TikTok 会给每个人积分。应用在视频上方把它们显示为一个排名榜单：屏幕上的每个人，最好的在前，并标出主播。

### 比分会被保存吗？
会，连同聊天一起保存，从 1.4.0 版（PK）和 1.5.0 版（多嘉宾积分）起。Replay 显示当前播放时刻的比分，过去直播的 **Stats** 标签页列出它的 PK 和游戏。旧版本保存的直播没有保存比分。

---

## 7. 回放过去的直播

### 如何回放过去的直播？
1. 打开 **Live** 并选择账号（离线的账号列在直播中的账号下面）。
2. 选择 **Past lives** 并打开那场直播：点击该行末端的箭头，或双击它。
3. **Replay** 标签页会播放录制，聊天和礼物同步移动。

你也可以在 **Recordings** 页面打开一个录制，或右键单击任何过去的直播并选择 **Replay with chat and gifts**。

### 在 Replay 中我能做什么？
1. 点击任意一行，视频就跳到那里。
2. 使用时间线：紫色是已录制的，黄色标记是最大的礼物，蓝色是嘉宾加入，红色标记 PK 的开始或结束。把鼠标指向标记附近可读到它是什么；点击会跳到它稍前一点。条下方的图例说明各个颜色。
3. 使用与直播相同的标签页。每个标签页显示当前播放时刻的直播状态，所以 Top gifters 和 Ranking 会随着录制播放而逐渐填满。
4. 按类型筛选聊天，或搜索聊天。
5. 最高可调到 4× 速度。**Space** 播放和暂停；**Left** 和 **Right** 前后移动 10 秒。

### 如果那场直播没有被录制呢？
Replay 仍然可用。它按聊天和礼物自己的时钟逐步回放，没有视频。

### 整场直播的礼物榜在哪里？
打开过去的直播，点击 Replay 旁的 **Gifts** 标签页。**Top gifters** 是第一个表格。在 Replay 本身中，**Top gifters** 标签页显示到当前播放时刻为止的排名。

### 如何直接跳到某份礼物、某位嘉宾或某个精彩时刻？
在过去直播的 **Gifts**、**People** 或 **Stats** 标签页中双击它。Replay 会在那个时刻打开。

### 如何查看过去直播的数据？
过去直播的 **Stats** 标签页：直播时长、观众峰值、评论、钻石、预估收入、新粉丝、逐分钟图表、PK、游戏和精彩时刻。

---

## 8. 人物：送礼者、观众和粉丝

### 如何了解某位送礼者的一切？
在任何列表中右键单击他们并选择 **Gifter profile**。它显示：

1. 他们的类别（大额、常客、新人、流失、一次性、偶尔），以及他们的送礼是在上升还是在减弱；
2. 钻石、预估价值、排名和占比、送过礼的直播场次、每场平均和最大的一份礼物；
3. 他们通常在直播的什么时段送礼，以及在 PK 期间或有嘉宾在屏幕上时送了多少；
4. 逐场直播的表格和他们喜爱的礼物。

在顶部选择 **All time**、90、30 或 7 天，或 **One live**；每个数字都会随之变化。

### 如何看出谁是我最大的支持者？
Analytics → Gifters → **Gifters** 列出每位送礼者及其类别和趋势；可按类别筛选或按名字搜索。Gifters → **Supporters** 列出所有送过礼或发过聊天的人。

### 如何看出谁送得更多，谁在流失？
Analytics → Gifters → Gifters 有 **Rising**、**Slipping away** 和 **New gifters** 列表，还有 **Who comes back**：每场直播的首次送礼者中，有多少人又送了。

### 如何找到不再来的支持者？
Analytics → Gifters → Supporters → **Gone quiet** 列出错过了你近期直播的主要支持者。在 Settings → Insights & clips → **Gone quiet after** 中设置多少场。

### 如何为某位观众保存私人备注？
Analytics → Gifters → Supporters → 打开该观众并在备注框中输入。备注保留在你的电脑上，除非你打开 **Show notes about viewers in the phone app**（Settings → Phone app）；打开后，所有与手机端配对的人都能读到。备注框会说明是哪种情况：“Private note (only on this PC)”，或是已配对的人能读到的备注。

### 如何查看某个账号的粉丝和关注？
打开该账号并选择 **Followers** 或 **Following**。列表每次显示 100 人，可点击 **Show more**，**Search** 可搜索整个列表。**No longer listed** 显示已离开的人。

### 如何把粉丝导出到电子表格？
打开账号 → Followers（或 Following）→ **Export CSV**。

### 为什么粉丝列表里的人比个人主页上写的少？
TikTok 只提供大列表的一部分，而且每次提供的部分不同。应用会保留它拿到的所有人。因此，除非几乎整个列表都返回了，否则没有人会被标为“no longer listed”。

### 如何打开某人的 TikTok 个人主页？
右键单击他们并选择 **View profile**（在应用内）或 **Open profile in web browser**。双击粉丝或上榜的观众也一样。

### 如何查看某个人说过或发送过的一切？
右键单击他们并选择 **Find their comments and gifts**。Search 会打开，并在所有已保存的直播中定位到那个人。

---

## 9. 主播数据

这里的一切都是根据应用连接过的直播计算出来的。关注你自己的账号，才能得到你自己的数据。

### 如何看到我的直播整体表现如何？
Analytics → Host → **Scorecard**。它用平白的句子给出要点，八个关键数字及近期与此前的变化，一张可在九种指标之间切换的逐场直播图表，一张列出每场直播的表格，观众忠诚度，以及你的 PK 战绩。

### 如何查看某一场直播的报告？
Analytics → Host → **Broadcasts** → 点击那场直播；它的报告显示在下方。或者从 Live → Past lives 打开。

### 如何看到我收到了哪些礼物？
Analytics → Gifters → **Gifts**：总数和价值、送礼榜、礼物类型、最大的礼物、礼物大小、礼物到来的时间、连击和送礼者类别。

### 如何看出是哪场直播或哪条作品带来了粉丝？
Analytics → Audience → **Followers**。每次增减都记在它之前最近的那场直播或作品名下。粉丝列表大约每天重新读取一次，所以变化只能精确到这个时间范围。

### 如何查看一条作品的表现？
Analytics → **Posts**。Scoreboard 把每条作品与你的常规水平比较，**Post by post** 显示一条作品的曲线。播放量和点赞是随时间采样的，所以曲线从你开始的那天起逐渐积累。

### 如何看出哪些嘉宾有帮助？
Analytics → Audience → **Guests** 把每位嘉宾的上屏时间与同一场直播的其他人比较，并显示你关注的主播之间共有的观众。

### 如何找到我最佳的开播时间？
Analytics → Host → **Best times**：一张按周和小时划分的热力图。一个小时至少要有 10 分钟的直播时间才会计入。

### 如何在我自己的直播中使用副驾驶？
点击 Analytics 中的 **Co-pilot**，或观看窗口中的眼睛按钮。一个小窗口会保持在最上层，显示未回答的问题、回来的支持者、首次发聊天的人和你的目标。回答完一个问题后点击它。在 Settings → **Live co-pilot** 中设置你的目标。

### 如何获得每周摘要？
点击 Analytics 中的 **Weekly digest** 立即生成。它也会在 Settings → **Weekly digest** 中设定的日期和时间生成，标题可以发到你的手机。

---

## 10. 搜索

### 如何在任何已保存的直播中查找评论、礼物或某个人？
打开 **Search**。输入词语，然后缩小范围：

1. 按类型：聊天、礼物、关注、嘉宾或 PK；
2. 按账号和时间段；
3. 按人（**From**）；
4. 按礼物大小（**Gifts from N diamonds**）。

双击一个结果，可回放那个确切的时刻。**Export CSV** 保存结果。

### 如何在我所有的直播中找到最大的礼物？
Search → **Gifts** → 设置 **Gifts from 500 diamonds**（或任何大小）。

### 如何搜索应用注意到的事，而不是说过的话？
打开 **Activity**，使用它的筛选器和搜索框。右键单击一个条目选择 **Replay this moment of the live**。

### 如何快速跳到某个账号或页面？
按 **Ctrl+K** 并输入。它能找到账号、观众、粉丝、页面和操作。

---

## 11. 作品和故事

### 如何自动保存新作品？
默认已开启：Settings → Posts → **Auto-download new posts** 和 **Auto-download stories**。故事会在 24 小时后消失，所以发现的每个故事都会被保存。

### 如何保存在我添加账号之前就已存在的作品？
在添加账号之前，先设置 Settings → Posts → **Download existing posts at first check**。对于已经添加的账号，右键单击任意作品并选择 **Download all not yet saved**。

### 如何保存或打开一条作品？
右键单击它，选择 **Open**、**Save a copy to…**、**Show in folder**、**Download now**、**Open in browser tab** 和 **Copy link**。

### 如何在应用内观看一条作品？
打开 **Browse**，选择账号并点击一个视频。它在右侧面板中播放。

### 已保存的作品在哪里？
你的数据文件夹里的 `Downloads\<username>`，或账号的 **Posts & stories** 标签页。

### 一条作品相比我的常规水平表现如何？
Analytics → Posts → **Scoreboard** 列出每条作品及其播放量、点赞和点赞率，以及它 1 小时、24 小时和 7 天后的播放量，每个都标明高于、低于或正常。你的常规水平是该账号最近 20 条其他作品在同一发布时长时的中间值。参见[作品：记分板、增长和最佳时间](user-guide.md#posts-scoreboard-growth-and-best-time)。

### 为什么一条作品的 1 小时或 24 小时播放量显示为 –？
应用大约每小时记录一次每条近期作品的播放量，并根据该时刻前后的两次读数算出这个数字。如果当时它没有运行，或者你添加账号时作品已经很旧，就没有足够接近的读数，所以显示 –，而不去猜。

### 为什么没有任何标记为高于或低于？
一条作品要与至少 5 条在相同发布时长有读数的其他作品比较。在账号有这么多之前，记分板只显示数字，不给结论。可以在 Settings → Goals & reports → Analytics 中修改这个 5。

### 一条作品还在增长，还是已经结束？
Analytics → Posts → **Growth**。当一条作品最近 24 小时的读数使其播放量增加不到 2% 时，它就算结束了。该视图还会显示已结束的作品用了多长时间达到其播放量的 95%，以及最新每条作品的一条曲线。

### “作品爆红”提醒是什么？
一条发布 1 小时到 3 天的作品，其播放量至少是你的作品在同一发布时长通常播放量的 3 倍。每条作品只通知一次，发到电脑和你的手机。可在 Settings → Notifications → **A post is taking off** 中关闭它，或只对一个账号关闭。在 Settings → Goals & reports → Analytics → **Posts: taking off means** 中修改这个 3。

### 什么时候发布最好？
Analytics → Posts → **Best time to post** 把发布的星期几和小时与 24 小时播放量对比。只有当至少两个星期几或小时各有 3 条作品时，才会指出最佳的日子或小时；在此之前它会显示“not enough posts yet”。它显示的是到目前为止哪些做法效果好，而不是原因。

---

## 12. 剪辑、集锦和导出

### 如何从直播中剪一个片段？
Analytics → Host → Broadcasts → 选择直播 → 点击精彩时刻旁的 **Clip**。该直播必须已被录制。在 Settings → Insights & clips 中设置片头和片尾的长度。

### 带字幕的剪辑会用到我说的话吗？
不会。在回放中，**Clip with captions…** 会把那一段已保存的聊天烧录进视频，最长十分钟。应用没有语音转文字功能。它需要录制和 ffmpeg。

### 如何制作精彩集锦？
Analytics → Host → Broadcasts → 选择直播 → **Highlight reel**。它把最精彩的时刻剪成一条竖屏视频。在 Settings → Insights & clips 中设置它的长度和字幕。

### 能从直播中导出什么？
Analytics → Host → Broadcasts → **Export**：直播报告（HTML）、章节列表、精彩时刻标记（CSV）、DaVinci Resolve 标记（EDL）、作为字幕的聊天（SRT），以及聊天和礼物（CSV）。

### 如何导出一个列表？
右键单击应用中的任何列表或表格，选择 **Export this list (CSV)**。整个列表都会保存，包括“Show more”后面的行。**Copy this list** 把它放进剪贴板，可直接粘贴到电子表格。Top gifters、Ranking、People 和 Whole live 的表格也有 **Export** 按钮。

### 如何导出回放的聊天和礼物？
在 Replay 中，右键单击 Chat 列表或 Gifts 列表 → **Export this list (CSV)**。每一行包含直播内的时间、日期和时间、谁、什么内容和钻石数。Chat 列表导出的是它的筛选和搜索当前显示的内容。

### 导出的文件保存在哪里？
你的数据文件夹里的 `Exports` 文件夹。导出完成时，应用会打开该文件夹。

---

## 13. 操作导航

### 右键单击有什么作用？
| 右键单击 | 你得到 |
|---|---|
| 账号 | 观看、录制、过去的直播、详情、作品、粉丝、洞察、礼物分析、个人主页、复制用户名、立即检查、暂停 |
| 某个人 | 查看个人主页、在网页浏览器中打开、复制用户名、Gifter profile、支持者历史、他们的评论和礼物、开始关注 |
| 过去的直播 | 回放、数据、礼物、人物、独立窗口、导出、显示录制 |
| 录制 | 连同聊天和礼物播放、你的视频播放器、在文件夹中显示、发送到手机、永久保留、删除 |
| Activity 条目 | 回放那个时刻、该直播的礼物和人物、打开作品或文件，以及相关的人和账号 |
| 作品或录制 | 打开、保存、下载、在文件夹中显示 |

### 每一行末端的箭头和三个点是什么？
箭头打开这一行：播放录制、打开直播，或跳到那个时刻。双击和回车键作用相同。三个点打开这一行的菜单，与右键单击打开的菜单相同。单击一次只是选中该行。在 Replay 的聊天和礼物列表中，单击一次会跳到那个时刻。

### 有哪些键盘快捷键？
| 按键 | 作用 |
|---|---|
| Ctrl+K | 跳到任何地方 |
| Ctrl+1 to Ctrl+9 | Dashboard、Live、Browse、Accounts、Recordings、Activity、Analytics、Search、Settings（菜单从上往下） |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs（About 页面上也有一个按钮） |
| F5 | 立即检查每个账号 |
| Ctrl+M | 在直播中标记这个时刻 |
| Space, Left, Right | 在 Replay 中：播放或暂停，后退或前进 10 秒 |
| Ctrl+W | 隐藏窗口 |
| Esc | 关闭 Replay 或个人主页窗口 |

### 托盘菜单里有什么？
右键单击托盘图标可看到：打开应用、谁在直播、最近的作品、立即检查全部、暂停监控、勿扰、打开下载文件夹、设置、语言和退出。

### 列表停在 100 人。怎么看其余的？
点击列表下方的 **Show more**，查看下一批 100 人。

### 如何给列表排序？
点击列标题。再点击一次反向排序，第三次恢复原来的顺序。整个列表都会排序，包括“Show more”后面的行。

### 如何加宽某一列或某个面板？
拖动列标题的边缘；双击它可自动适应。拖动两个面板之间的空隙（列表和它打开的内容）来调整大小；应用会记住你放置的位置。

### 如何看到一个数字背后的内容？
右键单击该行 → **Details**。对于某个人：他们在当前显示的一场或多场直播中的每一份礼物、每条评论和每次关注。对于某种礼物类型：谁送的。对于某个礼物大小区间、某个精彩时刻或某场 PK：其中的一切。在 Details 中双击一行，可播放那个时刻。

---

## 14. 存储、清理和隐私

### 我的文件在哪里？
About → Locations 列出每个文件夹。默认的数据文件夹是 `%LOCALAPPDATA%\TTHostKit\Data`；可在 Settings → Storage 中更改。设置保存在 `%APPDATA%\TTHostKit\settings.json`。

### 如何释放空间？
1. 打开 About → **Manage data**（或按 Ctrl+K 并输入“manage”）。
2. 勾选一类数据，并说明它最多可以保留多久。你也可以限制录制占用的空间。
3. 阅读 **Would be removed**，然后点击 **Clean up now**。

文件会进入回收站。临时文件、日志和数据库条目会被永久删除。正在写入的文件绝不会被动。

### 如何自动清理？
在 **Manage data** 中设置规则，点击 **Save these rules** 并打开 **Automatic clean-up**。在你打开之前它是关闭的，而且它只删除你保存的规则所指定的内容。

### 如何只清理一个账号？
在 Manage data 中，在 **Apply to** 下选择该账号。

### 如何删除已保存的聊天？
打开账号 → **Chat logs**，选择一个或多个并点击 Delete，或者用菜单删除旧的或全部。它们会进入回收站。删除一场直播的聊天，会把它从 Replay、Search 和 Analytics 中移除。

### 一位观众要求我删除他们的数据。怎么做？
1. 在任何列表（聊天、送礼者、支持者、粉丝、嘉宾、搜索结果）中右键单击他们，或点击他们那一行的三个点，选择 **Erase this person's data…**。
2. 阅读应用保存了他们的哪些内容：他们的聊天和礼物，他们在嘉宾列表和排名中的位置，他们的粉丝列表条目，你对他们的备注及其早先版本，他们保存的头像。
3. 点击 **Erase**。

它是被永久删除的，而不是移到回收站。其他人的内容保持原样。如果对话框说某场直播仍在进行，请在那场直播结束后再删除一次：正在进行的直播的聊天不会被动。

**Do not store this person again** 已为你勾选。勾选后，应用会在以后的每场直播、列表和提醒中忽略他们。为了认出他们，它保留的是他们 TikTok ID 的一个打乱的标记，而不是他们的名字。直播进行时他们仍会显示在直播观看窗口中；其中没有任何内容被保存。

### 删除一个人之后，还留下什么？
1. 录制、剪辑、截图和卡片。视频或图片里没法单独去掉一个人；如果文件里出现了他们，请删除该文件。
2. 你导出的文件。对话框会告诉你 `Exports` 中有多少个文件提到了他们。
3. 其他人在聊天中写到他们的内容。
4. 一场直播的总数，例如它的钻石和评论。它们只是普通数字。
5. 任何已经发出的内容：报告、Discord 或 Telegram 提醒、为另一台电脑生成的文件。

`Backups` 中的数据库副本也会被清理：每日的副本，以及你从另一台电脑导入文件时保留的副本（名称中带有“before-import”或“replaced”）。

一个人是按他们的 TikTok ID 找到的，所以显示名相同的其他人绝不会被动。你关注的账号不能这样删除：请改为[移除该账号](#how-do-i-stop-watching-an-account)。

### 如何重新保存一个被删除的人？
右键单击他们（在他们所在直播的观看窗口中），选择 **Store this person's data again…**。已删除的内容不会恢复。

### 每场直播保存了什么？
每条评论、礼物、关注和分享；每个人的点赞；嘉宾变化；PK 和游戏比分；TikTok 的排名；随时间变化的观众数；以及在直播间看到的每个人。除非你打开 Settings → Live → **Log viewer joins**，否则不会保存一个个加入的人。

### 有任何内容离开我的电脑吗？
只有这些：

1. 对 TikTok 的请求；
2. 正在加入的直播的用户名，发给直播聊天库用来打开聊天的签名服务（Euler Stream）；
3. 对 GitHub 的请求，用于检查更新；对 Python package index 的请求，用于应用或其下载工具更新时；
4. 你选择发送到 ntfy 的提醒；
5. 你选择发送到你自己 Discord 频道或 Telegram 聊天的提醒。两者在你设置之前都是关闭的。

没有遥测。手机端由你自己的电脑提供给你自己的网络，不会向互联网发送任何内容。报告、感谢名单或给另一台电脑的文件，只有在你自己发送时才会离开。完整声明见[隐私页面](https://tthostkit.github.io/privacy.html)。

### 如何把所有内容迁移到新电脑？
Settings → Storage → Move to another PC。在旧电脑上生成一个文件，复制过去，在新电脑上导入并重启。它只复制一次；不是同步。

### 导入会与电脑上已有的内容合并吗？
不会。它会替换那里的账号、直播、作品、活动和人物，替换前会在 Backups 中保留旧数据库的一份副本。已经在那里的录制、聊天文件和作品绝不会被删除或覆盖。

### 我迁移的文件里有什么，它私密吗？
数据库、你的设置、被关注账号的头像，以及你勾选的内容：聊天、作品、录制。它是一个没有密码的普通 zip 文件，里面有别人的名字、评论和礼物，以及你对观众的备注。请保密，迁移后删除它。你的手机配对密钥、手机端的设置和可连接的人员名单永远不在其中；提醒密钥只有在你勾选时才会包含。导入文件不会改动那台电脑的手机配对。

---

## 15. 更新

### 如何更新应用？
About → **Check for updates**，然后点击 **Install update**。你的数据和设置会保留。应用也可以自己检查：Settings → Updates。

### 如何知道更新是真的？
应用会替你检查。每个版本的校验和列表都用项目的密钥签名；如果更新的列表没有用它签名，应用会拒绝该更新，然后对照列表检查下载的文件。任何一项检查失败，都不会安装任何东西。这从 2.2.0 版开始：更早的版本只检查校验和。你自己下载的安装程序文件不会被任何东西检查；你可以手动用 `SHA256SUMS.txt` 对比。参见[更新](updating.md)。

### 如何更新下载工具？
About → **Update download tools**。这能解决 TikTok 改版后出现的大多数问题。

### 我是从 Microsoft Store 安装的。它怎么更新？
由 Store 更新，和任何 Store 应用一样。在 Store 版中，应用自己的更新检查以及它对下载工具（yt-dlp、gallery-dl）的更新都已关闭，About 显示 **Updates come from the Microsoft Store**：Store 规则不允许应用下载新代码，Store 应用的文件也不能被更改。新的下载工具随每次 Store 更新到来。

### 能在 Store 版和本网站的版本之间切换吗？
可以。两者把设置、录制和统计保存在相同的文件夹中，所以任何一个都能找到另一个保存的内容。删除 Store 版不会删除它们。Store 版由 Microsoft 签名，所以安装时 Windows 不会显示蓝色警告。

### 如何看到改了什么？
阅读[更新日志](../CHANGELOG.md)或[发布页面](https://github.com/tthostkit/tthostkit/releases)。

---

## 16. 出了问题怎么办

### 如何检查一切是否正常？
About → **Test with TikTok**。它检查每个账号，如果有直播就连接上去，并录制一小段时间。它需要能访问 TikTok。

### 侧边栏显示 Offline。我该怎么办？
无法访问 TikTok。请连上 VPN 或检查你的代理。应用会自动重试，并在 TikTok 响应后继续。

### 它说 TikTok 正在限制检查。这是什么意思？
TikTok 暂时在没有数据的情况下响应，通常是因为你的网络连接发出了太多请求。应用会让这些检查休息，每次休息更久，然后自动再试。直播、聊天和录制通常仍能正常工作。在 Settings → Monitoring 中调高检查时间会有帮助。

### 嘉宾显示为一个数字。为什么？
TikTok 把嘉宾作为用户 id 发来。一旦他们发聊天、点赞或上榜，名字就会补上，并在之后的直播中被记住。

### 在哪里看应用在做什么？
About → **Open logs**，或在任何地方按 **Ctrl+Shift+G**。文件在你的数据文件夹的 `Logs` 中；About 上的 **Open log folder** 会打开它。

### 如何重置我的设置？
关闭应用，重命名 `%APPDATA%\TTHostKit\settings.json`，再启动应用。你的数据不受影响。

### 在哪里报告问题？
[提交一个 issue](https://github.com/tthostkit/tthostkit/issues/new/choose)，附上 About 中的版本、你做了什么、发生了什么，以及日志的最后几行。请删掉你不想公开的任何用户名。更多解决办法见[故障排除](troubleshooting.md)。

---

## 17. 关于本应用

### 它能关注私密账号吗？
不能。私密账号会被报告为私密，关于它的任何内容都无法读取。

### 金额数字是精确的吗？
不是。它把钻石乘以你设置的价值，作为一个估算。TikTok 付给创作者的金额是不同的。

### 这些数据涵盖整场直播吗？
它们涵盖应用在连接期间看到的内容。在它加入之前，或在断开连接期间发生的任何内容都缺失。

### 这与 TikTok 有关联吗？
没有。它是一个独立的工具。请负责任地使用，并尊重创作者的权利和隐私。

---

## 18. 截取和分享

### 如何给应用截图？
在应用的任何窗口中按 **Ctrl+Shift+S**，或点击侧边栏底部的 **Capture** → **Screenshot**。最前面的窗口会保存为 `Screenshots/<account>` 中的一个 PNG，并复制到剪贴板。

### 如何带声音录制应用？
按 **Ctrl+Shift+R**，或 Capture → **Record**。标题栏上会出现一个带计时器和停止按钮的小红标；它不会出现在录制中。再按一次快捷键或停止按钮即可结束。MP4 保存在截图旁边。声音是电脑正在播放的任何声音；用 Capture → **Record sound** 关闭它。

### 如何按 TikTok 的画面比例录制？
Capture → **Recording shape** → 9:16。要让画面铺满，请先打开 **Presentation mode**。

### 什么是演示模式？
Capture → **Presentation mode**，或 **Ctrl+Shift+P**。侧边栏消失，文字变大，窗口变成 9:16，所以录制已经是 TikTok 的形状，在手机上也能看清。**Esc** 退出。

### 如何只截取一个面板？
右键单击任何榜单（Top gifters、图表、成绩单）→ **Save as image** 或 **Record this**。屏幕上的其他内容都不会出现在结果中。

### 如何为我的送礼榜做一张感谢卡片？
Analytics → Host → Broadcasts → 选择直播 → **Export** → **Share card** → **Top gifters card**。图片会被保存，显示预览，并连同一段起草好的文案复制到剪贴板。送礼者会带着他们的头像出现。

### 还有哪些其他卡片？
**Battle result**、**Live recap** 和 **Milestone**（粉丝里程碑，或观众峰值的新纪录）。**Animated card** 制作短视频：排行榜竞赛、钻石数递增和 PK 比分回放。

### 如何一次性拿到发布一条作品所需的一切？
Export → **End-of-live pack**。一个文件夹，里面有回顾卡片、送礼榜卡片、文案，以及在直播被录制时的精彩集锦。

### 如何更改卡片的尺寸？
Settings → Capture → **Card size**：9:16 适用于 TikTok、Reels 和 Shorts，1:1 适用于动态帖子，16:9 适用于 YouTube。

### 如何把我的配色和署名放到所有内容上？
Settings → Capture → **Brand kit**：两种颜色、你作为剪辑师的署名和文案的话题标签。每个账号可以有自己的（Accounts → 该账号 → 它自己的设置）。该主播的截图、面板图片和录制会带有一条细条，上面是主播的头像、账号名和你的署名。

### TikTok 安全区参考线是什么？
它标出 TikTok 自己的按钮和文案在竖屏视频上所在的位置。在 Capture 菜单或卡片预览上打开它。它只是参考，绝不会出现在保存的文件中。这些区域是近似的：TikTok 没有公布确切数字。

### 如何保存直播中刚刚发生的那一刻？
按 **Ctrl+Shift+L**（Capture → **Save the last 30 seconds**）。它把最后 30 秒从正在进行的录制中剪到 `Clips/<account>`。直播必须正在被录制；不在录制时，应用会这样告诉你。长度在 Settings → Capture 中。

### 送礼者的头像从哪里来？
应用在每位送礼者的礼物到来时保存他们的头像。对于 1.9.0 版之前保存的直播，它会尝试使用当时 TikTok 的链接；这些链接几天后就会失效，所以较早的送礼者可能显示为首字母。

---

## 19. 数据分析和报告

### Analytics 页面是怎么布局的？
顶部有六个视角：**Overview**、**Host**、**Posts**、**Gifters**、**Audience** 和 **Reports**，每个下面有自己的视图。每个视图的结构都一样：问题、一两句话的答案、核心数字、一张图表，然后是表格。

### 在 Analytics 中从哪里开始？
选一个视角。它打开时是 **Summary**：该视角的核心答案、一张图表，以及列出的每个视图及其说明。点击 **See more** 或 **Open** 阅读某个视图的全部内容。

### 在小窗口中，Analytics 的一些按钮不见了。它们去哪了？
进入了栏末的 **More**（对比、钻石的价值、Goal），标签页进入标签行末的 **More views**，视角进入 **More lenses**。没有任何东西被移除：把窗口拉宽，它们就回到行中。

### 如何查看某一个时间段，或对比两个时间段？
在视角旁选择时间段（全部时间、最近 7、30 或 90 天、本月、上月、今年，或用 **Custom dates…** 选任意两个日期）。**Compared with the period before** 会加上每个数字与紧邻的前一时间段相比的变化。页面上的每个视图都跟随这两项。

### 如何查看一个账号或所有账号在某个时间段内的送礼？
Analytics → Gifters → **Over time**。在栏上选择时间段。你会得到按日、周或月（**Steps** 改变划分）的钻石、价值、礼物和送礼者，每一步的最大送礼者，以及整个时间段内送过礼的人。**All accounts together** 把每个账号加在一起，底部的两个表格把你添加的每个账号并排放在一起。它统计的是应用在连接每场直播期间看到的礼物。

### 如何设置一颗钻石值多少钱？
点击 Analytics 栏上的钻石价值按钮（在窄窗口中它在 **More** 下）。设置价值和货币符号，可对所有账号，也可只对当前显示的账号。同样的两项也在 Settings → Insights & clips 中。应用里的每个金额数字都使用它们。这是估算：TikTok 的实际付款会有差异。

### 如何设置月度目标？
Analytics → **Goal**。设置本月的钻石和新粉丝。然后 Overview → **Goals** 会显示你的进度、按这个速度本月会到哪里，以及还需要多少场直播。

### 我应该努力挽回谁？
Analytics → Gifters → **Win back**：错过了最近三场或更多直播的常客送礼者，按他们过去送的多少排序。**Lifecycle** 显示送礼者会留多久，以及他们通常什么时候停止。

### 礼物什么时候来，PK 值多少？
Gifters → **Gift timing** 显示直播中最好的时段，以及在 PK 期间或有嘉宾在屏幕上时来了多少。Host → **Battles** 按对手对比 PK 内外每分钟的钻石，并列出只在 PK 时送礼的送礼者。

### 我的观众是在增长还是在流失？
Audience → **Loyalty**：某一周首次见到的人中，之后几周有多少人回来了。**Funnel** 显示有多少观众发聊天、关注和送礼。**New followers** 显示关注的人中有多少回来过。

### 我应该重复什么，直播多长时间合适？
Host → **What to repeat** 按星期几、时段、时长，以及是否有 PK 或嘉宾，给你的直播排名。**Length** 显示每分钟钻石在哪里下滑。

### 人们在聊天里谈论什么？
Host → **Chat topics**：使用最多的词（至少两个人用过）和被问到的问题，以及与前一时间段相比哪些在上升。

### 如何对比几位主播？
Reports → **Hosts side by side**：每位被关注的主播一行，使用相同的指标，各自带有自己的钻石价值。

### 如何生成一份可以发出去的报告？
对一个时间段：Reports → **Make the report** 打开一份针对栏上账号和时间段的一页报告；**Save as PDF** 把它保存为 PDF。每月初也会自动生成月度报告（Settings → Goals & reports）。对于一场直播，参见[如何给主播发送一场直播的报告？](#how-do-i-send-the-host-a-report-of-one-live)

### 关于异常直播的提醒是什么？
直播结束后，如果它创了纪录、远低于你的常规水平，或在一段间隔后让某位主要送礼者回来了，应用会告诉你。在 Settings → Notifications 中选择你要收到哪些。

### 这些数据能追溯到多久以前，漏掉了什么？
它们涵盖该时间段内每场已保存的直播。数字只涵盖应用连接期间看到的内容。Loyalty 和 New followers 需要至少两个不同的周里有直播，才会给出结论。

### 如何感谢在我上一场直播中送过礼的人？
Analytics → Gifters → **Thank-you list**。它列出最新一场直播的主要送礼者、首次送礼者、回来的人和新粉丝，并有三个 **Copy** 按钮：一段用于文案的短文字、一段用于置顶评论的长文字，以及单独的 @账号。Dashboard 的 **Supporters to thank** 也有快速复制。应用不会发布任何东西；由你粘贴。

### 我每个月赚了多少？
Analytics → Reports → **Income by month**：每个月的直播场次、小时数、钻石及其预估价值，如果打开了到手收入，还会列出平台分成和经纪公司费用。可保存为电子表格或可打印的页面。这是根据应用看到的礼物所作的估算，不是 TikTok 的付款；最后一列统计应用只看到一部分的直播场次。

### 能导入我在 TikTok Studio 的数据吗？
可以，通过文件。从 TikTok Studio 的数据分析页面下载 CSV 或 XLSX，然后 Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**。检查预览：应用是在没有 TikTok 文件样本的情况下编写的，所以它会显示每一列，并在保存任何内容前询问每一列是什么。导入的数字会标明为导入的，**Remove imported numbers…** 可以把它们再删除。参见[指南](user-guide.md#numbers-from-tiktok-studio)。

---

## 20. 直播助手和主播工具

### 为什么某个账号的粉丝没有同步，怎么看它在做什么？
打开账号 → Followers。数字下方的那一行说明发生了什么：正在读取（带有转圈、不断增加的计数和进度条）、下次读取何时到期，或它为什么在等待（无法访问 TikTok、TikTok 正在限制列表读取、监控已暂停、列表已关闭或为私密）。列表默认每天重新读取一次；**Sync** 立即读取。任何检查运行时，侧边栏和账号标题都显示同样的内容。

### 如何在直播间人在变少时得到警告？
副驾驶的 **Alerts** 面板会在观众或聊天速率在设定时间内下降超过设定比例时发出警告。Settings → Live helpers → Drop alerts 设置比例、时间、警告后的静默期，以及是监视观众、聊天还是两者。

### 如何知道主要支持者什么时候到了？
当你选择的类别中有人加入或第一次发言时，副驾驶会说一次，还可以带声音。Settings → Live helpers → Supporter arrives。TikTok 不会在大直播间发来每一次加入，所以到来可能改为在他们的第一条评论或第一份礼物时显示。

### PK 条下面的那一行是什么？
差距、双方各自得分的速度，以及你每分钟需要多少才能追平。最后几秒会高亮。Settings → Live helpers → Battles 设置那个窗口的长度。

### 每场直播之后我会得到什么？
一份摘要：精彩时刻、观众下降最大的时刻、你的主要送礼者中的新面孔，以及最多五条建议。它保存在 Exports 中，并显示在 Activity 上。Settings → Live helpers → After a live。

### 如何把目标条、排行榜或最近礼物放进 OBS？
Settings → Live helpers → **Overlays for OBS**，然后重启应用。打开 `http://127.0.0.1:8765/` 查看地址（目标条、排行榜、最近礼物、投票和获胜者），并把其中一个添加为 Browser source。它们只在这台电脑上有效，并使用你的品牌色。

### 如何看到扣除平台和经纪公司之后我实际能留下多少？
Settings → Goals & reports → Take-home：设置平台分成和经纪公司费用。Analytics → Overview 随后会在预估价值旁显示到手收入。

### 直播目标能自己上调吗？
可以。Settings → Goals & reports → “Raise the live goal when it is reached”，设置步长和可选的上限。

### 如何给一位沉默了的支持者发消息？
右键单击他们 → **Copy a message for them**。你自己的模板会被填好并复制；把它粘贴到你想发送的地方。应用不会发送任何东西。

### 作品会带动下一场直播吗，间隔多久最好？
Analytics → Posts → **Posts and lives** 把每条作品之后的直播与你的常规水平对比，并显示发布作品和开播之间哪种间隔效果最好，以及这是基于多少条作品。

### 如何把自己与另一位主播对比？
Analytics → Reports → **Rival**。在 Settings → Goals & reports 中选择对手，或留空，则用你关注的主播中与你共有观众最多的那一位。它还会列出对方那些从未在你的直播中出现过的送礼者。

### 预测是什么？
Analytics → Overview → **Forecast** 根据你最近的直播，估算你计划开播的几个小时的钻石，并给出一个可能的范围。这是估算，不是承诺。

### 如何在副驾驶中隐藏垃圾信息并标记词语？
Settings → Live helpers → Spam and warn words。重复太多次的消息不会进入列表。“My warn words”是你自己的列表；它不代表 TikTok 的规则。

### 什么是管理员视图？
不含金额数字的副驾驶，供在直播间帮忙的人使用。你也可以选择它显示哪些面板。

### 应用能在我直播时朗读礼物吗？
可以，只要该场直播的副驾驶是打开的。点击副驾驶中的喇叭按钮。选择要读什么，以及值得读一行的最小礼物。只在你的电脑上听得到；不会向直播发送任何内容。关闭副驾驶它就停止。没有安装语音的电脑会改为播放短促的声音。

### 如何进行公平的抽奖？
Co-pilot → Giveaway。设置规则，读出来，然后点击 Draw。获胜者由电脑的安全随机源选出。“Copy proof”给出时间、规则、参与人数和获胜者。重新抽取会被记录为重新抽取。

### 应用能在聊天里发布投票或获胜者吗？
不能。应用只读取直播。Poll 标签页显示一句让你大声说出的话，然后只要副驾驶保持打开且投票在进行，就从聊天中统计每人一票。

### 如何在我计划的直播之前收到提醒？
Co-pilot 菜单 → **Before you go live…**，或账号的 Live 页面 → Weekly plan 上的 **Before you go live** 按钮。添加你的时段。提醒在 15 分钟前到来；在“Remind me”旁修改。它只在应用运行时才会来。

### 其他工具能对大额礼物作出反应吗？
Settings → Live helpers → Gift-tier triggers。当礼物达到某个档位时，会向数据文件夹中的 `Triggers/events.jsonl` 写入一行，并在叠加层打开时发送到 `/api/events`。仅限这台电脑。

---

## 21. 团队协作

### 如何让帮手使用手机端？
Settings → Phone app → **People who can connect**。输入他们的名字，选择 **Full access** 或 **View only**，然后点击 **Add a person**。会显示一次链接和一个代码：他们扫描代码，或你把链接发给他们。他们必须与电脑在同一网络。不要把你自己的代码给任何人。参见[与帮手共享](phone.md#share-it-with-helpers-a-link-for-each-person)。

### 仅查看的帮手能看到什么？
完全访问的人能看到的一切：直播、聊天、礼物、支持者、录制、数据分析和交接备注。View only 限制的是一个人能改什么，而不是能看什么。他们不能暂停、录制、添加账号，除非你允许，也不能写备注。

### 谁能读到我对观众的备注？
只有你，在这台电脑上，直到你打开 Settings → Phone app → **Show notes about viewers in the phone app**。它默认关闭。一旦打开，所有与手机端配对的人都能读到，拥有完全访问权限的人还能写。账号上的交接备注则不同：所有已配对的人始终都能读到。

### 如何停止某一位帮手？
Settings → Phone app → People who can connect → 他们名字旁的垃圾桶。他们的链接失效，他们已打开的手机会在几秒内被断开。其他人不受影响。**New link** 给他们一个新链接并终止旧的。

### 如何给主播发送一场直播的报告？
打开过去的直播并点击 **Report**（或 Analytics → Host → Broadcasts → Export → **Report to send to the host…**）。Save HTML 给出一个可在任何浏览器中打开并可打印为 PDF 的文件；Copy text 给出同样内容，适合聊天应用。它写有观众的名字和他们的礼物，所以只发给应该看到的人。

### 提醒能发到我团队的 Discord 或 Telegram 吗？
可以，用你自己的 Discord webhook 或 Telegram 机器人：Settings → Notifications → Alerts for a team。粘贴 Discord webhook 链接，或 Telegram 机器人令牌和聊天 ID，打开它并发送测试。在 Events 表中选择哪些提醒发到那里。

### Discord 或 Telegram 提醒会发送什么，谁会看到？
只发送你勾选的提醒的文字：账号、发生了什么，有时还有观众的名字或话语。它发到 Discord 或 Telegram，该频道或聊天中的每个人都能读到。频道关闭时不会发送任何内容。

### 我的 Discord webhook 链接或 Telegram 机器人令牌在应用里安全吗？
它保存在这台电脑的设置文件中，输入时隐藏，从不写入日志。应用只把它发送到 Discord 和 Telegram 自己的地址。把它当作密码对待；如果泄露，请删除 webhook 或撤销令牌。

### 团队应该约定什么？
谁可以看到观众的名字和礼物，报告和提醒发到哪里，以及谁在使用后删除文件。简短的清单见[团队使用时的隐私](phone.md#part-3-privacy-when-a-team-uses-it)。
