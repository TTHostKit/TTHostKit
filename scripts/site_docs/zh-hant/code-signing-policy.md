# 程式碼簽署政策

**狀態：Windows 尚未簽署安裝程式。** TT HostKit 正準備向
SignPath Foundation 申請開放原始碼專案的免費程式碼簽署。在申請通過之前，
`TTHostKit-Setup.exe` 未簽署，Windows 會顯示「Windows protected your PC」警告，
每個版本都會發布 SHA-256 校驗碼，讓下載的檔案可以被檢查。

**Microsoft Store 版本已簽署。** 從 2.2.4 版起，每個版本也會從相同的原始碼建置一個 Microsoft Store 套件（MSIX）。Store 會簽署該套件，所以從 Store 安裝的版本開啟時不會出現警告。GitHub 上的安裝程式沒有改變，仍然未簽署。

另外，從 2.2.0 版起，應用程式會檢查自己的更新：發行版本的校驗碼清單
以屬於本專案的金鑰簽署，應用程式會拒絕清單未以該金鑰簽署的更新。
這不是 Windows 程式碼簽署憑證，也不會移除警告。
請看 [專案自己的更新金鑰](#the-projects-own-update-key)。

專案通過後，各版本將附上這段聲明：

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

憑證屬於 SignPath Foundation，所以 Windows 會顯示 **SignPath Foundation**
為安裝程式的發行者。

## 簽署的內容

只有 `TTHostKit-Setup.exe`，也就是安裝程式，由
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit) 中的原始碼建置而成。它包含本專案自己的
檔案，沒有任何其他人的東西；完整清單在
[第三方聲明](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md)。

## 專案自己的更新金鑰

`SHA256SUMS.txt` 是一個版本中 Windows 檔案的校驗碼清單，在建置時
以 Ed25519 金鑰簽署。簽章與它一起發布，名為 `SHA256SUMS.txt.sig`。私鑰
是 GitHub 儲存庫的機密，只供建置使用；公鑰在應用程式中
（`tthostkit/update_key.py`）。安裝更新之前，應用程式會先檢查清單上的簽章，
再依清單檢查下載內容，兩者有任何一項失敗就不會安裝。

從 2.2.0 版起，Mac 檔案的校驗碼清單（`SHA256SUMS-mac-*.txt`）
以同樣的方式簽署，簽章放在旁邊。沒有任何東西會替你檢查這個簽章：它是留給
想要手動檢查 Mac 下載內容的人。

這不涵蓋的範圍：某人手動下載的安裝程式、Windows 和 Mac 的安裝
指令列（它們只檢查校驗碼），以及 git clone。它也無法防範已經
接管儲存庫本身的人。

## 版本是如何建置的

1. 版本標籤（例如 `v2.0.4`）被推送到儲存庫。
2. GitHub Actions 在 GitHub 代管的 Windows 執行器上執行 [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   不會在個人電腦上建置任何東西。
3. 建置會壓縮 git 追蹤的檔案並編譯安裝程式。然後把結果安裝
   到暫存資料夾，在那裡執行應用程式的測試，再把它解除安裝。
4. 通過後，同一次執行會把安裝程式送到 SignPath。每個版本的簽署請求
   都由人工核准，SignPath 會檢查該檔案確實來自本儲存庫的這次
   建置。
5. 同一次執行會把安裝程式、zip、它們的 SHA-256 校驗碼、該清單的簽章
   和安裝指令碼，附加到該標籤的 GitHub 草稿發行版本。由人完成的唯一一步是閱讀該草稿並發布它；
   不會有任何檔案被手動下載後再上傳。

## 團隊角色

| 角色 | 人員 |
|---|---|
| 提交者和審查者 | [TTHostKit 組織的擁有者](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| 核准者 | [TTHostKit 組織的擁有者](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

本專案只有一位維護者，KIT（[@kit.surii](https://www.tiktok.com/@kit.surii)），他撰寫
程式碼、在合併前審查其他人的每一項貢獻，並核准每一次
簽署請求。每位有權限的人在 GitHub 和 SignPath 上都使用多重要素登入。

## 隱私權政策

TT HostKit 沒有帳號，也沒有自己的伺服器，不會向任何人傳送遙測、分析或當機
報告。它儲存的內容留在使用者的電腦上。

為了完成工作，它會連接以下對象，除此之外沒有別的：

- **TikTok**，用來檢查使用者新增的帳號、播放和錄製直播，以及讀取直播聊天。
- **簽署服務（Euler Stream）**，由開放原始碼的 TikTokLive 程式庫使用，用來開啟
  直播聊天連線。它會收到所連線直播的使用者名稱。
- **GitHub**，預設每天一次，用來查看是否有較新的版本；
  可以在 Settings → Updates 中關閉。還有 Python 套件索引（PyPI）：應用程式自行更新時，以及
  預設每天一次用來讓下載工具保持最新，可以在同一處關閉。
- **ntfy.sh**，只有在使用者開啟手機通知時才會連接。預設是關閉的。
- **Discord 或 Telegram**，只有在使用者用自己的 webhook 或
  機器人設定團隊提醒時才會連接。預設是關閉的，而且只會傳送所選提醒的文字。

手機 App 同樣預設關閉，由使用者自己的電腦提供給使用者自己
網路上的裝置，不會向網際網路傳送任何東西。

完整聲明在 [隱私權頁面](https://tthostkit.github.io/privacy.html)，安裝程式
在安裝任何東西之前會連結到它。

## 安裝和移除

安裝程式會在做任何事之前說明它將新增什麼（捷徑，以及隨 Windows 啟動，各有自己的
勾選框），不需要系統管理員權限，並在 Windows Settings → Apps 下登錄解除安裝程式。
解除安裝會保留使用者的錄影、資料和設定。

## 回報問題

如果你認為為本專案簽署的檔案違反 SignPath 的規則，請寫信到
support@signpath.io。其他任何事情，請 [開啟 issue](https://github.com/tthostkit/tthostkit/issues)。
