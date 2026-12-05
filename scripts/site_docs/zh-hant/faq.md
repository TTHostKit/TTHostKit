# 常見問題：我該怎麼做…？

簡短的答案，依你想做的事分組。每一則都會告訴你要點哪裡。

有三件事幾乎處處通用，值得先學會：

1. 每一列末端的 **箭頭和三個點**：箭頭用來開啟該列，三個點用來開啟它的選單。按一下右鍵會開啟同一個選單。
2. **Ctrl+K** 只要輸入幾個字母，就能跳到任何帳號、觀眾、粉絲、頁面或動作。
3. 把滑鼠 **停在** 任何按鈕或設定上，會出現一行提示。

## 目錄

1. [開始設定](#1-getting-set-up)
2. [帳號](#2-accounts)
3. [提醒](#3-alerts)
4. [觀看直播](#4-watching-a-live)
5. [錄影](#5-recording)
6. [對戰和遊戲](#6-battles-and-games)
7. [重播過去的直播](#7-replaying-a-past-live)
8. [人物：送禮者、觀眾和粉絲](#8-people-gifters-viewers-and-followers)
9. [給主播的數字](#9-numbers-for-hosts)
10. [搜尋](#10-searching)
11. [貼文和限時動態](#11-posts-and-stories)
12. [剪輯、短片和匯出](#12-clips-reels-and-exports)
13. [操作導覽](#13-getting-around)
14. [儲存空間、清理和隱私](#14-storage-clean-up-and-privacy)
15. [更新](#15-updates)
16. [出問題時](#16-when-something-is-wrong)
17. [關於應用程式](#17-about-the-app)
18. [擷取和分享](#18-capturing-and-sharing)
19. [分析和報告](#19-analytics-and-reports)
20. [直播輔助和主播工具](#20-live-helpers-and-host-tools)
21. [團隊協作](#21-working-with-a-team)

---

## 1. 開始設定

### 我該怎麼安裝？
最簡單的方式：下載 [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe)，開啟後按下 **Install**。Windows 會顯示藍色警告，因為這個檔案沒有用付費憑證簽署：按一下 **More info**，再按 **Run anyway**。

或者把下面這行貼到 PowerShell 並按 Enter：

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

它會安裝應用程式，在桌面和開始功能表放上圖示，並啟動它。請見[開始使用](getting-started.md)。

### 可以在 Mac 上使用嗎？
可以，但這是一個 **尚未在真正的 Mac 上試過的測試版**。它只在 GitHub 的 Mac 機器上建置和測試過，所以請回報你的發現。開啟 **Terminal**，貼上這一行並按 Return：

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

它會把 TT HostKit 放進你自己使用者的 Applications 資料夾，Launchpad 和 Spotlight 都找得到。它不會要求密碼，也不會安裝其他東西。再執行同一行就能更新。要移除它，請在該行末尾加上 ` -s -- --uninstall`；你的錄影、資料和設定都會保留。

Mac 上有什麼不同：

- 它位於螢幕頂端的 **選單列**，而不是系統匣。
- 提醒有標題、文字和聲音，但沒有按鈕或圖片，Mac 會把它們列在「Script Editor」下。第一則提醒可能會要求你允許通知。
- 錄影需要 **ffmpeg**，不會替你安裝。用 Homebrew：`brew install ffmpeg`。
- 錄製應用程式本身時，只會包含直播、重播和貼文播放器的聲音。
- 第一次錄製應用程式時，Mac 會詢問是否讓 TT HostKit 錄製螢幕：請在 System Settings → Privacy & Security → Screen Recording 中允許，然後重新開始錄影。
- 這個版本是給 Intel Mac 的。Apple 晶片的 Mac 會透過 Rosetta 執行它，Apple 會提議幫你安裝。
- **Start with Windows** 在 Mac 上稱為 **Start at login**。

### 我的桌面上有兩個「TT HostKit」圖示，或圖示沒有反應。為什麼？
你的桌面透過 OneDrive 在你的各台電腦之間共用。在一台電腦上建立的圖示會指向那台電腦的檔案，所以在另一台上沒有作用。從 2.0.6 版開始，安裝程式不會動另一台電腦的圖示，而是給每台電腦各自的圖示，名稱為 **TT HostKit (name of the PC)**。請使用帶有這台電腦名稱的那一個，或使用開始功能表項目，它從不共用。

### 我需要 TikTok 帳號嗎？
不需要。所有功能都在不登入的公開頁面上運作。登入是選用的；請見 [我該怎麼登入 TikTok？](#how-do-i-sign-in-to-tiktok)

### 我該怎麼讓它隨 Windows 啟動？
Settings → General → **Start with Windows**。**Start minimised to tray** 決定視窗是否開啟，或是安靜地在系統匣中啟動。這在 Microsoft Store 版本中也適用。

### 我該怎麼在關閉視窗後讓它繼續執行？
Settings → General → **Close button hides to tray**。關閉這個選項時，關閉視窗就會結束應用程式。要從系統匣結束，請在系統匣圖示上按右鍵，選擇 **Quit**。

### 我該怎麼在深色和淺色之間切換？
按一下側邊欄底部的 **Light** 或 **Dark**，或選擇 Settings → General → **Theme**。

### 我可以用自己的語言使用應用程式嗎？
可以，只要它是這 26 種之一：英文、古吉拉特文、尼泊爾文、阿拉伯文、孟加拉文、簡體中文、繁體中文、荷蘭文、菲律賓文、法文、德文、印地文、印尼文、義大利文、日文、韓文、馬來文、波蘭文、葡萄牙文、俄文、西班牙文、泰文、土耳其文、烏克蘭文、烏爾都文和越南文。可在三個地方選擇：

1. 設定精靈的第一個畫面，也就是應用程式第一次啟動時；
2. Settings → General → **Language**；
3. 在系統匣圖示上按右鍵 → **Language**。

應用程式會立即切換，不需要重新啟動，手機 App 也會跟著變。阿拉伯文和烏爾都文由右向左排版。日期、數字和複數形式會依語言而定。已經自行開啟的視窗，例如重播或 co-pilot，要再次開啟後才會顯示新的語言。請見使用者指南中的[語言](user-guide.md#language)。

### 我該怎麼切換回英文？
按下 Language 清單旁標有 **English** 的按鈕（Settings → General，或設定精靈的第一個畫面）。它一律以英文書寫，上面有一個地球圖示。或者在系統匣圖示上按右鍵 → **Language** → **English**，也就是第一個項目。

### 某個翻譯有誤。我該怎麼修正？
這些翻譯是機器翻譯的，尚未經各語言的母語人士校對，所以歡迎更正。有兩種方式：

1. [開一個 issue](https://github.com/tthostkit/tthostkit/issues)，寫明語言、應用程式顯示的文字、它在哪裡，以及它應該怎麼說。
2. 自己修改：每種語言是一個檔案 `tthostkit/locale/<code>.json`，每一段英文旁邊都有它的翻譯。更正文字後開一個 pull request。[其他語言的應用程式](translating.md#8-translating-a-language)有步驟和規則，例如每個 `{placeholder}` 都要原樣保留。

### 為什麼有些文字仍然是英文？
有些東西刻意保留英文或維持原樣：

1. **聊天、名稱、禮物名稱和直播標題** 依 TikTok 傳來的樣子顯示。應用程式不會翻譯別人寫的內容，你自己的備註也維持你輸入的樣子。
2. **少數系統自己的按鈕**，例如 Yes、No 和 Cancel，仍是英文。
3. **你輸入的關鍵字。** 當設定要你從它顯示的清單中輸入關鍵字時，關鍵字就是所顯示的英文單字：應用程式只認得這些。
4. **名稱** TT HostKit、TikTok、Discord、Telegram、ntfy 和 ffmpeg，以及檔案和資料夾名稱。
5. **網站、這份說明和安裝程式** 只有英文。
6. **舊的紀錄。** 已經在 Activity 中的提醒，維持它寫入時的語言。

如果應用程式本身的整句話是英文，而其餘都已翻譯，表示那條翻譯缺失，或因有誤而被拒用：請[回報](https://github.com/tthostkit/tthostkit/issues)。

### 我該怎麼隱藏或固定側邊欄？
按一下側邊欄頂端的圖釘。取消固定後，它會縮成圖示，滑鼠移上去時再滑開。

### 設定太多了。哪些才重要？
開啟 Settings → **Essentials**：大多數人需要的二十幾項，集中在一頁。其他一切都在 **Advanced** 底下各自的區段。搜尋框會查看每一項設定，並告訴你找到幾項。

### 我該怎麼隱藏我從不使用的部分？
Settings → Essentials → **Show these areas**。關閉 Browse、Analytics、Search、Activity、Recordings 或直播 co-pilot，它就會從選單中消失。什麼都不會被刪除；隨時可以重新開啟。

### 我該怎麼再看一次首次執行的設定？
Settings → Essentials → **Run setup again**，在頁面底部。它改動的設定與 Settings 頁面相同。

### 我只能透過 VPN 使用 TikTok。要設定什麼嗎？
連上 VPN，應用程式就會使用它。如果你改用 proxy，請在 Settings → Network → **Proxy** 中輸入。當 TikTok 無法連線時，側邊欄會顯示 **Offline**，檢查會等待而不是失敗。

### 我該怎麼登入 TikTok？
1. 前往 Settings → **TikTok account**，按下 **Sign in to TikTok**。
2. 在 TikTok 自己的頁面登入，該頁面會在應用程式內開啟。應用程式從不會看到或儲存你的密碼。
3. 選用：開啟 **Use my sign-in for checks**，讓下載和檢查使用你的工作階段。

要登出，請在同一處操作。

---

## 2. 帳號

### 我該怎麼在所有地方只看一個帳號？
在任何頁面頂端、Back 旁的帳號切換中選擇它。之後每一頁都只顯示該帳號，直到你按切換旁的 **✕**，或選擇 **All accounts**。每個帳號的提醒仍然會來。請見[一個帳號，或全部](user-guide.md#one-account-or-all-of-them)。

### 我該怎麼新增要關注的帳號？
1. 開啟 **Accounts** 並按下 **Add account**。
2. 貼上 @username 或個人檔案連結。可以一次貼上多個。

只接受使用者名稱和 TikTok 個人檔案連結。貼上時，輸入框會告訴你它會新增哪些帳號，以及哪些片段不是使用者名稱。第一次檢查是靜默的：既有的貼文只會記下，不會通知。

### 我該怎麼讓某個帳號固定在每份清單的頂端？
開啟它並按下 **Pin**，或在它上面按右鍵 → **Pin to the top of every list**。已固定的帳號在每份帳號清單中排在最前面。要 **Unpin**，在同樣的地方操作。

### 我該怎麼新增清單中看到的某個人？
在任何地方對他們按右鍵（送禮者、粉絲、來賓、聊天名稱），選擇 **Start watching this account**。

### 我該怎麼停止關注一個帳號？
1. 要暫停，請開啟該帳號並關閉 **Monitoring**，或在它上面按右鍵並選擇 **Pause monitoring**。
*2.3.1 版變更（2026 年 12 月 5 日）：垃圾桶現在位於帳號的 **More** → **Stop watching and remove…** 下。*

2. 要移除，請開啟該帳號並按下垃圾桶圖示。對話框會計算它已儲存的檔案數；勾選 **Also remove its library**，這些檔案就會移到資源回收筒。含有標示為 Keep for ever 的錄影的資料夾會留在原處。

### 我該怎麼立刻檢查一個帳號？
開啟它並按下 **Check now**，或在它上面按右鍵並選擇 **Check now**。**F5** 會檢查每個帳號。

### 我該怎麼讓一個帳號有自己的設定？
*2.3.1 版變更（2026 年 12 月 5 日）：**Overrides** 現在位於帳號的 **More** 下，這裡和下方的回答中都是如此。*

開啟該帳號並按下 **Overrides**。你可以設定它自己的檢查時間、錄影、下載和提醒。Settings 頁面上標示 **per account** 的設定，就是可以覆寫的設定。

### 我該怎麼看一個帳號的粉絲歷史？
開啟該帳號。**Overview** 分頁有粉絲圖表；可選擇 24 小時、7 天、30 天或全部。

### 為什麼某個帳號顯示「Issue」？
開啟它，閱讀按鈕下方的那一行。常見原因是使用者名稱錯誤、帳號變成私人或被移除，或 TikTok 暫時限制檢查。請見[出問題時](#16-when-something-is-wrong)。

---

## 3. 提醒

### 我該怎麼關閉某個帳號的提醒？
Accounts → 選擇該帳號 → **Overrides** → **Notifications** → 把 **Alerts on** 切到 Custom 並關閉。該帳號仍會出現在 Activity 中；只是不再有彈出視窗和手機提醒。

### 我該怎麼給某個帳號專屬的提醒聲音？
Accounts → 選擇該帳號 → **Overrides** → **Notifications**。把 **Which sound** 切到 Custom，然後選擇一個 Windows 聲音、**My own sound file**（你在下方選的 .wav）或 **No sound**。頂端的 **Hear its alert** 會播放它。其他所有人的聲音在 Settings → Notifications。

### 我該怎麼在手機上收到提醒？
1. 從 Play Store 或 App Store 安裝免費的 **ntfy** App。
2. 在 Settings → **Notifications** 中，用手機掃描 QR 碼並點選 Subscribe。
3. 開啟 **ntfy push to phone** 並按下 **Send test to phone**。

如果測試沒有送達，請見[手機提醒：出問題時](phone.md#phone-alerts-when-something-is-wrong)。

### 我可以在手機上使用 TT HostKit 嗎？
可以，在你家的 Wi-Fi 上。Settings → **Phone app** → 開啟 **Phone app**，然後用手機相機對準代碼並開啟連結。你手機的瀏覽器會顯示誰正在直播、每場已儲存的直播及其錄影和聊天、送禮者和分析，還能開始錄影。不需要安裝任何東西，也不會有任何內容傳到網際網路。逐步指南是 [手機上的 TT HostKit](phone.md#part-2-the-phone-app)。

### 手機 App 是獨立的 App 嗎？我可以在平板或另一台電腦上開啟嗎？
它是你電腦上那個應用程式的搭檔，不是獨立的 App：由電腦負責關注和錄影，搭檔負責顯示。它是你的電腦提供的網頁，所以你家用網路上的任何新式瀏覽器都能開啟。平板像手機一樣掃描代碼。在另一台電腦上，請在 Settings → Phone app 中按 **Copy link**，把連結寄給自己，然後在那裡開啟。請見[在平板或另一台電腦上開啟](phone.md#open-it-on-a-tablet-or-another-computer)。

### 我該怎麼配對手機？
1. Settings → **Phone app** → 開啟 **Phone app**。如果 Windows 防火牆詢問，請在 **Private** 網路上允許。
2. 讓手機連上與電腦相同的 Wi-Fi。
3. 用手機相機對準該頁的代碼，點選連結。

要放到主畫面：在 Chrome 點選 **⋮** → **Add to Home screen**；在 Safari 點選 **Share** → **Add to Home Screen**。

### 我的手機打不開手機 App。為什麼？
幾乎都是三件事之一：手機用的是行動數據或訪客 Wi-Fi，而不是電腦所在的 Wi-Fi；Windows 防火牆擋住了它（請在 **Private** 網路上允許 **Python**）；或電腦上的 VPN 讓它從你家用網路中消失（請開啟 VPN 的「allow local network access」）。每種情況及其解法都在[手機 App：出問題時](phone.md#the-phone-app-when-something-is-wrong)。

### 別人可以打開我的手機 App 嗎？
只有持有配對金鑰，而且只能從你自己的網路。你自己的金鑰就在你掃描的代碼裡：不要分享它的照片。如果它可能外洩，請在 Settings → Phone app 中按 **New key**：這只會改變你自己的代碼，所以用它配對的手機要掃描新的代碼，而你新增的人保有他們自己的連結。要讓協助者進來，不要把你的代碼交給他們：[給他們一個專屬的連結](#how-do-i-let-a-helper-use-the-phone-app)。手機 App 永遠不能刪除任何東西，而在 **Let the phone make changes** 關閉時，它只能查看。

### 我該怎麼在手機上重播直播？
在手機 App 中開啟 **Replays**，點選標示 **Recorded** 的直播，然後按播放。聊天、禮物和對戰會與影片同步捲動；點選任何一行、精彩片段或來賓即可跳到那裡。存成 MP4 的錄影可在手機上播放。

### 我該怎麼選擇要收到哪些提醒？
Settings → Notifications 中，每一種事件都有一列，各有一個 Windows 彈出視窗的開關和一個手機的開關。事件有：開播、直播結束、新貼文、新限時動態、來賓加入、被關注的帳號在別處當來賓、在觀眾中發現被關注的人、聊天中說了某個關鍵字、暱稱、簡介或頭像變更、粉絲里程碑、錄影完成、沒有被錄下的直播、貼文爆紅、預定的直播即將開始、貼文已下載、重複的錯誤、應用程式更新、每週摘要。有些列在該頁的 **Advanced** 底下。

### 我該怎麼暫時讓提醒安靜？
按一下側邊欄底部的 **Quiet**，或在系統匣圖示上按右鍵並選擇 **Do not disturb**。檢查會繼續；只有提醒停止。

### 我該怎麼在直播聊天中有人說某個字時收到提醒？
Settings → Live → **Chat keywords to alert on**。輸入用逗號分隔的字詞，例如你的名字或「collab」。日文、中文、阿拉伯文或烏爾都文鍵盤的逗號和一般逗號都可以用。

### 我該怎麼在某個特定的人出現在別人的直播時收到提醒？
Settings → **Guests & audience** → **Extra people to spot**。輸入他們的 @username。你已經關注的人會自動被發現。應用程式看得到聊天、送禮、點讚、追蹤、分享或上榜的人；除非 TikTok 回報他們加入，否則它看不到沉默的觀眾名字。

### 我該怎麼在有人以來賓身分加入直播時收到提醒？
被關注主播的來賓會自動偵測。若要每位來賓都通知，請開啟 Settings → Guests & audience → **Alert on every guest**。

### 我該怎麼改變它發現事情的速度？
*2026 年 12 月 5 日更正：自 2.2.1 版起，直播預設為每分鐘檢查一次，而不是下一行所說的每 2 分鐘。*

Settings → **Monitoring**。預設為每 2 分鐘檢查直播、每 15 分鐘檢查個人檔案、每 20 分鐘檢查貼文、每 30 分鐘檢查限時動態。對許多帳號使用更短的時間，有被 TikTok 限制的風險。

在某個帳號通常開播的時段前後（從前半小時到後一小時，依它最近四週的直播而定），它的直播檢查頻率會加倍，但不會比每 30 秒更頻繁。要關閉這項功能，請用 Settings → Monitoring → **Check more often near usual live times**。單次找不到直播的檢查會在 15 秒後重試；連續失敗後，最長的等待時間是 10 分鐘。當 TikTok 完全無法連線時，應用程式每 20 秒測試一次連線。

**更新到 2.2.1 後，我的間隔變了。** 如果你的設定仍是舊的預設值（直播 120 秒、最長等待 3600 秒、連線測試 60 秒），它們會一次性改成新的值。你自己選的值不會被動到，你可以在 Settings → Monitoring 把舊值設回去。

### 我在 Windows 上沒有收到彈出視窗。為什麼？
請檢查 Windows Settings → System → Notifications → TT HostKit，並關閉 Do Not Disturb 或 Focus。然後在 Settings → Notifications 中按下 **Test Windows toast**。

---

## 4. 觀看直播

### 我該怎麼看直播？
1. 開啟 **Live**。正在直播的人在清單頂端。
2. 點選其中一個。影片在左邊播放，右邊有分頁。

當有人正在直播時，Dashboard、提醒和每個右鍵選單中也會出現 **Watch** 按鈕。

### 影片旁邊的分頁是什麼？
| 分頁 | 顯示什麼 |
|---|---|
| Chat | 即時的留言、禮物、追蹤和加入 |
| Gifts | 每一份禮物，最新的在前 |
| Top gifters | 應用程式連線後送過禮的每個人，含鑽石、禮物和占比 |
| Ranking | TikTok 自己的直播間排行榜 |
| People | 在直播間看到的每個人，以及他們各做了什麼 |
| Guests | 和主播一起出現在畫面上的人 |
| Stats | 目前觀看人數、高峰、總觀眾數、時間、留言、禮物、鑽石、送禮者、追蹤、點讚 |

### 我該怎麼看一整場已錄影直播的送禮榜和完整數字？
開啟重播並選擇 **Whole live** 分頁。它有最終數字、完整的送禮者排名、送禮如何分布、最大的禮物、禮物類型、對戰、遊戲和最活躍的聊天者。在 **Top gifters** 分頁中，從 **Up to this moment** 切換到 **Whole live**，即可看最終排名。

### 為什麼 Top gifters 和 Ranking 不一樣？
它們衡量的東西不同。**Top gifters** 是應用程式自己計算的鑽石數，來自它連線後看到的禮物。**Ranking** 是 TikTok 的排行榜，以 TikTok 的點數計算，可能包含應用程式加入之前的送禮。TikTok 只送出目前的前幾名；應用程式會保留它排過名的每個人。

### 我可以看到每一位正在觀看的人嗎？
沒有任何工具能列出每一位沉默的觀眾。**People** 分頁列出 TikTok 回報的每個人：聊天、送禮、點讚、追蹤、分享、加入或上榜的人。可依 Gifters、Chatters、Followed or shared、Likers 或 Only watched 篩選。

### 我該怎麼從聊天中查一個人？
在聊天中點選或按右鍵他們的名字。選單提供他們的個人檔案、他們的 Gifter profile、他們的留言和禮物，以及 Start watching。

### 我該怎麼標記一個之後要回來看的時刻？
在觀看畫面按 **Mark**，或按 **Ctrl+M**。標記會顯示為該場直播的精彩片段。

### 我該怎麼開啟他們的 TikTok 頁面？
按 **Profile**，或按觀看畫面中的羅盤按鈕。它會在應用程式自己的瀏覽器（**Browse** 頁面）中開啟。

### 我該怎麼讓有人開播時自動開啟觀看畫面？
Settings → Live → **Auto-open live viewer**。用 Overrides 可以只對一個帳號這樣做。

---

## 5. 錄影

### 我該怎麼讓錄影佔用較少空間？
Settings → Live → **Make recordings smaller**。直播結束後，應用程式會以你選的等級重新編碼錄影：Light、Balanced、Strong、Smallest，或用你自己的數字的 Custom。它會使用處理器一段時間，而且在較小的檔案完整產生之前，不會動原錄影。只想對一個帳號這樣做，請在該帳號的 Overrides → Live & recording 中設定。

### 我該怎麼只保留一個帳號最近幾份錄影？
Settings → Live → **Recordings to keep per account**。0 表示全部保留。設為 5 時，每次有新錄影後，第六新和更舊的會移到資源回收筒。每個帳號可以在它的 Overrides 中有自己的數字。

### 我該怎麼錄一場直播？
在觀看畫面按 **Record**。錄影開啟時，按鈕會明顯顯示。再按一次即可停止。

### 我該怎麼自動錄每一場直播？
Settings → Live → **Auto-record lives**。若只想錄某些帳號，請關閉它，並在每個帳號的 **Overrides** 中開啟。

### 錄影存在哪裡？
你的資料夾內的 `Recordings\<username>`。在應用程式中：**Recordings** 頁面列出所有帳號的每一份錄影，帳號自己的 **Recordings** 分頁則列出它自己的。About → Locations 會顯示資料夾。

### 錄影需要什麼？
ffmpeg。如果錄影沒有開始，請執行 `winget install Gyan.FFmpeg`，或在 Settings → Live → **ffmpeg** 中設定路徑。

Microsoft Store 版本自己從不安裝 ffmpeg（Store 應用程式不得下載程式），所以在該版本上，請用上面那一行安裝一次。

### 我該怎麼避免錄影塞滿我的磁碟？
1. Settings → Live → **Maximum recording length** 和 **Stop recording below free space**。
2. [資料管理](#how-do-i-free-up-space)可以移除超過若干天的錄影，或讓錄影保持在某個大小以下。

### 錄影時可以重新啟動應用程式嗎？
可以。從系統匣結束，或更新後重新啟動，會先完成錄影檔。應用程式重新連線時會開始新檔，Replay 會把兩者接在同一條時間軸上。

### 我在哪裡看每一份錄影？
開啟選單中的 **Recordings**（Ctrl+5）：每個帳號的每一份錄影，最新的在前。可依名稱或日期搜尋，或選擇一個帳號。**Play** 會連同聊天和禮物一起開啟它。

### 我怎麼知道錄影有在運作？
Recordings → **Status and missed lives**。卡片用一句話寫出 **Recording**、**Armed** 或 **Not armed**，列出哪些帳號會自動錄影、其他帳號為什麼不會，並顯示錄影磁碟的可用空間。

### 我該怎麼確保一份錄影永遠不會被刪除？
在 **Recordings** 頁面選取它並按下 **Keep for ever**（它也在三個點的選單中，以及帳號的 Recordings 分頁）。不論規則怎麼說，任何清理都不會移除它，也不會移除該場直播的聊天和禮物，而「Recordings to keep per account」會略過它。手動刪除它時，會先用名稱詢問你。

### 我怎麼知道某場直播沒有被錄下？
你會收到一則說明原因的提醒，例如磁碟已滿或找不到 ffmpeg，而且該場直播會列在 **Recordings → Status and missed lives** 和 Dashboard 上。只錄到一部分的直播也會列出，並註明缺少什麼。

### 應用程式昨晚是關著的。我錯過了直播嗎？
應用程式無法知道，所以它會這樣說：你錄製的帳號會在 Recordings → Status and missed lives 下得到一則「may have been missed」備註，附上它關閉的時間。只有在應用程式離開二十分鐘或更久時才會記下，而且不會有提醒。

### 我該怎麼把一份錄影傳到手機上？
在 Recordings 頁面，按該錄影的三個點 → **Send to phone…**，並用已和手機 App 配對、且在同一個 Wi-Fi 上的手機掃描代碼。它會在手機上播放，手機的瀏覽器可以儲存它。該代碼中沒有金鑰，所以未配對的手機會先被要求配對。手機 App 必須是開啟的。

---

## 6. 對戰和遊戲

### 我該怎麼看對戰的比分？
開啟該場直播。當主播在對戰中時，影片上方會出現一條比分條，顯示雙方的分數、剩餘時間和各方的最大支持者。對戰結束時它會顯示結果。

### 團體對戰呢？
比分條把每一隊視為一方，以其主播命名，下方是隊伍總分和每位主播自己的分數。有三位以上的主播或隊伍時，它會變成排名清單。TikTok 在對戰開始時會指出主播的名字，所以如果你在對戰中途加入，未命名的主播會顯示為「Host」並附上其 id 的結尾，直到下一場對戰開始。

### 多人連線直播中的排行是什麼？
當畫面上有好幾個人時，TikTok 會給每個人點數。應用程式把它們顯示為影片上方的排名板：畫面上的每個人，最高的在前，主播有標記。

### 分數會被儲存嗎？
會，連同聊天一起，從 1.4.0 版（對戰）和 1.5.0 版（多人連線點數）開始。Replay 會在播放的那一刻顯示它們，而過去直播的 **Stats** 分頁會列出它的對戰和遊戲。由舊版儲存的直播沒有儲存的分數。

---

## 7. 重播過去的直播

### 我該怎麼重播過去的直播？
1. 開啟 **Live** 並選擇帳號（離線的帳號列在正在直播的帳號下方）。
2. 選擇 **Past lives** 並開啟該場直播：按該列末端的箭頭，或在它上面按兩下。
3. **Replay** 分頁會播放錄影，聊天和禮物與之同步移動。

你也可以在 **Recordings** 頁面開啟一份錄影，或在任何過去的直播上按右鍵並選擇 **Replay with chat and gifts**。

### 我在 Replay 中可以做什麼？
1. 點選任何一行，讓影片跳到那裡。
2. 使用時間軸：紫色是已錄影的部分，黃色標記是最大的禮物，藍色是來賓加入，紅色標記對戰的開始或結束。把游標移到標記附近可以看它是什麼；點選會跳到它稍前的位置。條下方的圖例說明各顏色。
3. 使用與直播相同的分頁。每個分頁都顯示播放那一刻時直播的狀態，所以 Top gifters 和 Ranking 會隨錄影播放而逐漸填滿。
4. 依類型篩選聊天，或搜尋它。
5. 最高可調到 4× 的速度。**Space** 播放和暫停；**Left** 和 **Right** 移動 10 秒。

### 如果直播沒有被錄下呢？
Replay 仍然可用。它會依自己的時間軸逐步顯示聊天和禮物，但沒有影片。

### 一整場直播的送禮榜在哪裡？
開啟過去的直播，點選 Replay 旁邊的 **Gifts** 分頁。**Top gifters** 是第一個表格。在 Replay 本身，**Top gifters** 分頁顯示到播放那一刻為止的排名。

### 我該怎麼直接跳到某份禮物、某位來賓或某個精彩片段？
在過去直播的 **Gifts**、**People** 或 **Stats** 分頁中對它按兩下。Replay 會在那一刻開啟。

### 我該怎麼看過去一場直播的數字？
過去直播的 **Stats** 分頁：直播時間、高峰觀眾、留言、鑽石、預估收入、新粉絲、逐分鐘圖表、對戰、遊戲和精彩片段。

---

## 8. 人物：送禮者、觀眾和粉絲

### 我該怎麼了解一位送禮者的一切？
在任何清單中對他們按右鍵並選擇 **Gifter profile**。它會顯示：

1. 他們的分群（whale、regular、new、lapsed、one-time、occasional），以及他們的送禮是在上升還是在減少；
2. 鑽石、估計價值、排名和占比、他們送過禮的直播場數、每場平均和最大的一份禮物；
3. 他們通常在直播的哪個時段送禮，以及在對戰中或有來賓在畫面上時送了多少；
4. 逐場直播的表格和他們最愛的禮物。

在頂端選擇 **All time**、90、30 或 7 天，或 **One live**；每個數字都會跟著變。

### 我該怎麼看誰是我最大的支持者？
Analytics → Gifters → **Gifters** 列出每位送禮者及其分群和趨勢；可依分群篩選或依名稱搜尋。Gifters → **Supporters** 列出每位送過禮或聊過天的人。

### 我該怎麼看誰送得更多，誰正在流失？
Analytics → Gifters → Gifters 有 **Rising**、**Slipping away** 和 **New gifters** 清單，以及 **Who comes back**：在每場直播的首次送禮者中，有多少人又送了禮。

### 我該怎麼找到不再來的支持者？
Analytics → Gifters → Supporters → **Gone quiet** 列出錯過你最近幾場直播的主要支持者。在 Settings → Insights & clips → **Gone quiet after** 中設定多少場。

### 我該怎麼為一位觀眾寫一則私人備註？
Analytics → Gifters → Supporters → 開啟該觀眾並在備註框中輸入。備註只留在你的電腦上，除非你開啟 **Show notes about viewers in the phone app**（Settings → Phone app）；開啟後，每個與手機 App 配對的人都能讀到。該框會說明是哪一種：「Private note (only on this PC)」，或配對的人可以讀的備註。

### 我該怎麼看一個帳號的粉絲和追蹤中？
開啟該帳號並選擇 **Followers** 或 **Following**。清單一次顯示 100 位，可用 **Show more** 看更多，**Search** 可搜尋整份清單。**No longer listed** 會顯示離開的人。

### 我該怎麼把粉絲匯出到試算表？
開啟帳號 → Followers（或 Following）→ **Export CSV**。

### 為什麼粉絲清單的人數比個人檔案顯示的少？
TikTok 只提供大型清單的一部分，而且每次都是不同的部分。應用程式會保留它拿到的每個人。因此，除非幾乎整份清單都回來了，否則沒有人會被標示為「no longer listed」。

### 我該怎麼開啟某人的 TikTok 個人檔案？
對他們按右鍵並選擇 **View profile**（在應用程式內）或 **Open profile in web browser**。對粉絲或上榜的觀眾按兩下，效果相同。

### 我該怎麼看一個人說過或送過的一切？
對他們按右鍵並選擇 **Find their comments and gifts**。Search 會以該人在每場已儲存直播中的紀錄開啟。

---

## 9. 給主播的數字

這裡的一切都是從應用程式連線過的直播計算出來的。關注你自己的帳號，才能得到你自己的數字。

### 我該怎麼看我的直播整體表現如何？
Analytics → Host → **Scorecard**。它用簡單的句子給出重點、八個關鍵數字（附最近與先前的變化）、一張可在九種指標間切換的逐場直播圖表、一張包含每場直播的表格、觀眾忠誠度和你的對戰紀錄。

### 我該怎麼看一場直播的報告？
Analytics → Host → **Broadcasts** → 點選該場直播；它的報告會顯示在下方。或從 Live → Past lives 開啟。

### 我該怎麼看我收到什麼禮物？
Analytics → Gifters → **Gifts**：總計和價值、送禮榜、禮物類型、最大的禮物、禮物大小、禮物何時到來、連送和送禮者分群。

### 我該怎麼看哪場直播或哪則貼文帶來了粉絲？
Analytics → Audience → **Followers**。每一次增加或減少，都歸功於它之前的最近一場直播或貼文。粉絲清單大約每天重新讀取一次，所以變化只能精確到那個時間範圍內。

### 我該怎麼看一則貼文的表現如何？
Analytics → **Posts**。Scoreboard 會把每則貼文與你的常態水準比較，**Post by post** 顯示單則貼文的曲線。觀看和點讚是隨時間取樣的，所以曲線從你開始的那天起逐漸建立。

### 我該怎麼看哪些來賓有幫助？
Analytics → Audience → **Guests** 把每位來賓在畫面上的時間與同一場直播的其他人比較，並顯示你關注的主播之間共用的觀眾。

### 我該怎麼找到我最佳的開播時間？
Analytics → Host → **Best times**：以週和小時繪成的熱度圖。一個小時至少要有 10 分鐘的直播時間才會計入。

### 我該怎麼在自己的直播中使用 co-pilot？
在 Analytics 按 **Co-pilot**，或按觀看畫面中的眼睛按鈕。一個小視窗會保持在最上層，顯示未回答的問題、回頭的支持者、首次聊天的人和你的目標。回答完後，點選該問題。在 Settings → **Live co-pilot** 中設定你的目標。

### 我該怎麼取得每週摘要？
在 Analytics 按 **Weekly digest** 立即製作。它也會在 Settings → **Weekly digest** 設定的日期和時間製作，標題可以傳到你的手機。

---

## 10. 搜尋

### 我該怎麼在任何已儲存的直播中找到留言、禮物或人？
開啟 **Search**。輸入字詞，然後縮小範圍：

1. 依類型：chat、gifts、follows、guests 或 battles；
2. 依帳號和期間；
3. 依人物（**From**）；
4. 依禮物大小（**Gifts from N diamonds**）。

在結果上按兩下，就會重播那個確切的時刻。**Export CSV** 會儲存結果。

### 我該怎麼找到我所有直播中最大的禮物？
Search → **Gifts** → 設定 **Gifts from 500 diamonds**（或任何大小）。

### 我該怎麼搜尋應用程式注意到的事，而不是別人說過的話？
開啟 **Activity** 並使用它的篩選和搜尋框。在一筆紀錄上按右鍵，選擇 **Replay this moment of the live**。

### 我該怎麼快速跳到某個帳號或頁面？
按 **Ctrl+K** 並輸入。它會找出帳號、觀眾、粉絲、頁面和動作。

---

## 11. 貼文和限時動態

### 我該怎麼自動儲存新貼文？
預設就是開啟的：Settings → Posts → **Auto-download new posts** 和 **Auto-download stories**。限時動態 24 小時後會消失，所以找到的每則限時動態都會被儲存。

### 我該怎麼儲存在我新增帳號之前就存在的貼文？
Settings → Posts → **Download existing posts at first check**，要在新增帳號之前設定。對於已經新增的帳號，請在任何貼文上按右鍵並選擇 **Download all not yet saved**。

### 我該怎麼儲存或開啟單一貼文？
在它上面按右鍵，有 **Open**、**Save a copy to…**、**Show in folder**、**Download now**、**Open in browser tab** 和 **Copy link**。

### 我該怎麼在應用程式內看貼文？
開啟 **Browse**，選擇帳號並點選一支影片。它會在右側的面板中播放。

### 已儲存的貼文在哪裡？
你的資料夾中的 `Downloads\<username>`，或帳號的 **Posts & stories** 分頁。

### 一則貼文相對於我的常態表現如何？
Analytics → Posts → **Scoreboard** 列出每則貼文及其觀看、點讚和點讚率，以及它在 1 小時、24 小時和 7 天後的觀看，各自標示為高於、低於或一般。你的常態是該帳號最近 20 則其他貼文在相同時間點的中間值。請見[貼文：成績單、成長和最佳時間](user-guide.md#posts-scoreboard-growth-and-best-time)。

### 為什麼貼文在 1 小時或 24 小時後的觀看顯示 – 而不是數字？
應用程式大約每小時記下每則近期貼文的觀看，並用那個時刻前後的兩次讀數算出數字。如果那時它沒有在執行，或你新增帳號時貼文已經很舊，就沒有夠近的讀數，所以它顯示 –，而不會猜測。

### 為什麼沒有任何東西被標示為高於或低於？
一則貼文要與至少 5 則在相同時間點有讀數的其他貼文比較。在帳號有這麼多則之前，成績單只顯示數字，不下判斷。可在 Settings → Goals & reports → Analytics 中改變這個 5。

### 一則貼文還在成長，還是已經結束了？
Analytics → Posts → **Growth**。當一則貼文最近 24 小時的讀數使它的觀看增加不到 2% 時，它就算結束了。這個檢視也會顯示已結束的貼文花了多久達到 95% 的觀看，以及最新各則貼文的曲線。

### 「貼文爆紅」提醒是什麼？
一則 1 小時到 3 天之間的貼文，其觀看至少是你的貼文在相同時間點通常觀看的 3 倍。每則貼文只會通知一次，在電腦和你的手機上。可在 Settings → Notifications → **A post is taking off** 中關閉它，或只對一個帳號關閉。可在 Settings → Goals & reports → Analytics → **Posts: taking off means** 中改變這個 3。

### 什麼時候發文最好？
Analytics → Posts → **Best time to post** 把發文的星期幾和時間與 24 小時後的觀看比較。只有在至少兩者各有 3 則貼文時，才會指出最佳的日子或小時；在那之前會說「not enough posts yet」。它顯示的是到目前為止什麼表現好，而不是原因。

---

## 12. 剪輯、短片和匯出

### 我該怎麼從直播中剪一段影片？
Analytics → Host → Broadcasts → 選擇該場直播 → 在精彩片段旁按 **Clip**。該場直播必須有被錄影。在 Settings → Insights & clips 中設定前導和後導時間。

### 帶字幕的剪輯會使用我說的話嗎？
不會。在重播中，**Clip with captions…** 會把該段時間已儲存的聊天燒錄進去，最長十分鐘。應用程式沒有語音轉文字。它需要錄影和 ffmpeg。

### 我該怎麼製作精華集錦？
Analytics → Host → Broadcasts → 選擇該場直播 → **Highlight reel**。它會把最精彩的時刻剪成一支直式影片。在 Settings → Insights & clips 中設定它的長度和字幕。

### 我可以從一場直播匯出什麼？
Analytics → Host → Broadcasts → **Export**：直播報告（HTML）、章節清單、精彩片段標記（CSV）、DaVinci Resolve 標記（EDL）、作為字幕的聊天（SRT），以及聊天和禮物（CSV）。

### 我該怎麼匯出清單？
在應用程式中的任何清單或表格上按右鍵，選擇 **Export this list (CSV)**。整份清單都會儲存，包括「Show more」後面的列。**Copy this list** 會把它放到剪貼簿，可直接貼到試算表。Top gifters、Ranking、People 和 Whole live 的表格也有 **Export** 按鈕。

### 我該怎麼匯出重播的聊天和禮物？
在 Replay 中，對 Chat 清單或 Gifts 清單按右鍵 → **Export this list (CSV)**。每一列有直播中的時間、日期和時間、誰、什麼和鑽石。Chat 清單會匯出它的篩選和搜尋正在顯示的內容。

### 匯出的檔案放在哪裡？
你的資料夾中的 `Exports` 資料夾。匯出完成時，應用程式會開啟該資料夾。

---

## 13. 操作導覽

### 按右鍵會做什麼？
| 在這個上面按右鍵 | 你會得到 |
|---|---|
| 帳號 | Watch、record、past lives、details、posts、followers、insights、gift analysis、profile、copy username、check now、pause |
| 人物 | View profile、open in web browser、copy username、Gifter profile、supporter history、他們的留言和禮物、start watching |
| 過去的直播 | Replay、numbers、gifts、people、own window、exports、show the recording |
| 錄影 | Play with chat and gifts、你的影片播放器、show in folder、send to phone、keep for ever、delete |
| Activity 紀錄 | Replay that moment、該場直播的禮物和人物、開啟貼文或檔案，以及該人和該帳號 |
| 貼文或錄影 | Open、save、download、show in folder |

### 每一列末端的箭頭和三個點是什麼？
箭頭用來開啟該列：它會播放錄影、開啟直播，或跳到那個時刻。按兩下和 Enter 效果相同。三個點會開啟該列的選單，與按右鍵開啟的相同。單擊一下只會選取該列。在 Replay 的聊天和禮物清單中，單擊一下會跳到那個時刻。

### 有哪些鍵盤快速鍵？
| 按鍵 | 作用 |
|---|---|
| Ctrl+K | 跳到任何地方 |
| Ctrl+1 to Ctrl+9 | Dashboard、Live、Browse、Accounts、Recordings、Activity、Analytics、Search、Settings（由上往下的選單） |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs（也是 About 頁面上的一個按鈕） |
| F5 | 立即檢查每個帳號 |
| Ctrl+M | 標記直播中的這個時刻 |
| Space, Left, Right | 在 Replay 中：播放或暫停，後退或前進 10 秒 |
| Ctrl+W | 隱藏視窗 |
| Esc | 關閉 Replay 或個人檔案視窗 |

### 系統匣選單裡有什麼？
在系統匣圖示上按右鍵可看到：開啟應用程式、誰在直播、最近的貼文、立即檢查全部、暫停監控、勿擾、開啟下載、設定、語言和結束。

### 清單停在 100 個人。我該怎麼看其餘的？
按清單下方的 **Show more** 看接下來的 100 位。

### 我該怎麼排序清單？
點選欄標題。再點一次反向排序，第三次回到原來的順序。整份清單都會被排序，包括「Show more」後面的列。

### 我該怎麼把欄或面板拉寬？
拖曳欄標題的邊緣；按兩下可自動調整大小。拖曳兩個面板之間的空隙（清單和它開啟的內容）來調整大小；應用程式會記住你留下的位置。

### 我該怎麼看一個數字背後是什麼？
在該列上按右鍵 → **Details**。對於人物：他們在顯示中的一場或多場直播裡的每份禮物、留言和追蹤。對於禮物類型：誰送的。對於禮物大小區間、精彩片段或對戰：其中的一切。在 Details 中對一列按兩下，可以播放那個時刻。

---

## 14. 儲存空間、清理和隱私

### 我的檔案在哪裡？
About → Locations 列出每個資料夾。預設的資料夾是 `%LOCALAPPDATA%\TTHostKit\Data`；可在 Settings → Storage 中更改。設定存放在 `%APPDATA%\TTHostKit\settings.json`。

### 我該怎麼釋放空間？
1. 開啟 About → **Manage data**（或按 Ctrl+K 並輸入「manage」）。
2. 勾選一種資料，並說明它可以保留多久。你也可以限制錄影佔用的空間。
3. 閱讀 **Would be removed**，然後按 **Clean up now**。

檔案會移到資源回收筒。暫存檔、記錄檔和資料庫項目會被永久刪除。正在寫入的檔案絕不會被動到。

### 我該怎麼自動清理？
在 **Manage data** 中設定規則，按下 **Save these rules**，並開啟 **Automatic clean-up**。在你開啟之前它是關閉的，而且它只移除你儲存的規則所說的東西。

### 我該怎麼只清理一個帳號？
在 Manage data 中，於 **Apply to** 下選擇該帳號。

### 我該怎麼刪除已儲存的聊天？
開啟帳號 → **Chat logs**，選取一個或多個並按 Delete，或用選單移除舊的或全部。它們會移到資源回收筒。移除一場直播的聊天，會把它從 Replay、Search 和 Analytics 中移除。

### 有觀眾要求我移除他們的資料。我該怎麼做？
1. 在任何清單（聊天、送禮者、支持者、粉絲、來賓、搜尋結果）中對他們按右鍵，或按他們那一列的三個點，選擇 **Erase this person's data…**。
2. 閱讀應用程式持有他們的哪些資料：他們的聊天內容和禮物、他們在來賓清單和排名中的位置、他們在粉絲清單中的項目、你關於他們的備註及其先前版本、他們已儲存的圖片。
3. 按下 **Erase**。

它會被永久刪除，而不是移到資源回收筒。其他人的內容完全保持原樣。如果對話框說某場直播仍在進行，請在該場直播結束後再清除一次：進行中直播的聊天不會被動到。

**Do not store this person again** 已替你勾選。勾選後，應用程式會在之後的每場直播、清單和提醒中略過他們。為了認得他們，它保留的是他們 TikTok ID 的加擾標記，而不是他們的名字。直播進行時，他們仍會顯示在直播觀看畫面中；其中沒有任何內容會被儲存。

### 清除一個人之後還留下什麼？
1. 錄影、剪輯、螢幕截圖和卡片。影片或圖片無法把一個人單獨拿掉；如果它顯示了他們，請刪除該檔案。
2. 你匯出的檔案。對話框會告訴你 `Exports` 中有多少檔案提到他們。
3. 其他人在聊天中打的關於他們的內容。
4. 一場直播的總數，例如它的鑽石和留言。它們只是單純的數字。
5. 任何已經送出的東西：報告、Discord 或 Telegram 提醒、為另一台電腦製作的檔案。

`Backups` 中的資料庫副本也會被清理：每日的副本，以及你從另一台電腦匯入檔案時留下的副本（名稱中有「before-import」或「replaced」）。

一個人是以他們的 TikTok ID 找到的，所以顯示名稱相同的其他人絕不會被動到。你關注的帳號不會用這種方式清除：請改為[移除該帳號](#how-do-i-stop-watching-an-account)。

### 我該怎麼再次儲存一個已被清除的人？
對他們按右鍵（在他們所在直播的觀看畫面中），選擇 **Store this person's data again…**。已清除的內容不會回來。

### 每場直播儲存了什麼？
每則留言、禮物、追蹤和分享；每個人的點讚；來賓的變動；對戰和遊戲的分數；TikTok 的排名；隨時間變化的觀眾數；以及在直播間看到的每個人。逐一加入的人不會被儲存，除非你開啟 Settings → Live → **Log viewer joins**。

### 有東西會離開我的電腦嗎？
只有這些：

1. 對 TikTok 的請求；
2. 要加入的直播的使用者名稱，傳給直播聊天程式庫用來開啟聊天的簽署服務（Euler Stream）；
3. 對 GitHub 的更新檢查請求，以及應用程式或其下載工具更新時對 Python 套件索引的請求；
4. 你選擇傳送到 ntfy 的提醒；
5. 你選擇傳送到你自己的 Discord 頻道或 Telegram 聊天的提醒。兩者在你設定之前都是關閉的。

沒有遙測。手機 App 由你自己的電腦提供給你自己的網路，不會向網際網路傳送任何東西。報告、感謝名單或給另一台電腦的檔案，只有在你自己傳送時才會離開。[隱私權頁面](https://tthostkit.github.io/privacy.html)有完整的聲明。

### 我該怎麼把所有東西搬到新電腦？
Settings → Storage → Move to another PC。在舊電腦上製作一個檔案，複製過去，在新電腦上匯入並重新啟動。它只複製一次；不是同步。

### 匯入會與電腦上的內容合併嗎？
不會。它會取代那裡的帳號、直播、貼文、活動和人物，之前會先在 Backups 中保留舊資料庫的副本。已經在那裡的錄影、聊天檔案和貼文絕不會被刪除或覆寫。

### 我搬移的檔案裡有什麼，它是私密的嗎？
資料庫、你的設定、被關注帳號的圖片，以及你勾選的內容：聊天、貼文、錄影。它是沒有密碼的普通 zip 檔，裡面有其他人的名字、留言和禮物，以及你關於觀眾的備註。請保持它的私密，並在搬移後刪除。你的手機配對金鑰、手機 App 的設定和可連線者的清單絕不會在其中；提醒金鑰只有在你勾選時才會。匯入檔案時，那台電腦的手機配對會維持原樣。

---

## 15. 更新

### 我該怎麼更新應用程式？
About → **Check for updates**，然後 **Install update**。你的資料和設定會保留。應用程式也可以自己檢查：Settings → Updates。

### 我怎麼知道更新是真的？
應用程式會替你檢查。每個版本的校驗碼清單都用專案的金鑰簽署；如果清單沒有用它簽署，應用程式就會拒絕該更新，接著再依清單檢查下載的檔案。只要兩項檢查之一失敗，就不會安裝任何東西。這從 2.2.0 版開始：更舊的版本只檢查校驗碼。你自己下載的安裝程式檔不會被任何東西檢查；你可以手動與 `SHA256SUMS.txt` 比對。請見[更新](updating.md)。

### 我該怎麼更新下載工具？
About → **Update download tools**。這能解決 TikTok 更改網站後出現的大多數問題。

### 我是從 Microsoft Store 安裝的。它怎麼更新？
由 Store 更新，就像任何 Store 應用程式。在 Store 版本中，應用程式自己的更新檢查及其下載工具（yt-dlp、gallery-dl）的更新都是關閉的，而 About 會顯示 **Updates come from the Microsoft Store**：Store 規則不允許應用程式下載新程式碼，而且 Store 應用程式的檔案無法被更改。新的下載工具會隨每次 Store 更新一起到來。

### 我可以在 Store 版本和這個網站的版本之間切換嗎？
可以。兩者把設定、錄影和統計放在相同的資料夾，所以任何一個都找得到另一個儲存的東西。移除 Store 版本不會刪除它們。Store 版本由 Microsoft 簽署，所以你安裝它時 Windows 不會顯示藍色警告。

### 我該怎麼看改了什麼？
閱讀[變更紀錄](../CHANGELOG.md)或[版本發布頁面](https://github.com/tthostkit/tthostkit/releases)。

---

## 16. 出問題時

### 我該怎麼檢查一切是否正常？
About → **Test with TikTok**。它會檢查每個帳號，如果有人在直播就連上該場直播，並錄影一小段時間。它需要能連上 TikTok。

### 側邊欄顯示 Offline。我該怎麼辦？
無法連上 TikTok。請連上你的 VPN，或檢查你的 proxy。應用程式會自己重試，並在 TikTok 回應時繼續。

### 它說 TikTok 正在限制檢查。這是什麼意思？
TikTok 暫時回應但沒有資料，通常是因為你的連線送出了太多請求。應用程式會讓這些檢查休息，每次休息更久，然後自己再試。直播、聊天和錄影通常仍可運作。在 Settings → Monitoring 中拉長檢查時間會有幫助。

### 某位來賓顯示為一串數字。為什麼？
TikTok 以使用者 id 傳送來賓。一旦他們聊天、點讚或上榜，名字就會補上，並在之後的直播中被記住。

### 我在哪裡看應用程式正在做什麼？
About → **Open logs**，或在任何地方按 **Ctrl+Shift+G**。檔案在你的資料夾中的 `Logs`；About 上的 **Open log folder** 會開啟它。

### 我該怎麼重設我的設定？
關閉應用程式，重新命名 `%APPDATA%\TTHostKit\settings.json`，然後再啟動應用程式。你的資料不會被動到。

### 我在哪裡回報問題？
[開一個 issue](https://github.com/tthostkit/tthostkit/issues/new/choose)，附上 About 中的版本、你做了什麼、發生了什麼，以及記錄檔的最後幾行。移除任何你不想公開的使用者名稱。更多解法在[疑難排解](troubleshooting.md)。

---

## 17. 關於應用程式

### 它可以關注私人帳號嗎？
不可以。私人帳號會被回報為私人，而且無法讀取它的任何內容。

### 金額數字是精確的嗎？
不是。它是把鑽石乘以你設定的價值，作為估計。TikTok 付給創作者的金額是不同的。

### 這些數字涵蓋整場直播嗎？
它們涵蓋應用程式連線期間看到的內容。在它加入之前，或在它斷線期間的一切都會缺失。

### 這和 TikTok 有關係嗎？
沒有。它是獨立的工具。請負責任地使用，並尊重創作者的權利和隱私。

---

## 18. 擷取和分享

### 我該怎麼對應用程式截圖？
在應用程式的任何視窗按 **Ctrl+Shift+S**，或按側邊欄底部的 **Capture** → **Screenshot**。最前面的視窗會以 PNG 儲存到 `Screenshots/<account>`，並複製到剪貼簿。

### 我該怎麼錄製帶聲音的應用程式？
按 **Ctrl+Shift+R**，或 Capture → **Record**。標題列上會出現一個帶計時器和停止按鈕的紅色小徽章；它不會出現在錄影中。再按一次快速鍵或停止按鈕即可結束。MP4 會儲存在螢幕截圖旁邊。聲音就是電腦正在播放的聲音；用 Capture → **Record sound** 關閉它。

### 我該怎麼用 TikTok 的形狀錄影？
Capture → **Recording shape** → 9:16。若要讓畫面填滿整個框，請先開啟 **Presentation mode**。

### 什麼是簡報模式？
Capture → **Presentation mode**，或 **Ctrl+Shift+P**。側邊欄會消失，文字變大，視窗變成 9:16，所以錄影一開始就是 TikTok 的形狀，在手機上也看得清楚。**Esc** 會離開它。

### 我該怎麼只擷取一個面板？
在任何面板（Top gifters、圖表、成績單）上按右鍵 → **Save as image** 或 **Record this**。螢幕上的其他東西都不會出現在結果中。

### 我該怎麼為我的主要送禮者製作感謝卡？
Analytics → Host → Broadcasts → 選擇該場直播 → **Export** → **Share card** → **Top gifters card**。圖片會被儲存、在預覽中顯示，並連同一份擬好的文案一起複製到剪貼簿。送禮者會連同他們的個人檔案圖片一起出現。

### 還有哪些其他卡片？
**Battle result**、**Live recap** 和 **Milestone**（粉絲里程碑，或新的最高觀眾紀錄）。**Animated card** 會製作短片：排行榜競賽、鑽石計數和對戰比分重播。

### 我該怎麼一次取得一則貼文需要的所有東西？
Export → **End-of-live pack**。一個資料夾，內有回顧卡片、送禮榜卡片、文案，以及在該場直播有被錄影時的精華集錦。

### 我該怎麼改變卡片的大小？
Settings → Capture → **Card size**：9:16 適用於 TikTok、Reels 和 Shorts，1:1 適用於動態貼文，16:9 適用於 YouTube。

### 我該怎麼把我的配色和署名放到所有東西上？
Settings → Capture → **Brand kit**：兩種顏色、你的剪輯署名和文案的主題標籤。每個帳號可以有自己的（Accounts → 該帳號 → 它自己的設定）。該主播的螢幕截圖、面板圖片和錄影會得到一條細條，內有主播的圖片、帳號名稱和你的署名。

### TikTok 安全區指引是什麼？
它標示 TikTok 自己的按鈕和文案在直式影片上的位置。可從 Capture 選單或卡片預覽中開啟。它只是個指引，絕不會出現在已儲存的檔案中。這些區域是近似的：TikTok 沒有公布確切的數字。

### 我該怎麼儲存直播中剛剛發生的時刻？
按 **Ctrl+Shift+L**（Capture → **Save the last 30 seconds**）。它會從正在進行的錄影中剪出最後 30 秒，放進 `Clips/<account>`。該場直播必須正在被錄影；沒有錄影時應用程式會這麼說。長度在 Settings → Capture 中設定。

### 送禮者的圖片從哪裡來？
應用程式在每位送禮者的禮物送達時儲存他們的圖片。對於 1.9.0 版之前儲存的直播，它會嘗試使用 TikTok 當時的連結；那些連結幾天後就會失效，所以較舊的送禮者可能顯示的是一個首字母。

---

## 19. 分析和報告

### Analytics 頁面是怎麼排版的？
頂端有六個視角：**Overview**、**Host**、**Posts**、**Gifters**、**Audience** 和 **Reports**，各自底下有它的檢視。每個檢視的形式相同：問題、一兩句話的答案、重點數字、一張圖表，然後是表格。

### 我在 Analytics 中從哪裡開始？
選一個視角。它會開啟 **Summary**：該視角的重點答案、一張圖表，以及列出每個檢視並說明它講什麼。按 **See more** 或 **Open** 可完整閱讀一個檢視。

### 在小視窗中，有些 Analytics 按鈕不見了。它們去哪了？
放進了列末的 **More**（比較、鑽石的價值、Goal），分頁放進分頁列末的 **More views**，視角則放進 **More lenses**。沒有東西被移除：把視窗拉寬，它們就會回到列上。

### 我該怎麼看一個期間，或比較兩個期間？
在視角旁選擇期間（全部時間、最近 7、30 或 90 天、本月、上個月、今年，或 **Custom dates…** 選任兩個日期）。**Compared with the period before** 會加上每個數字相對於緊接之前那段期間的變化。頁面上的每個檢視都會跟著兩者。

### 我該怎麼看某個期間的送禮，針對一個帳號或全部帳號？
Analytics → Gifters → **Over time**。在列上選擇期間。你會得到依日、週或月（**Steps** 改變分段）的鑽石、價值、禮物和送禮者，每一段的最大送禮者，以及整段期間誰送了禮。**All accounts together** 會把每個帳號加總，底部的兩個表格把你新增的每個帳號並排比較。它計算的是應用程式在連線到每場直播時看到的禮物。

### 我該怎麼設定一顆鑽石值多少？
按 Analytics 列上的鑽石價值按鈕（在窄視窗中它在 **More** 底下）。設定價值和貨幣符號，可套用於每個帳號，或只套用於目前顯示的那一個。同樣兩項也在 Settings → Insights & clips。應用程式中的每個金額數字都使用它們。這是估計：TikTok 實際的付款會有所不同。

### 我該怎麼設定每月目標？
Analytics → **Goal**。設定本月的鑽石和新粉絲。之後 Overview → **Goals** 會顯示你目前的位置、以這個速度本月會在哪裡結束，以及還需要多少場直播。

### 我該努力挽回誰？
Analytics → Gifters → **Win back**：已錯過最近三場或更多場直播的固定送禮者，依他們過去送的量排名。**Lifecycle** 顯示送禮者待多久，以及他們通常何時停止。

### 禮物何時來，對戰價值多少？
Gifters → **Gift timing** 顯示直播中最好的部分，以及在對戰中或有來賓在畫面上時有多少。Host → **Battles** 比較對戰內外每分鐘的鑽石，依對手分類，並列出只在對戰中送禮的送禮者。

### 我的觀眾是在累積還是在流失？
Audience → **Loyalty**：在某一週首次看到的人當中，之後幾週有多少人回來。**Funnel** 顯示有多少觀眾聊天、追蹤和送禮。**New followers** 顯示追蹤的人有多少回來。

### 我該重複什麼，直播該多長？
Host → **What to repeat** 依日子、時段、長度，以及有沒有對戰或來賓，對你的直播排名。**Length** 顯示每分鐘的鑽石在哪裡下滑。

### 人們在聊天中談論什麼？
Host → **Chat topics**：最常使用的字詞（至少有兩個人用過）和被問到的問題，並顯示相對於先前期間正在上升的內容。

### 我該怎麼比較幾位主播？
Reports → **Hosts side by side**：每位被關注的主播一列，以相同的指標呈現，各自使用它自己的鑽石價值。

### 我該怎麼取得可以寄出的報告？
針對一個期間：Reports → **Make the report** 會為列上的帳號和期間開啟一頁報告；**Save as PDF** 會把它存成 PDF。每月報告也會在每月初自動製作（Settings → Goals & reports）。針對一場直播，請見[我該怎麼把一場直播的報告寄給主播？](#how-do-i-send-the-host-a-report-of-one-live)

### 關於不尋常直播的提醒是什麼？
一場直播之後，如果它是紀錄、遠低於你的常態，或在中斷後帶回了一位主要送禮者，應用程式會告訴你。在 Settings → Notifications 中選擇你要收到哪些。

### 這些能回溯多遠，又漏掉什麼？
它們涵蓋該期間內每場已儲存的直播。數字只涵蓋應用程式連線時看到的內容。Loyalty 和 New followers 需要至少兩個不同週的直播才會說出任何結論。

### 我該怎麼感謝在我上一場直播送禮的人？
Analytics → Gifters → **Thank-you list**。它列出最新一場直播的主要送禮者、首次送禮者、回頭的人和新粉絲，並有三個 **Copy** 按鈕：一段給文案的短文字、一段給置頂留言的較長文字，以及單純的 @帳號。Dashboard 的 **Supporters to thank** 也有快速複製。應用程式不會發佈任何東西；由你貼上。

### 我每個月賺了多少？
Analytics → Reports → **Income by month**：每個月的直播、小時、鑽石及其估計價值，如果開啟了實拿金額，還有平台的分成和經紀公司的費用。可存成試算表或可列印的頁面。這是依應用程式看到的禮物所做的估計，不是 TikTok 的付款；最後一欄計算應用程式只看到一部分的直播。

### 我可以匯入我在 TikTok Studio 的數字嗎？
可以，從檔案。從 TikTok Studio 的分析頁面下載 CSV 或 XLSX，然後 Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**。請檢查預覽：應用程式是在沒有 TikTok 檔案樣本的情況下寫成的，所以它會顯示每一欄，並在儲存任何內容之前詢問每一欄是什麼。匯入的數字會標示為匯入，**Remove imported numbers…** 可以把它們再移除。請見[指南](user-guide.md#numbers-from-tiktok-studio)。

---

## 20. 直播輔助和主播工具

### 為什麼某個帳號的粉絲沒有同步，我該怎麼看它在做什麼？
開啟帳號 → Followers。人數下方那一行會說明正在發生什麼：正在讀取（附旋轉圖示、累計數字和進度條）、下次讀取何時到期，或它為什麼在等待（無法連上 TikTok、TikTok 正在限制清單讀取、監控已暫停、清單已關閉或為私人）。清單預設每天重新讀取一次；**Sync** 會立即讀取。任何檢查進行時，側邊欄和帳號標頭會顯示相同的內容。

### 我該怎麼在直播間人數變少時收到警告？
co-pilot 的 **Alerts** 面板會在觀眾或聊天速率在設定的時間內下降設定的比例時警告。Settings → Live helpers → Drop alerts 設定比例、時間、警告後的安靜期，以及要監看觀眾、聊天或兩者。

### 我怎麼知道主要支持者何時到來？
當你所選分群中的某人加入或第一次發言時，co-pilot 會說一次，可選擇附帶聲音。Settings → Live helpers → Supporter arrives。TikTok 不會傳送大型直播間中的每一次加入，所以到來可能改為在他們的第一則留言或禮物時顯示。

### 對戰條下方的那一行是什麼？
差距、雙方各自的得分速度，以及你每分鐘需要多少才能追平。最後幾秒會被強調顯示。Settings → Live helpers → Battles 設定那個時間窗口的長度。

### 每場直播之後我會得到什麼？
一份摘要：最精彩的時刻、觀眾減少最多的時候、你的主要送禮者中的任何新面孔，以及最多五項建議。它會儲存在 Exports 並顯示在 Activity 上。Settings → Live helpers → After a live。

### 我該怎麼把目標進度條、排行榜或最近的禮物放進 OBS？
Settings → Live helpers → **Overlays for OBS**，然後重新啟動應用程式。開啟 `http://127.0.0.1:8765/` 查看位址（目標進度條、排行榜、最近的禮物、投票和得主），並把其中一個加為 Browser source。它們只能在這台電腦上使用，並使用你的品牌顏色。

### 我該怎麼看在扣除平台和經紀公司之後我留下多少？
Settings → Goals & reports → Take-home：設定平台的分成和經紀公司的費用。之後 Analytics → Overview 會在估計價值旁邊顯示實拿金額。

### 直播目標可以自己往上調嗎？
可以。Settings → Goals & reports → 「Raise the live goal when it is reached」，可設定級距和選用的上限。

### 我該怎麼傳訊息給一位沉默的支持者？
對他們按右鍵 → **Copy a message for them**。你自己的範本會被填好並複製；貼到你想傳送的地方。應用程式不會傳送任何東西。

### 貼文會帶動下一場直播嗎，間隔多久最好？
Analytics → Posts → **Posts and lives** 把每則貼文之後的直播與你的常態比較，並顯示發文和開播之間哪個間隔效果最好，以及它依據多少則貼文。

### 我該怎麼把自己和另一位主播比較？
Analytics → Reports → **Rival**。在 Settings → Goals & reports 中選擇對手，或留空，就用與你共享最多觀眾的被關注主播。它也會列出他們從未在你的直播中出現過的送禮者。

### 預測是什麼？
Analytics → Overview → **Forecast** 依你最近的直播，估計你打算開播的那些時段的鑽石，並附一個可能的範圍。這是估計，不是承諾。

### 我該怎麼在 co-pilot 中隱藏垃圾訊息並標記字詞？
Settings → Live helpers → Spam and warn words。重複太多次的訊息會被排除在清單之外。「My warn words」是你自己的清單；它與 TikTok 的規則無關。

### 什麼是管理員檢視？
沒有金額數字的 co-pilot，給在直播間幫忙的人。你也可以選擇它顯示哪些面板。

### 應用程式可以在我直播時朗讀禮物嗎？
可以，在該場直播的 co-pilot 開啟期間。點選 co-pilot 中的喇叭按鈕。選擇要朗讀什麼，以及值得念一行的最小禮物。只有你的電腦聽得到；不會向直播傳送任何東西。關閉 co-pilot 就會停止。沒有安裝語音的電腦會改播短音效。

### 我該怎麼辦一場公平的抽獎？
Co-pilot → Giveaway。設定規則，大聲念出來，然後按 Draw。得主由電腦的安全隨機來源選出。「Copy proof」會給出時間、規則、有多少人參加和得主。重抽會被記錄為重抽。

### 應用程式可以在聊天中發佈投票或得主嗎？
不可以。應用程式只讀取直播。Poll 分頁會顯示一行供你大聲念出，然後從聊天中每人計一票，持續到 co-pilot 開著且投票在進行的期間。

### 我該怎麼在我計畫好的直播前被提醒？
Co-pilot 選單 → **Before you go live…**，或帳號 Live 頁面上的 **Before you go live** 按鈕 → Weekly plan。新增你的時段。提醒會在 15 分鐘前到來；可在「Remind me」旁更改。它只有在應用程式執行時才會到來。

### 其他工具可以對大額禮物做出反應嗎？
Settings → Live helpers → Gift-tier triggers。當禮物達到某個級別時，會在資料夾中的 `Triggers/events.jsonl` 寫入一行，並在覆蓋層開啟時送到 `/api/events`。只限這台電腦。

---

## 21. 團隊協作

### 我該怎麼讓協助者使用手機 App？
Settings → Phone app → **People who can connect**。輸入他們的名字，選擇 **Full access** 或 **View only**，然後按 **Add a person**。會顯示一次連結和代碼：他們掃描代碼，或你把連結傳給他們。他們必須和電腦在同一個網路上。不要把你自己的代碼給任何人。請見[與協助者分享](phone.md#share-it-with-helpers-a-link-for-each-person)。

### 僅檢視的協助者能看到什麼？
完整存取的人能看到的一切：直播、聊天、禮物、支持者、錄影、分析和交接備註。僅檢視限制的是一個人能改變什麼，而不是能看到什麼。他們不能暫停、錄影、新增帳號，也不能寫備註，除非你允許。

### 誰能讀到我關於觀眾的備註？
只有你，在電腦上，直到你開啟 Settings → Phone app → **Show notes about viewers in the phone app**。它預設是關閉的。一旦開啟，每個與手機 App 配對的人都能讀到，而完整存取的人可以寫。帳號上的交接備註則不同：每個配對的人永遠都能讀到。

### 我該怎麼停止某一位協助者？
Settings → Phone app → People who can connect → 他們名字旁的垃圾桶。他們的連結會失效，而他們已開啟的手機會在幾秒內被切斷。其他人不受影響。**New link** 會給他們一個新連結，並結束舊的。

### 我該怎麼把一場直播的報告寄給主播？
開啟過去的直播並按 **Report**（或 Analytics → Host → Broadcasts → Export → **Report to send to the host…**）。Save HTML 會給出一個可在任何瀏覽器中開啟並可列印成 PDF 的檔案；Copy text 則給出適合聊天 App 的相同內容。它會寫出觀眾和他們的禮物，所以只傳給應該看到的人。

### 提醒可以傳到我團隊的 Discord 或 Telegram 嗎？
可以，用你自己的 Discord webhook 或 Telegram bot：Settings → Notifications → Alerts for a team。貼上 Discord webhook 連結，或 Telegram bot token 和聊天 ID，開啟並傳送測試。在 Events 表中選擇哪些提醒送到那裡。

### Discord 或 Telegram 提醒會傳送什麼，誰會看到？
只有你勾選的提醒的文字：帳號、發生了什麼，有時還有觀眾的名字或話語。它會傳到 Discord 或 Telegram，該頻道或聊天中的每個人都能讀到。頻道關閉時不會傳送任何東西。

### 我的 Discord webhook 連結或 Telegram bot token 在應用程式中安全嗎？
它存放在這台電腦上的設定檔中，輸入時是隱藏的，而且絕不寫入記錄檔。應用程式只把它傳給 Discord 和 Telegram 自己的位址。把它當成密碼；如果外洩，請刪除該 webhook 或撤銷該 token。

### 團隊應該約定什麼？
誰可以看到觀眾的名字和禮物、報告和提醒傳到哪裡，以及誰在使用後刪除檔案。[團隊使用時的隱私](phone.md#part-3-privacy-when-a-team-uses-it)有一份簡短的清單。
