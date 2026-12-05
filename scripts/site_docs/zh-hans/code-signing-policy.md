# 代码签名政策

**状态：安装程序目前尚未获得 Windows 签名。** TT HostKit 正准备向
SignPath Foundation 申请面向开源项目的免费代码签名。在申请通过之前，
`TTHostKit-Setup.exe` 未签名，Windows 会显示“Windows protected your PC”警告，
每个版本都会发布 SHA-256 校验和，以便核对下载的文件。

**Microsoft Store 版本已签名。** 从 2.2.4 版起，每个版本还会用同一份源代码构建一个 Microsoft Store 包（MSIX）。该包由 Store 签名，因此从 Store 安装的副本打开时没有警告。GitHub 上的安装程序没有变化，仍未签名。

另外，从 2.2.0 版起，应用会检查自己的更新：版本的校验和列表由本项目所持有的密钥签名，
列表没有用该密钥签名的更新，应用会拒绝。
这不是 Windows 代码签名证书，也不会消除该警告。
见 [项目自己的更新密钥](#the-projects-own-update-key)。

项目通过后，版本将附上这句声明：

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

该证书属于 SignPath Foundation，因此 Windows 会把 **SignPath Foundation**
显示为安装程序的发布者。

## 签名范围

只有安装程序 `TTHostKit-Setup.exe`，由
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit) 中的源代码构建。
它只包含本项目自己的文件，没有任何他人的内容；完整清单见
[第三方声明](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md)。

## 项目自己的更新密钥

`SHA256SUMS.txt` 是一个版本中 Windows 文件的校验和列表，在构建时
用 Ed25519 密钥签名。签名发布在它旁边，文件名为 `SHA256SUMS.txt.sig`。私钥
是 GitHub 仓库的机密，只供构建使用；公钥在应用里
(`tthostkit/update_key.py`)。安装更新之前，应用先检查列表上的签名，
再用列表核对下载的文件，两项中任何一项失败，就不安装任何内容。

从 2.2.0 版起，Mac 文件的校验和列表（`SHA256SUMS-mac-*.txt`）以
同样方式签名，签名放在它旁边。没有任何程序会替你检查该签名：它是留给
想手动核对 Mac 下载文件的人的。

这不涵盖：用户手动下载的安装程序、Windows 和 Mac 的安装命令
（它们只检查校验和），以及 git 克隆。它也无法防范已经
接管仓库本身的人。

## 版本是如何构建的

1. 向仓库推送一个版本标签（例如 `v2.0.4`）。
2. GitHub Actions 在 GitHub 托管的 Windows 运行器上运行 [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   。不会在个人电脑上构建任何东西。
3. 构建会把 git 跟踪的文件打成 zip 并编译安装程序。然后把结果安装
   到一个临时文件夹，在那里运行应用的测试，再卸载。
4. 申请通过后，同一次运行会把安装程序发给 SignPath。每个版本的签名请求
   都由人工批准，SignPath 会检查该文件确实来自
   本仓库的这次构建。
5. 同一次运行会把安装程序、zip、它们的 SHA-256 校验和、该列表的签名
   以及安装脚本附加到该标签对应的 GitHub 版本草稿上。由人完成的唯一一步是阅读该草稿并发布；
   没有任何文件会被手动下载后再上传。

## 团队角色

| 角色 | 人员 |
|---|---|
| 提交者和审核者 | [TTHostKit 组织的所有者](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| 批准者 | [TTHostKit 组织的所有者](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

项目只有一位维护者 KIT（[@kit.surii](https://www.tiktok.com/@kit.surii)），他编写
代码，在合并前审核其他人的每一份贡献，并批准每个
签名请求。所有有权限的人在 GitHub 和 SignPath 上都使用多重验证登录。

## 隐私政策

TT HostKit 没有账号，也没有自己的服务器，不会向任何人发送遥测、分析或崩溃
报告。它保存的内容都留在用户的电脑上。

为完成工作，它只连接以下对象，不连接其他任何对象：

- **TikTok**，用来检查用户添加的账号、播放和录制直播，并读取直播聊天。
- **签名服务（Euler Stream）**，由开源的 TikTokLive 库用来建立
  直播聊天连接。它会收到所连接直播的用户名。
- **GitHub**，默认每天一次，查看是否有新版本；可在 Settings → Updates 中关闭。
  还有 Python 包索引（PyPI）：应用自我更新时，
  以及默认每天一次，用于保持下载工具为最新，可在同一处关闭。
- **ntfy.sh**，仅当用户开启手机通知时。默认关闭。
- **Discord 或 Telegram**，仅当用户用自己的 webhook 或
  机器人设置了团队提醒时。默认关闭，且只发送所选提醒的文字。

手机端同样默认关闭，由用户自己的电脑提供给用户自己
网络中的设备，不会向互联网发送任何内容。

完整声明见[隐私页面](https://tthostkit.github.io/privacy.html)，
安装程序会在安装任何内容之前链接到它。

## 安装和卸载

安装程序会在动手之前说明将添加什么（快捷方式和随 Windows 启动，各有自己的
勾选框），不需要管理员权限，并在 Windows Settings → Apps 下
注册卸载程序。卸载会保留用户的录制、数据和设置。

## 报告问题

如果你认为为本项目签名的文件违反了 SignPath 的规则，请写信到
support@signpath.io。其他任何问题，请[提交 issue](https://github.com/tthostkit/tthostkit/issues)。
