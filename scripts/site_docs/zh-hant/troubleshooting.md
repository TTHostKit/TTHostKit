# 疑難排解

## 先從這裡開始：解決大多數問題的三項檢查

1. **看 Logs。** About → **Open logs**（或 Ctrl+Shift+G）會用白話說明什麼失敗了、為什麼。檔案位於 `<data folder>\Logs`。
2. **看側邊欄底部。** 它會說明應用程式是在監看、暫停、離線，還是被 TikTok 限制。
3. **檢查版本。** **About** 會顯示版本，並有更新按鈕。許多問題在最新版本中已經修好。

請依問題發生的位置在下面找。每一列都說明你看到什麼、為什麼，以及該怎麼做。

- [Installing and starting](#installing-and-starting)
- [Language](#language)
- [Connecting to TikTok](#connecting-to-tiktok)
- [Alerts on the PC](#alerts-on-the-pc)
- [Alerts on your phone](#alerts-on-your-phone)
- [The phone app](#the-phone-app)
- [Recording](#recording)
- [Watching and replay](#watching-and-replay)
- [People, lists and numbers](#people-lists-and-numbers)
- [Storage](#storage)
- [Updating](#updating)
- [On a Mac](#on-a-mac)
- [Reset the settings](#reset-the-settings)
- [Report a problem](#report-a-problem)

## Installing and starting

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 藍色方塊：**Windows protected your PC** | 安裝程式沒有用付費憑證簽署，所以 Windows 會像對任何小型開發者的新程式一樣發出警告 | 點 **More info**，再點 **Run anyway**。你可以先檢查檔案：見[下載頁面](https://tthostkit.github.io/download.html)上的「Check your download」。 |
| PowerShell 那一行下載了所有東西，之後卻什麼都沒設定 | 舊版的安裝指令，在使用 Windows 預設指令碼原則的電腦上無法執行它的設定 | 再執行一次同一行：它現在會用該原則允許的方式啟動設定，如果某個步驟失敗，會明確說出來。 |
| 安裝似乎卡了好幾分鐘 | 第一次安裝會下載應用程式執行所需的元件 | 別管它。它需要網路，通常要幾分鐘。 |
| 應用程式無法啟動 | 它的檔案或套件已損壞 | 再執行一次安裝程式；它會修復應用程式，並保留你的資料和設定。然後查看 `Logs\tthostkit.log`。 |
| Desktop 圖示沒有反應，或有兩個 | 你的 Desktop 透過 OneDrive 在多台電腦間共用，而圖示是在另一台電腦上建立的 | 使用名為 **TT HostKit (this PC's name)** 的圖示，或開始功能表項目。從 2.0.6 版開始，安裝程式會給每台電腦自己的圖示。 |
| 應用程式開啟了，但沒有顯示帳號或資料 | 它正在讀取另一個資料資料夾 | Settings → Storage → **Data folder**：留空表示預設值。把它指回存放你資料的資料夾，然後重新啟動。 |
| 我用過的某個頁面從選單中不見了 | 它被 **Show these areas** 隱藏了 | Settings → Essentials → **Show these areas**：把它重新開啟。沒有任何東西被刪除。 |
| 選單中沒有 Logs | 它移到 About 裡了 | About → **Open logs**，或 Ctrl+Shift+G。 |
| Ctrl+數字開啟的頁面和以前不同 | 數字跟著選單走，而選單新增了 Recordings | Ctrl+1 到 Ctrl+9 依序是 Dashboard、Live、Browse、Accounts、Recordings、Activity、Analytics、Search、Settings；Ctrl+0 是 About。 |
| 視窗關閉了，但應用程式仍在執行 | 那是 **Close button hides to tray** 這項設定 | 在系統匣圖示上按右鍵 → **Quit**，或在 Settings → General 中關閉該設定。 |

## Language

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 應用程式的語言是我看不懂的 | 誤選了某種語言，或應用程式採用了電腦的語言 | 在系統匣圖示上按右鍵 → 帶有地球圖示、以「· Language」結尾的項目 → **English**，清單中的第一項。或開啟 Settings → General：第一項設定旁標示 **English** 的按鈕永遠寫成英文。應用程式會立即切換。 |
| 字母顯示成空白方框 | 電腦沒有該文字的字型。Windows 11 對應用程式的每種語言都有字型；較舊的 Windows 可能沒有 | 照上一列的方式切回英文。在 Windows Settings → Time & language 中新增該語言，可能會安裝它的字型；然後再選一次。請[回報](#report-a-problem)，附上語言和你的 Windows 版本。 |
| 有些文字仍是英文 | 聊天、名字和禮物名稱照 TikTok 傳來的內容顯示；少數系統按鈕（Yes、No、Cancel）和輸入的關鍵字維持英文；說明和網站只有英文 | 屬正常現象。如果應用程式有一整句仍是英文，那就是缺少翻譯：[回報](#report-a-problem)。見 [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| 翻譯有誤或讀起來很奇怪 | 譯文由機器翻譯，尚未經母語人士校對 | [回報](#report-a-problem)，或自己修正：見 [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| 我更改語言後，有個視窗仍停在舊語言 | 單獨開啟的視窗（重播、co-pilot、直播檢視器）會保留它的文字 | 關閉該視窗再重新開啟。 |
| Activity 中有一則舊提醒是另一種語言 | 提醒會以它被產生時的語言儲存 | 屬正常現象。新的提醒會使用新的語言。 |
| 手機 App 的語言與電腦不同 | 那支手機上選了某種語言 | 在手機上：More → Language → **Same as the PC**。 |
| 某項設定不認得我輸入的詞 | 當設定要求輸入關鍵字時，它只認得顯示的英文單字 | 輸入該設定的一行說明中顯示的英文單字。 |

## Connecting to TikTok

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 側邊欄顯示 **Offline - TikTok unreachable** | VPN 關閉，或你的網路封鎖了 TikTok | 連上 VPN，或在 Settings → Network 設定代理。檢查會自動恢復。 |
| 帳號顯示 **Issue** | 使用者名稱錯誤、帳號被刪除或停權，或暫時被封鎖 | 開啟該帳號查看最近的問題，然後按 **Check now**。如果使用者名稱已更改，請用新名稱重新新增帳號。 |
| 每個帳號的個人檔案或貼文檢查都失敗 | TikTok 更改了它的網站 | About → **Update download tools**，然後重新啟動。如果仍然持續，請[回報](#report-a-problem)。 |
| 側邊欄或帳號顯示 **TikTok is limiting checks** | TikTok 暫時回應時不附資料，通常是在你的連線送出許多請求之後 | 不用做任何事：這些檢查會先休息 15 分鐘，之後更久，並會自動恢復。休息時間在你重新啟動應用程式後仍會記住，所以重新啟動不會縮短它。直播、聊天和錄影通常仍可正常運作。如果一再發生，請在 Settings → Monitoring 調高間隔。 |
| 請求太多，或出現機器人檢查頁面 | 相對於帳號數量，間隔太短 | 在 Settings → Monitoring 調高間隔。 |
| **Add account** 顯示「Not a username」 | 只接受 @username 和 tiktok.com/@name 連結 | 貼上使用者名稱（字母、數字、_ 和 .，2 到 24 個字元）或個人檔案連結。單一影片的連結或分享連結不行。 |
| 帳號顯示 **is private now** | 它的擁有者把它設成私人 | 在私人狀態下什麼都讀不到。應用程式會繼續靜靜地檢查，如果它再次公開就會接著運作。 |

## Alerts on the PC

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 完全沒有彈出通知 | Windows 的 Do Not Disturb 或 Focus 已開啟，或此應用程式的彈出通知被關閉 | Windows Settings → System → Notifications → **TT HostKit**：On。在應用程式中，檢查 Settings → Notifications，以及側邊欄底部的 **Quiet** 沒有被開啟。 |
| 某一個帳號沒有彈出通知 | 該帳號的提醒是關的 | 開啟該帳號 → 它的設定 → **Alerts on**。 |
| 彈出通知來了但沒有聲音 | **Toast sound** 是關的，或聲音被設為無 | Settings → Notifications → **Toast sound** 和 **Which sound**。 |
| 我自己的聲音檔沒有播放 | 檔案被移動了，或不是 .wav | 在 Settings → Notifications → **My own sound file** 重新選擇。檔案不見時會改用 Windows 的聲音。 |
| 夜裡什麼都收不到 | Quiet hours | Settings → Notifications → **Quiet**。 |
| 語音提醒沒有發聲 | co-pilot 已關閉、語音提醒被關閉或靜音，或電腦沒有安裝語音 | 語音提醒只在 co-pilot 為該場直播開啟時有效。點 co-pilot 中的喇叭按鈕。沒有安裝語音時，請選擇聲音，或在 Windows 的語音設定中新增語音。 |
| Discord 或 Telegram 什麼都沒收到 | 頻道是關的、連結或權杖錯誤，或沒有勾選該提醒 | Settings → Notifications → **Alerts for a team** → **Send a test message**。然後在 Advanced 下 Events 表的 Discord 或 Telegram 欄中勾選該提醒。Do not disturb、quiet hours 和帳號的「Alerts on」也會扣住這些提醒。 |

## Alerts on your phone

完整指南（含設定方式）見[在手機上使用 TT HostKit](phone.md#part-1-phone-alerts)。

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 測試訊息一直沒收到 | 手機沒有訂閱這個頻道 | Settings → Notifications：在 ntfy 應用程式中再掃描一次代碼，開啟 **ntfy push to phone**，按 **Send test to phone**。 |
| 測試訊息收到了，但真正的提醒沒有 | 該事件的手機開關是關的 | Settings → Notifications：為你想要的事件開啟手機欄。 |
| Android 上提醒來得很晚 | 手機為了省電讓 ntfy 進入睡眠 | Android Settings → Apps → ntfy → Battery → **Unrestricted**。 |
| 按了 **New topic** 之後提醒就停了 | 手機仍在聆聽舊頻道 | 掃描新的代碼。 |

## The phone app

完整指南（含配對）見[在手機上使用 TT HostKit](phone.md#part-2-the-phone-app)。

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 手機上的頁面一直載入不了 | 網路不同、防火牆，或 VPN | 與電腦連同一個 Wi-Fi（不是行動數據，也不是訪客網路）。在 Windows 防火牆中允許 **Python** 使用 **Private** 網路。如果電腦使用 VPN，請開啟它的「allow local network access」。 |
| 出現 **Pair this phone** | 這支手機沒有金鑰，或金鑰已被更改 | 掃描 Settings → Phone app 中的代碼。 |
| 昨天可以用，今天不行 | 電腦在睡眠、應用程式已關閉，或電腦的位址改變了 | 喚醒電腦，開啟應用程式，再掃描一次代碼。 |
| Settings 顯示 **could not start on this port** | 另一個程式使用該連接埠 | Settings → Phone app → **Port**：試試 8788。 |
| 協助者看到 **View only** 而且沒有按鈕 | 他們是以僅檢視權限新增的 | Settings → Phone app → People who can connect → 他們名字旁的 **Full access**。 |
| 關於觀眾的備註沒有顯示在手機上 | 在你共用之前，它們留在電腦上 | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**。所有已配對的人隨後都能讀到它們。 |
| **Send to phone** 顯示「Not ready to send」 | 手機 App 是關閉的，或沒有在執行 | Settings → Phone app：開啟它，並配對一次手機。 |
| 錄影在手機上無法播放 | 它不是 MP4，或手機無法解碼 | Settings → Live → **Recording format** → MP4，適用於之後的錄影。這份請在電腦上播放。 |

## Recording

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 錄影無法開始 | 缺少 ffmpeg | 在 PowerShell 中執行 `winget install Gyan.FFmpeg`，或在 Settings → Live 設定它的路徑。在 Mac 上：`brew install ffmpeg`。 |
| 在 Microsoft Store 版本中錄影無法開始 | Store 版本不會自己安裝 ffmpeg | 在 PowerShell 中執行一次 `winget install Gyan.FFmpeg`，然後重新啟動應用程式。 |
| 直播沒有自動錄製 | Auto-record 是關的 | Settings → Live → **Auto-record lives**，或在某個帳號的設定中只為它開啟。Recordings → **Status and missed lives** 會說明哪些帳號有錄製，以及其他帳號為什麼沒有。 |
| 我不知道某場直播有沒有被錄製 | 應用程式保有一份清單 | Recordings → **Status and missed lives** 會列出每一場沒有錄製或只錄了一部分的直播，附上原因，以及應用程式無法查看的時段。 |
| 列出了「May have been missed」，但當時沒有人直播 | 應用程式只知道自己有二十分鐘以上無法查看 | 不用做任何事。它告訴你的是應用程式沒有在監看，而不是有直播發生。 |
| 錄影在幾個小時後停止 | 達到了最長錄影時間 | Settings → Live → **Maximum recording length**。可以按帳號設定。 |
| 舊錄影不見了 | 設定了 **Recordings to keep per account**，或清理規則把它們移除了 | Settings → Live：0 表示全部保留。About → Manage data 會顯示清理規則。在 Recordings 頁面把某份錄影標為 **Keep for ever**，就沒有任何東西會移除它。 |
| 沒有 **Clip with captions…**，或它說 ffmpeg 做不到 | 該直播沒有錄影，或這個 ffmpeg 沒有字幕濾鏡 | 剪輯需要該段時間的錄影。請安裝完整的 ffmpeg：`winget install Gyan.FFmpeg`。 |
| 錄影非常大 | 它們完全照 TikTok 傳來的原樣保存 | Settings → Live → **Make recordings smaller**。應用程式會在直播結束後縮小每一份。 |
| 直播沒有錄到，而且 Logs 顯示來自舊版本的錯誤 | 安裝的版本已過期 | About → 更新，或執行最新的安裝程式。 |

## Watching and replay

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 檢視器顯示 **Can't play this stream** | 串流位址已過期，或直播已結束 | 關閉檢視器再重新開啟。 |
| 重播有聊天但沒有影片 | 那場直播，或其中那一段，沒有被錄製 | 開啟 auto-record，以後就能保留影片。應用程式加入的每場直播，聊天、禮物和數字都會儲存（Settings → Live → **Auto-connect to live chat**）。 |
| 來賓顯示為 **Guest #123456** | TikTok 只用數字表示來賓 | 等他們聊天、按讚或上榜後，名字就會補上，之後每場直播都會顯示。 |
| 對戰進度條顯示 **Host 1234**，不是名字 | 應用程式是在對戰途中加入的；TikTok 在對戰開始時才指出主播的名字 | 下一場對戰開始時名字會出現，並在該場直播中被記住。 |
| 舊直播的重播中沒有對戰或遊戲比分 | 1.4.0（對戰）和 1.5.0（多來賓積分）之前沒有儲存比分 | 從那時起儲存的直播都有。 |
| 第一次開啟 Browse 時視窗閃爍 | 舊版本 | 更新：這在 2.0.3 中已修好。 |

## People, lists and numbers

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 粉絲清單比個人檔案的數字短 | TikTok 對大型清單只提供一部分，大約 10,000 人 | 屬正常現象。應用程式會保留它拿到的所有人，除非幾乎整份清單都回來了，否則不會把任何人標為已離開。 |
| 清單停在 100 列 | 長清單一次載入 100 筆 | 按清單下方的 **Show more**。 |
| 金額數字看起來不對 | 鑽石的價值是你可以設定的估計值 | Settings → Insights & clips → **Value of one diamond** 和 **Currency symbol**。每個帳號可以有自己的設定。 |
| 分析檢視說沒有可顯示的內容 | 所選期間內沒有直播 | 在 Analytics 頂端選擇較長的期間。 |
| 缺少 Analytics 的按鈕或分頁 | 視窗太窄 | 它們在每一列結尾的 **More**、**More views** 或 **More lenses** 之下。 |
| TikTok Studio 檔案匯入了錯誤的數字 | 應用程式猜錯了欄位；TikTok 的欄位名稱不一 | **Remove imported numbers…**，再匯入一次，並在預覽中自己設定每一欄。 |
| 某個面板被擠成一條細縫 | 舊的已儲存分隔線 | 拖曳面板之間的間隙。從 2.2.0 起，被擠壓的面板不會再被記住。 |

## Storage

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 磁碟快滿了 | 錄影會累積 | About → **Manage data**：移除超過若干天的錄影，或限制它們的總大小。另見 **Make recordings smaller** 和 **Recordings to keep per account**。 |
| 我移除了一個帳號，但它的檔案還在 | 移除時，**Also remove its library** 這個方塊沒有勾選 | 檔案在資料資料夾的 Recordings、Downloads 和 ChatLogs 之下，位於以帳號名稱命名的資料夾中。刪除那些資料夾，或重新新增該帳號，再勾選該方塊後移除它。 |
| 訊息說 **database was restored from a backup** | 存放清單（帳號、直播、活動）的檔案已損壞，例如因為斷電或磁碟已滿 | 不用做任何事。最新的每日副本已放回原位，損壞的檔案則保留在旁邊。錄影和聊天檔案是分開的，不受影響；當天副本之後新增的任何項目，都不在清單中。 |
| 我想要較早的資料庫副本 | 應用程式每天保留一份，共保留一週 | 關閉應用程式。在資料資料夾中，`Backups` 每天有一個檔案，名稱中有日期（`tthostkit-<date>.sqlite3`；2.2 版之前製作的副本以較舊的名稱開頭，作用相同）。把你要的那個複製到資料資料夾中，覆蓋 `tthostkit.sqlite3`，然後啟動應用程式。 |
| `Backups` 裡有一對我沒做過的 `-wal` 和 `-shm` 結尾的檔案 | 另一份應用程式副本在看到空的資料資料夾的情況下啟動，把它的附屬檔案留在你的資料庫旁邊 | 不用做任何事。從 2.2.1 版起，應用程式會把這類附屬檔案移到 `Backups`，並在沒有它們的情況下開啟你的資料庫，因為同時開啟兩者可能會讓它變空。沒有任何東西被刪除，你資料庫自己的附屬檔案也不會被動到。 |
| 資料庫叫 `tthostkit.sqlite3`，記錄叫 `tthostkit.log`，不是舊的名稱 | 2.2 版重新命名了它們 | 應用程式在更新後第一次啟動時會重新命名舊檔案。如果當時檔案正在使用，下次啟動時會再試；在此期間不會遺失任何東西。 |
| 我想把所有東西放到另一個磁碟機 | 資料資料夾可以搬移 | 關閉應用程式，搬移資料夾，然後把 Settings → Storage → **Data folder** 設為它的新位置。 |
| 我想把所有東西放到另一台電腦 | 有專門的工具 | Settings → Storage → **Move to another PC**。它只複製一次，並取代另一台電腦上的清單；不會合併。 |
| 從另一台電腦匯入檔案後，舊的清單不見了 | 匯入會取代帳號、直播、貼文、活動和人物 | 先前的資料庫在資料資料夾的 `Backups` 中，名稱含有「replaced」。關閉應用程式，並把它複製到 `tthostkit.sqlite3` 上即可還原。錄影和聊天檔案未被動到。 |

## Updating

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 更新按鈕失敗 | 下載被中斷或與其校驗碼不符，或某個套件無法安裝 | 不會遺失任何東西：更新失敗時會放回舊版本。再試一次，或執行最新的安裝程式。 |
| 「This release is not signed with the project's key; nothing was installed」 | 應用程式會檢查每個更新的簽章，而這個沒有簽章，或簽章不對 | 沒有安裝任何東西，也不會遺失任何東西。稍後再試。如果持續出現，不要手動安裝該版本：[回報](#report-a-problem)。 |
| 更新後，應用程式回到了舊版本 | 新版本無法在這台電腦上啟動，所以應用程式還原了更新 | 一週內它不會自己再安裝那個版本。查看 Logs 找出原因並[回報](#report-a-problem)；在 About 頁面按 **Install and restart**，可在你選擇時再試一次。 |
| 應用程式仍顯示舊版本 | 它還沒有重新啟動 | 在系統匣圖示上按右鍵 → **Quit**，然後再開啟應用程式。 |

## On a Mac

Mac 版是尚未在真正的 Mac 上試過的 beta 版。見 [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| 你看到的情況 | 原因 | 該怎麼做 |
|---|---|---|
| 「No Mac download for this chip yet」 | 該版本沒有 Mac 檔案 | 使用最新版本；Mac 檔案從 2.0.6 起包含在內。 |
| 應用程式在 Apple-silicon Mac 上無法開啟 | 該版本是為 Intel 製作的，需要 Rosetta | 在 Terminal 中：`softwareupdate --install-rosetta` |
| 錄影無法開始 | 沒有安裝 ffmpeg | 在 Terminal 中：`brew install ffmpeg`（Homebrew 在 brew.sh）。 |
| 錄製應用程式失敗，或畫面是黑的 | 這台 Mac 沒有被允許錄製螢幕 | System Settings → Privacy & Security → Screen Recording → 允許 TT HostKit，然後再啟動。 |
| 下載的 .dmg 被擋下 | 它沒有簽署 | 改用 Terminal 的那一行來安裝。 |
| 離開簡報模式時，應用程式自己關閉了 | 已在 2.2.3 中修好 | 更新到最新版本。這只在自動化的 Mac 檢查中出現過。 |

## Reset the settings

關閉應用程式，重新命名 `%APPDATA%\TTHostKit\settings.json`（在 Mac 上：`~/Library/Application Support/TTHostKit/settings.json`），再啟動應用程式。你的帳號、錄影和歷史不在該檔案中，也不會被動到。

## Report a problem

[Open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) 並附上：

1. 應用程式版本，在 **About** 中查看；
2. Windows 或 Mac，及其版本；
3. 你做了什麼、你預期什麼，以及實際發生了什麼；
4. `Logs\tthostkit.log` 的最後 50 行。移除任何你不想公開的使用者名稱。
