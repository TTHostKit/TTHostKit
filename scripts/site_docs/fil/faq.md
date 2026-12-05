# FAQ: paano ba…?

Maiikling sagot, nakagrupo ayon sa gusto mong gawin. Sinasabi ng bawat isa kung saan magki-click.

May tatlong bagay na gumagana halos kahit saan at sulit munang matutuhan:

1. **Ang arrow at ang tatlong tuldok** sa dulo ng isang row: binubuksan ng arrow ang row, binubuksan ng mga tuldok ang menu nito. Ang right-click ay nagbubukas ng parehong menu.
2. **Ctrl+K** ay tumatalon sa kahit anong account, viewer, follower, page o aksyon sa pag-type ng ilang letra.
3. **I-hover** ang kahit anong button o setting para sa isang linyang tip.

## Mga nilalaman

1. [Pag-set up](#1-getting-set-up)
2. [Mga account](#2-accounts)
3. [Mga alerto](#3-alerts)
4. [Panonood ng live](#4-watching-a-live)
5. [Pagre-record](#5-recording)
6. [Mga battle at laro](#6-battles-and-games)
7. [Pag-replay ng nakaraang live](#7-replaying-a-past-live)
8. [Mga tao: gifter, viewer at follower](#8-people-gifters-viewers-and-followers)
9. [Mga numero para sa mga host](#9-numbers-for-hosts)
10. [Paghahanap](#10-searching)
11. [Mga post at story](#11-posts-and-stories)
12. [Mga clip, reel at export](#12-clips-reels-and-exports)
13. [Paglilibot sa app](#13-getting-around)
14. [Storage, paglilinis at privacy](#14-storage-clean-up-and-privacy)
15. [Mga update](#15-updates)
16. [Kapag may problema](#16-when-something-is-wrong)
17. [Tungkol sa app](#17-about-the-app)
18. [Pag-capture at pagbabahagi](#18-capturing-and-sharing)
19. [Analytics at mga ulat](#19-analytics-and-reports)
20. [Mga katulong sa live at tool para sa host](#20-live-helpers-and-host-tools)
21. [Pakikipagtulungan sa isang team](#21-working-with-a-team)

---

## 1. Pag-set up

### Paano ko ito i-install?
Pinakamadaling paraan: i-download ang [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), buksan ito at pindutin ang **Install**. Magpapakita ang Windows ng asul na babala dahil hindi naka-sign ang file gamit ang bayad na certificate: i-click ang **More info**, pagkatapos ang **Run anyway**.

O i-paste ito sa PowerShell at pindutin ang Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Ini-install nito ang app, naglalagay ng icon sa desktop at sa Start menu, at sinisimulan ito. Tingnan ang [Getting started](getting-started.md).

### Magagamit ko ba ito sa Mac?
Oo, bilang **beta na hindi pa nasusubukan sa totoong Mac**. Ginawa at sinubok lamang ito sa mga Mac machine ng GitHub, kaya pakiulat kung ano ang mapapansin mo. Buksan ang **Terminal**, i-paste ang linyang ito at pindutin ang Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Inilalagay nito ang TT HostKit sa Applications folder ng sarili mong user, kung saan ito makikita ng Launchpad at Spotlight. Hindi ito humihingi ng password at walang ibang ini-install. Patakbuhin muli ang parehong linya para mag-update. Para alisin ito, idagdag ang ` -s -- --uninstall` sa dulo ng linya; mananatili ang iyong mga recording, data at setting.

Ano ang kaiba sa Mac:

- Nasa **menu bar** ito sa itaas ng screen, hindi sa tray.
- May pamagat, teksto at tunog ang mga alerto, pero walang button o larawan, at inililista sila ng Mac sa ilalim ng "Script Editor". Maaaring hilingin ng unang alerto na payagan mo ang mga notification.
- Kailangan ng pagre-record ang **ffmpeg**, na hindi ini-install para sa iyo. Gamit ang Homebrew: `brew install ffmpeg`.
- Ang mga recording ng app mismo ay may tunog lamang ng mga player ng live, replay at post.
- Sa unang pag-record mo ng app, hihilingin ng Mac na payagan ang TT HostKit na mag-record ng screen: payagan ito sa System Settings → Privacy & Security → Screen Recording, pagkatapos simulan muli ang recording.
- Para sa mga Intel Mac ang build. Pinapatakbo ito ng Apple-silicon Mac sa pamamagitan ng Rosetta, na iniaalok ng Apple na i-install.
- Ang **Start with Windows** ay tinatawag na **Start at login**.

### Dalawa ang "TT HostKit" icon ko sa Desktop, o walang ginagawa ang icon. Bakit?
Ibinabahagi ng OneDrive ang iyong Desktop sa pagitan ng mga PC mo. Ang icon na ginawa sa isang PC ay tumuturo sa mga file ng PC na iyon, kaya wala itong ginagawa sa kabila. Mula sa bersyon 2.0.6, hindi ginagalaw ng installer ang icon ng kabilang PC at binibigyan ang bawat PC ng sarili nito, na pinangalanang **TT HostKit (pangalan ng PC)**. Gamitin ang may pangalan ng PC na ito, o ang entry sa Start menu, na hindi kailanman ibinabahagi.

### Kailangan ko ba ng TikTok account?
Hindi. Gumagana ang lahat sa mga public na page nang hindi nagla-log in. Opsyonal ang pag-sign in; tingnan ang [Paano ako magsa-sign in sa TikTok?](#how-do-i-sign-in-to-tiktok)

### Paano ko ito pasisimulan kasabay ng Windows?
Settings → General → **Start with Windows**. Ang **Start minimised to tray** ang magpapasya kung bubukas ang window o tahimik itong magsisimula sa tray. Gumagana ito pati sa kopya mula sa Microsoft Store.

### Paano ko ito patatakbuhin kahit isara ko ang window?
Settings → General → **Close button hides to tray**. Kapag naka-off ito, ang pagsara ng window ay magpapahinto sa app. Para umalis mula sa tray, i-right-click ang tray icon at piliin ang **Quit**.

### Paano ako lilipat sa pagitan ng dark at light?
I-click ang **Light** o **Dark** sa ilalim ng sidebar, o piliin ang Settings → General → **Theme**.

### Magagamit ko ba ang app sa wika ko?
Oo, kung isa ito sa 26: English, Gujarati, Nepali, Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu at Vietnamese. Piliin ito sa isa sa tatlong lugar:

1. ang unang screen ng setup, sa unang pagsisimula ng app;
2. Settings → General → **Language**;
3. i-right-click ang tray icon → **Language**.

Agad na nagbabago ang app, nang hindi nire-restart, at sumusunod ang phone app. Ang Arabic at Urdu ay nakaayos mula kanan pakaliwa. Sumusunod sa wika ang mga petsa, numero at plural. Ang window na bukas na nang mag-isa, gaya ng replay o ng co-pilot, ay magpapakita ng bagong wika kapag binuksan mo itong muli. Tingnan ang [Language](user-guide.md#language) sa user guide.

### Paano ako babalik sa English?
Pindutin ang button na may markang **English** sa tabi ng listahan ng Language (Settings → General, o ang unang screen ng setup). Laging nakasulat ito sa English, na may globo. O i-right-click ang tray icon → **Language** → **English**, ang unang entry.

### Mali ang isang salin. Paano ko ito aayusin?
Ang mga salin ay ginawa ng makina at hindi pa nababasa ng native speaker ng bawat wika, kaya malugod ang mga pagwawasto. Dalawang paraan:

1. [Magbukas ng issue](https://github.com/tthostkit/tthostkit/issues) na may wika, ang teksto ayon sa ipinapakita ng app, kung nasaan ito, at kung ano ang dapat nitong sabihin.
2. Ikaw mismo ang magbago: bawat wika ay isang file, `tthostkit/locale/<code>.json`, kung saan katabi ng bawat tekstong English ang salin nito. Itama ang teksto at magbukas ng pull request. Nasa [Ang app sa ibang mga wika](translating.md#8-translating-a-language) ang mga hakbang at tuntunin, gaya ng pag-iwan sa bawat `{placeholder}` kung ano ito.

### Bakit English pa rin ang ilang teksto?
May ilang bagay na sadyang iniwan sa English o ayon sa pagkadating:

1. **Chat, mga pangalan, pangalan ng gift at pamagat ng live** ay ipinapakita ayon sa pagpapadala ng TikTok. Hindi isinasalin ng app ang isinulat ng mga tao, at nananatili ang sarili mong mga tala ayon sa pagkaka-type mo.
2. **Ilang button ng system mismo**, gaya ng Yes, No at Cancel, ay nananatiling English.
3. **Mga keyword na tina-type mo.** Kapag hinihiling ng isang setting na mag-type ka ng keyword mula sa ipinapakitang listahan, ang keyword ay ang salitang English na ipinapakita: ang mga iyon lamang ang nauunawaan ng app.
4. **Ang mga pangalang** TT HostKit, TikTok, Discord, Telegram, ntfy at ffmpeg, at mga pangalan ng file at folder.
5. **Ang website, ang tulong na ito at ang installer** ay English lamang.
6. **Mga lumang entry.** Ang alertong nasa Activity na ay nananatili sa wikang pagkakasulat nito.

Kung isang buong pangungusap ng app mismo ay English habang nakasalin ang iba, nawawala ang salin na iyon o tinanggihan dahil may mali: pakiulat ito [dito](https://github.com/tthostkit/tthostkit/issues).

### Paano ko itatago o ipi-pin ang sidebar?
I-click ang pin sa itaas ng sidebar. Kapag hindi naka-pin, lumiliit ito sa mga icon at bumubukas kapag nag-hover ka.

### Napakaraming setting. Alin ang mahalaga?
Buksan ang Settings → **Essentials**: ang dalawang dosenang kailangan ng karamihan, sa isang page. Ang iba ay nasa sarili nilang seksyon sa ilalim ng **Advanced**. Sinusuri ng search box ang bawat setting at sinasabi kung ilan ang nakita.

### Paano ko itatago ang mga bahagi ng app na hindi ko ginagamit?
Settings → Essentials → **Show these areas**. I-off ang Browse, Analytics, Search, Activity, Recordings o ang live co-pilot at aalis ito sa menu. Walang binubura; i-on itong muli anumang oras.

### Paano ko makikitang muli ang first-run setup?
Settings → Essentials → **Run setup again**, sa ilalim ng page. Binabago nito ang parehong mga setting ng Settings page.

### Sa pamamagitan lang ng VPN gumagana ang TikTok para sa akin. May kailangan ba akong i-set?
Ikonekta ang VPN at gagamitin ito ng app. Kung proxy ang gamit mo, ilagay ito sa Settings → Network → **Proxy**. Kapag hindi maabot ang TikTok, sasabihin ng sidebar ang **Offline** at maghihintay ang mga check sa halip na pumalya.

### Paano ako magsa-sign in sa TikTok?
1. Pumunta sa Settings → **TikTok account** at pindutin ang **Sign in to TikTok**.
2. Mag-sign in sa sariling page ng TikTok, na bubukas sa loob ng app. Hindi nakikita o iniimbak ng app ang password mo.
3. Opsyonal: i-on ang **Use my sign-in for checks** para gamitin ng mga download at check ang session mo.

Mag-sign out muli mula sa parehong lugar.

---

## 2. Mga account

### Paano ko makikita ang isang account lang sa lahat ng dako?
Piliin ito sa account switch sa itaas ng kahit anong page, sa tabi ng Back. Isang account na lang ang ipapakita ng bawat page hanggang pindutin mo ang **✕** sa tabi ng switch o piliin ang **All accounts**. Dumarating pa rin ang mga alerto para sa bawat account. Tingnan ang [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### Paano ako magdaragdag ng account na babantayan?
1. Buksan ang **Accounts** at pindutin ang **Add account**.
2. I-paste ang isang @username o link ng profile. Maaari kang mag-paste ng marami nang sabay.

Mga username at link ng TikTok profile lamang ang tinatanggap. Habang nagpa-paste ka, sinasabi ng kahon kung aling mga account ang idaragdag nito at aling mga piraso ang hindi username. Tahimik ang unang check: itinatala ang mga umiiral na post, hindi ina-anunsyo.

### Paano ko mapapanatili ang isang account sa itaas ng bawat listahan?
Buksan ito at pindutin ang **Pin**, o i-right-click ito → **Pin to the top of every list**. Nauuna ang mga naka-pin na account sa bawat listahan ng mga account. Ang **Unpin** ay mula sa parehong mga lugar.

### Paano ako magdaragdag ng taong nakikita ko sa isang listahan?
I-right-click sila kahit saan (isang gifter, follower, guest, pangalan sa chat) at piliin ang **Start watching this account**.

### Paano ko ititigil ang pagbabantay sa isang account?
1. Para i-pause ito, buksan ang account at i-off ang **Monitoring**, o i-right-click ito at piliin ang **Pause monitoring**.
*Binago sa 2.3.1 (5 Disyembre 2026): nasa ilalim na ngayon ng **More** → **Stop watching and remove…** sa account ang basurahan.*

2. Para alisin ito, buksan ang account at pindutin ang bin icon. Binibilang ng kahon ang mga naka-save nitong file; lagyan ng tsek ang **Also remove its library** at mapupunta sila sa Recycle Bin. Ang folder na may mga recording na minarkahang Keep for ever ay nananatili kung nasaan ito.

### Paano ko susuriin ang isang account ngayon din?
Buksan ito at pindutin ang **Check now**, o i-right-click ito at piliin ang **Check now**. Sinusuri ng **F5** ang bawat account.

### Paano ko bibigyan ang isang account ng sarili nitong mga setting?
*Binago sa 2.3.1 (5 Disyembre 2026): nasa ilalim na ngayon ng **More** sa account ang **Overrides**, dito at sa mga sagot sa ibaba.*

Buksan ang account at pindutin ang **Overrides**. Maaari mong itakda ang sarili nitong oras ng check, recording, download at alerto. Ang mga setting na may markang **per account** sa Settings page ang maaari mong i-override.

### Paano ko makikita ang kasaysayan ng follower ng isang account?
Buksan ang account. Nasa tab na **Overview** ang chart ng follower; piliin ang 24 oras, 7 araw, 30 araw o lahat.

### Bakit "Issue" ang ipinapakita ng isang account?
Buksan ito at basahin ang linya sa ilalim ng mga button. Karaniwang dahilan ang maling username, account na naging private o inalis, o pansamantalang paglilimita ng TikTok sa mga check. Tingnan ang [Kapag may problema](#16-when-something-is-wrong).

---

## 3. Mga alerto

### Paano ko papatayin ang mga alerto para sa isang account?
Accounts → piliin ang account → **Overrides** → **Notifications** → gawing Custom ang **Alerts on** at i-off ito. Lumalabas pa rin ang account na iyon sa Activity; humihinto lang ang mga pop-up at alerto sa telepono.

### Paano ko bibigyan ang isang account ng sarili nitong tunog ng alerto?
Accounts → piliin ang account → **Overrides** → **Notifications**. Gawing Custom ang **Which sound** at pumili ng tunog ng Windows, **My own sound file** (isang .wav na pipiliin mo sa ilalim) o **No sound**. Pinapatugtog ito ng **Hear its alert** sa itaas. Ang tunog para sa lahat ng iba ay nasa Settings → Notifications.

### Paano ako makakakuha ng mga alerto sa telepono ko?
1. I-install ang libreng **ntfy** app mula sa Play Store o App Store.
2. Sa Settings → **Notifications**, i-scan ang QR code gamit ang telepono mo at i-tap ang Subscribe.
3. I-on ang **ntfy push to phone** at pindutin ang **Send test to phone**.

Kung hindi dumating ang test, tingnan ang [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### Magagamit ko ba ang TT HostKit sa telepono ko?
Oo, sa home Wi-Fi mo. Settings → **Phone app** → i-on ang **Phone app**, pagkatapos itutok ang camera ng telepono mo sa code at buksan ang link. Ipinapakita ng browser ng telepono mo kung sino ang naka-live, bawat naka-save na live kasama ang recording at chat nito, mga gifter at analytics, at puwede itong magsimula ng recording. Walang ini-install at walang pumupunta sa internet. Ang hakbang-hakbang na gabay ay [TT HostKit on your phone](phone.md#part-2-the-phone-app).

### Hiwalay na app ba ang phone app? Mabubuksan ko ba ito sa tablet o sa ibang computer?
Kasama ito ng app sa PC mo, hindi hiwalay na app: ang PC ang nagbabantay at nagre-record, at ipinapakita lamang ito ng kasama. Isa itong web page na inihahain ng PC mo, kaya mabubuksan ito ng kahit anong modernong browser sa home network mo. Sina-scan ng tablet ang code gaya ng telepono. Sa ibang computer, pindutin ang **Copy link** sa Settings → Phone app, ipadala sa sarili ang link, at buksan doon. Tingnan ang [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Paano ako mag-pair ng telepono?
1. Settings → **Phone app** → i-on ang **Phone app**. Kung magtanong ang Windows Firewall, payagan ito sa mga **Private** network.
2. Ilagay ang telepono sa parehong Wi-Fi ng PC.
3. Itutok ang camera ng telepono sa code sa page na iyon at i-tap ang link.

Para ilagay ito sa home screen: sa Chrome i-tap ang **⋮** → **Add to Home screen**; sa Safari i-tap ang **Share** → **Add to Home Screen**.

### Hindi mabuksan ng telepono ko ang phone app. Bakit?
Halos laging isa sa tatlong bagay: nasa mobile data o guest Wi-Fi ang telepono sa halip na sa Wi-Fi ng PC; hinaharang ito ng Windows Firewall (payagan ang **Python** sa mga **Private** network); o itinatago ito ng VPN sa PC mula sa home network mo (i-on ang "allow local network access" ng VPN). Nasa [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong) ang bawat kaso at ang ayos nito.

### Mabubuksan ba ng iba ang phone app ko?
Sa pamamagitan lamang ng pairing key, at mula lamang sa sarili mong network. Nasa loob ng code na ini-scan mo ang sarili mong key: huwag magbahagi ng litrato nito. Kung maaaring nalantad ito, pindutin ang **New key** sa Settings → Phone app: sarili mong code lang ang binabago nito, kaya ini-scan ng mga telepono na naka-pair dito ang bago, at nananatili ang sariling link ng mga taong idinagdag mo. Para papasukin ang isang katulong, huwag ibigay ang code mo: [bigyan sila ng sarili nilang link](#how-do-i-let-a-helper-use-the-phone-app). Hindi makakabura ng kahit ano ang phone app, at kapag naka-off ang **Let the phone make changes** ay makakatingin lang ito.

### Paano ko ire-replay ang isang live sa telepono ko?
Sa phone app buksan ang **Replays**, i-tap ang live na may markang **Recorded**, at pindutin ang play. Kasabay ng video ang pag-scroll ng chat, mga gift at battle; i-tap ang kahit anong linya, highlight o guest para tumalon doon. Napapatugtog sa telepono ang mga recording na naka-save bilang MP4.

### Paano ko pipiliin kung ano ang aabisuhan sa akin?
May row ang Settings → Notifications para sa bawat uri ng pangyayari, na may isang switch para sa mga pop-up ng Windows at isa para sa telepono mo. Ang mga pangyayari ay: nag-live, natapos ang live, bagong post, bagong story, sumali ang guest, ang binabantayang account ay guest sa iba, may binabantayang tao na namataan sa audience, may keyword na nasabi sa chat, nagbago ang nickname, bio o avatar, milestone ng follower, tapos na ang recording, live na hindi na-record, post na sumisikat, nakaplanong live na malapit nang magsimula, na-download ang post, paulit-ulit na error, update ng app, lingguhang digest. Ang ilang row ay nasa ilalim ng **Advanced** sa page na iyon.

### Paano ko patatahimikin ang mga alerto nang ilang sandali?
I-click ang **Quiet** sa ilalim ng sidebar, o i-right-click ang tray icon at piliin ang **Do not disturb**. Nagpapatuloy ang mga check; ang mga alerto lang ang humihinto.

### Paano ako makakakuha ng alerto kapag may nasabing salita sa chat ng live?
Settings → Live → **Chat keywords to alert on**. Maglagay ng mga salita na pinaghihiwalay ng kuwit, halimbawa ang pangalan mo o "collab". Gumagana rin ang kuwit ng keyboard na Japanese, Chinese, Arabic o Urdu gaya ng karaniwang kuwit.

### Paano ako makakakuha ng alerto kapag may isang partikular na tao na lumitaw sa live ng iba?
Settings → **Guests & audience** → **Extra people to spot**. Ilagay ang kanilang mga @username. Awtomatikong namamataan ang mga taong binabantayan mo na. Nakikita ng app ang mga taong nagcha-chat, nagbibigay ng gift, nagla-like, nagfo-follow, nagshe-share o may ranggo; hindi nito nakikita ayon sa pangalan ang mga tahimik na viewer maliban kung iulat ng TikTok na sumali sila.

### Paano ako makakakuha ng alerto kapag may sumali sa live bilang guest?
Awtomatikong natutukoy ang mga guest ng mga binabantayang host. Para maabisuhan sa bawat guest, i-on ang Settings → Guests & audience → **Alert on every guest**.

### Paano ko babaguhin kung gaano kabilis nito napapansin ang mga bagay?
*Itinama noong 5 Disyembre 2026: mula sa bersyon 2.2.1, bawat minuto na sinusuri ang mga live bilang default, hindi bawat 2 minuto gaya ng sinasabi ng susunod na linya.*

Settings → **Monitoring**. Bilang default, sinusuri ang mga live bawat 2 minuto, ang mga profile bawat 15, ang mga post bawat 20 at ang mga story bawat 30. Ang mas maiikling oras sa maraming account ay may panganib na limitahan ka ng TikTok.

Sa paligid ng oras ng araw kung kailan karaniwang nag-la-live ang isang account (mula kalahating oras bago hanggang isang oras pagkatapos, ayon sa mga live nito sa nakaraang apat na linggo), dalawang beses na mas madalas ang mga live check nito, hindi kailanman mas madalas kaysa bawat 30 segundo. I-off ito sa Settings → Monitoring → **Check more often near usual live times**. Ang isang bigong pagtingin sa live ay inuulit pagkalipas ng 15 segundo; pagkatapos ng paulit-ulit na pagkabigo, 10 minuto ang pinakamahabang paghihintay. Habang hindi talaga maabot ang TikTok, sinusubukan ng app ang koneksyon bawat 20 segundo.

**Nagbago ang mga interval ko pagkatapos mag-update sa 2.2.1.** Kung saan ang mga setting mo ay may lumang default pa (120 segundo para sa mga live, 3600 segundo para sa pinakamahabang paghihintay, 60 segundo para sa pagsubok ng koneksyon), minsang lumipat sila sa mga bago. Ang halagang ikaw mismo ang pumili ay hindi ginalaw, at maaari mong ibalik ang mga lumang halaga sa Settings → Monitoring.

### Walang pop-up sa Windows. Bakit?
Tingnan ang Windows Settings → System → Notifications → TT HostKit, at i-off ang Do Not Disturb o Focus. Pagkatapos pindutin ang **Test Windows toast** sa Settings → Notifications.

---

## 4. Panonood ng live

### Paano ako manonood ng live?
1. Buksan ang **Live**. Nasa itaas ng listahan ang mga naka-live.
2. Mag-click ng isa. Tumutugtog ang video sa kaliwa na may mga tab sa kanan.

Lumalabas din ang button na **Watch** sa Dashboard, sa alerto, at sa bawat right-click menu habang may naka-live.

### Ano ang mga tab sa tabi ng video?
| Tab | Ano ang ipinapakita |
|---|---|
| Chat | Mga komento, gift, follow at pagsali habang nangyayari |
| Gifts | Bawat gift, pinakabago muna |
| Top gifters | Lahat ng nagbigay ng gift mula nang kumonekta ang app, na may diamonds, gift at bahagi |
| Ranking | Ang sariling leaderboard ng TikTok para sa room |
| People | Lahat ng nakita sa room at kung ano ang ginawa ng bawat isa |
| Guests | Sino ang nasa screen kasama ng host |
| Stats | Nanonood ngayon, peak, kabuuang viewer, oras, komento, gift, diamonds, gifter, follow, like |

### Paano ko makikita ang top gifters at buong numero ng isang buong na-record na live?
Buksan ang replay at piliin ang tab na **Whole live**. May huling numero ito, ang buong ranggo ng gifter, kung paano naipamahagi ang pagbibigay, ang pinakamalalaking gift, uri ng gift, battle, laro at ang pinakaaktibong nagcha-chat. Sa tab na **Top gifters**, lumipat mula sa **Up to this moment** papuntang **Whole live** para sa huling ranggo.

### Bakit iba ang Top gifters sa Ranking?
Magkaiba ang sinusukat nila. Ang **Top gifters** ay sariling bilang ng app ng diamonds mula sa mga gift na nakita nito pagkakonekta. Ang **Ranking** ay leaderboard ng TikTok sa sariling puntos ng TikTok, na maaaring kasama ang pagbibigay bago sumali ang app. Ang pinakamataas na ilan lang ang ipinapadala ng TikTok; iniingatan ng app ang lahat ng nai-rank nito.

### Makikita ko ba ang lahat ng nanonood?
Walang tool na makapaglilista ng bawat tahimik na viewer. Inililista ng tab na **People** ang lahat ng iniuulat ng TikTok: mga taong nagcha-chat, nagbibigay ng gift, nagla-like, nagfo-follow, nagshe-share, sumasali o may ranggo. I-filter ito ayon sa Gifters, Chatters, Followed or shared, Likers, o Only watched.

### Paano ako maghahanap ng tao mula sa chat?
I-click o i-right-click ang pangalan nila sa chat. Iniaalok ng menu ang kanilang profile, ang kanilang Gifter profile, ang kanilang mga komento at gift, at Start watching.

### Paano ko mamarkahan ang isang sandali para balikan?
Pindutin ang **Mark** sa viewer, o **Ctrl+M**. Lumalabas ang mga mark bilang highlight para sa live na iyon.

### Paano ko bubuksan ang TikTok page nila?
Pindutin ang **Profile**, o ang compass button sa viewer. Bubukas ito sa sariling browser ng app (ang page na **Browse**).

### Paano ko ipabubukas nang kusa ang viewer kapag may nag-live?
Settings → Live → **Auto-open live viewer**. Gamitin ang Overrides para gawin ito sa isang account lang.

---

## 5. Pagre-record

### Paano ko liliitan ang espasyong kinukuha ng mga recording?
Settings → Live → **Make recordings smaller**. Pagkatapos matapos ang live, muling ine-encode ng app ang recording sa antas na pipiliin mo: Light, Balanced, Strong, Smallest, o Custom na may sarili mong numero. Gumagamit ito ng processor nang ilang sandali at hindi ginagalaw ang isang recording hangga't hindi kumpleto ang mas maliit. Para gawin ito sa isang account lang, itakda ito sa Overrides → Live & recording ng account na iyon.

### Paano ko iingatan ang huling ilang recording lang ng isang account?
Settings → Live → **Recordings to keep per account**. Ang 0 ay iniingatan silang lahat. Sa 5, ang pang-anim na pinakabago at mas luma ay mapupunta sa Recycle Bin pagkatapos ng bawat bagong recording. Ang bawat account ay puwedeng magkaroon ng sariling bilang sa Overrides nito.

### Paano ako magre-record ng live?
Pindutin ang **Record** sa viewer. Malinaw na ipinapakita ng button kapag naka-on ang pagre-record. Pindutin itong muli para huminto.

### Paano ko ire-record nang awtomatiko ang bawat live?
Settings → Live → **Auto-record lives**. Para mag-record ng ilang account lang, iwang naka-off ito at i-on sa **Overrides** ng bawat account.

### Saan napupunta ang mga recording?
`Recordings\<username>` sa loob ng iyong data folder. Sa app: inililista ng page na **Recordings** ang bawat recording ng bawat account, at inililista ng sariling tab na **Recordings** ng isang account ang sa kanya. Ipinapakita ng About → Locations ang folder.

### Ano ang kailangan ko para sa pagre-record?
ffmpeg. Kung hindi nagsisimula ang pagre-record, patakbuhin ang `winget install Gyan.FFmpeg`, o itakda ang path sa Settings → Live → **ffmpeg**.

Hindi kailanman ini-install ng kopya mula sa Microsoft Store ang ffmpeg mismo (hindi maaaring mag-download ng mga programa ang mga Store app), kaya sa kopyang iyon, i-install ito nang isang beses gamit ang linya sa itaas.

### Paano ko pipigilan ang mga recording na punuin ang disk ko?
1. Settings → Live → **Maximum recording length** at **Stop recording below free space**.
2. Maaaring alisin ng [Data management](#how-do-i-free-up-space) ang mga recording na mas luma sa isang bilang ng araw, o panatilihin ang mga recording sa ilalim ng isang laki.

### Puwede ko bang i-restart ang app habang nagre-record ito?
Oo. Ang paglabas mula sa tray, o pag-restart pagkatapos ng update, ay tinatapos muna ang recording file. Magsisimula ang bagong file kapag muling kumonekta ang app, at pinagsasama ng Replay ang dalawa sa isang timeline.

### Saan ko makikita ang bawat recording?
Buksan ang **Recordings** sa menu (Ctrl+5): bawat recording mula sa bawat account, pinakabago muna. Maghanap ayon sa pangalan o petsa, o pumili ng isang account. Binubuksan ng **Play** ito kasama ang chat at mga gift nito.

### Paano ko malalamang gumagana ang pagre-record?
Recordings → **Status and missed lives**. Sinasabi ng card ang **Recording**, **Armed** o **Not armed** sa isang pangungusap, inililista kung aling mga account ang nire-record nang kusa at bakit hindi ang iba, at ipinapakita ang libreng espasyo sa drive ng mga recording.

### Paano ko matitiyak na hindi kailanman mabubura ang isang recording?
Sa page na **Recordings**, piliin ito at pindutin ang **Keep for ever** (nasa three-dots menu rin ito, at sa tab na Recordings ng isang account). Walang paglilinis na mag-aalis dito, o sa chat at mga gift ng live nito, anuman ang sabihin ng mga tuntunin, at nilalampasan ito ng "Recordings to keep per account". Ang pagbura rito nang mano-mano ay magtatanong muna sa iyo gamit ang pangalan nito.

### Paano ko malalamang hindi na-record ang isang live?
Makakatanggap ka ng alertong nagsasabi kung bakit, halimbawa puno ang disk o hindi nahanap ang ffmpeg, at nakalista ang live sa **Recordings → Status and missed lives** at sa Dashboard. Nakalista rin ang live na bahagi lamang ang na-record, kasama kung ano ang kulang.

### Sarado ang app kagabi. Nalampasan ko ba ang isang live?
Hindi ito malalaman ng app, kaya sinasabi nito iyon: ang mga account na nire-record mo ay nakakakuha ng tala na "may nalampasan marahil" kasama ang mga oras na sarado ito, sa ilalim ng Recordings → Status and missed lives. Itinatala lamang ito kapag wala ang app nang dalawampung minuto o higit pa, at walang alerto para dito.

### Paano ko ilalagay ang isang recording sa telepono ko?
Sa page na Recordings pindutin ang tatlong tuldok sa recording → **Send to phone…** at i-scan ang code gamit ang telepono na naka-pair sa phone app, sa parehong Wi-Fi. Tumutugtog ito roon at maaari itong i-save ng browser ng telepono. Walang key sa code na iyon, kaya ang teleponong hindi naka-pair ay hihilingang mag-pair muna. Dapat naka-on ang phone app.

---

## 6. Mga battle at laro

### Paano ko makikita ang score ng isang battle?
Buksan ang live. Kapag nasa battle ang host, may score bar na lalabas sa itaas ng video na may parehong score, ang natitirang oras at ang top supporter ng bawat panig. Ipinapakita nito ang resulta kapag natapos ang battle.

### Paano naman ang mga team battle?
Itinuturing ng bar ang bawat team bilang isang panig, na pinangalanan ayon sa mga host nito, na may kabuuan ng team at sariling puntos ng bawat host sa ilalim. Kapag tatlo o higit pang host o team, nagiging ranked na listahan ito. Pinapangalanan ng TikTok ang mga host sa pagsisimula ng battle, kaya kung sumali ka sa kalagitnaan, ang host na walang pangalan ay ipapakita bilang "Host" na may dulo ng id nila hanggang sa magsimula ang susunod na battle.

### Ano ang board sa multi-guest live?
Kapag maraming tao ang nasa screen, binibigyan ng TikTok ng puntos ang bawat isa. Ipinapakita ng app ang mga ito bilang ranked board sa itaas ng video: lahat ng nasa screen, pinakamahusay muna, na may marka ang host.

### Naka-save ba ang mga score?
Oo, kasama ng chat, mula sa bersyon 1.4.0 (battle) at 1.5.0 (puntos ng multi-guest). Ipinapakita ng Replay ang mga ito sa sandaling pinapatugtog, at inililista ng tab na **Stats** ng nakaraang live ang mga battle at laro nito. Ang mga live na na-save ng mas lumang bersyon ay walang naka-save na score.

---

## 7. Pag-replay ng nakaraang live

### Paano ko ire-replay ang nakaraang live?
1. Buksan ang **Live** at piliin ang account (nakalista ang mga offline na account sa ilalim ng mga naka-live).
2. Piliin ang **Past lives** at buksan ang live: pindutin ang arrow sa dulo ng row nito, o i-double-click ito.
3. Pinapatugtog ng tab na **Replay** ang recording kasabay ng pag-usad ng chat at mga gift.

Maaari mo ring buksan ang recording sa page na **Recordings**, o i-right-click ang kahit anong nakaraang live at piliin ang **Replay with chat and gifts**.

### Ano ang magagawa ko sa Replay?
1. I-click ang kahit anong linya para talunin doon ang video.
2. Gamitin ang timeline: lila ang na-record, dilaw ang pinakamalalaking gift, asul ang pagsali ng mga guest, pula ang pagsisimula o pagtatapos ng battle. Ituro malapit sa isang mark para mabasa kung ano ito; i-click para tumalon sa bago lang nito. Pinapangalanan ng susi sa ilalim ng bar ang mga kulay.
3. Gamitin ang parehong mga tab ng isang live. Ipinapakita ng bawat isa ang live ayon sa kalagayan nito sa sandaling pinapatugtog, kaya napupuno ang Top gifters at Ranking habang tumutugtog ang recording.
4. I-filter ang chat ayon sa uri, o hanapin ito.
5. Baguhin ang bilis hanggang 4×. Ang **Space** ay nagpe-play at nagpa-pause; ang **Left** at **Right** ay lumilipat ng 10 segundo.

### Paano kung hindi na-record ang live?
Gumagana pa rin ang Replay. Dinadaanan nito ang chat at mga gift sa sarili nilang oras, nang walang video.

### Nasaan ang listahan ng top gifters para sa buong live?
Buksan ang nakaraang live at i-click ang tab na **Gifts** sa tabi ng Replay. Ang **Top gifters** ang unang talahanayan. Sa Replay mismo, ipinapakita ng tab na **Top gifters** ang ranggo hanggang sa sandaling pinapatugtog.

### Paano ako tuwirang tatalon sa isang gift, guest o highlight?
I-double-click ito sa tab na **Gifts**, **People** o **Stats** ng nakaraang live. Bubukas ang Replay sa sandaling iyon.

### Paano ko makikita ang mga numero ng nakaraang live?
Ang tab na **Stats** ng nakaraang live: oras na naka-live, peak na viewer, komento, diamonds, tinatayang kita, bagong follower, chart na bawat minuto, battle, laro at highlight.

---

## 8. Mga tao: gifter, viewer at follower

### Paano ko malalaman ang lahat tungkol sa isang gifter?
I-right-click sila sa kahit anong listahan at piliin ang **Gifter profile**. Ipinapakita nito ang:

1. kanilang segment (whale, regular, new, lapsed, one-time, occasional) at kung tumataas o humihina ang pagbibigay nila;
2. diamonds, tinatayang halaga, ranggo at bahagi, mga live na pinagbigyan nila, average bawat live at pinakamalaking gift;
3. kung kailan sa isang live sila karaniwang nagbibigay, at gaano karami sa mga battle o kapag may guest sa screen;
4. talahanayan bawat live at ang paborito nilang mga gift.

Piliin ang **All time**, 90, 30 o 7 araw, o **One live** sa itaas; sumusunod ang bawat numero.

### Paano ko makikita kung sino ang pinakamalalaki kong supporter?
Inililista ng Analytics → Gifters → **Gifters** ang bawat gifter na may segment at trend; i-filter ayon sa segment o hanapin ayon sa pangalan. Inililista ng Gifters → **Supporters** ang lahat ng nagbigay ng gift o nag-chat.

### Paano ko makikita kung sino ang mas nagbibigay, at sino ang humihina?
May mga listahang **Rising**, **Slipping away** at **New gifters** ang Analytics → Gifters → Gifters, at **Who comes back**: sa mga first-time gifter ng bawat live, ilan ang nagbigay muli.

### Paano ko mahahanap ang mga supporter na tumigil na sa pagdating?
Inililista ng Analytics → Gifters → Supporters → **Gone quiet** ang mga top supporter na lumiban sa mga huling live mo. Itakda kung ilan sa Settings → Insights & clips → **Gone quiet after**.

### Paano ako magtatago ng pribadong tala tungkol sa isang viewer?
Analytics → Gifters → Supporters → buksan ang viewer at mag-type sa note box. Nananatili ang mga tala sa PC mo, maliban kung i-on mo ang **Show notes about viewers in the phone app** (Settings → Phone app); pagkatapos mababasa ito ng lahat ng naka-pair sa phone app. Sinasabi ng kahon kung alin: "Private note (only on this PC)" o tala na mababasa ng mga naka-pair.

### Paano ko makikita ang mga follower at following ng isang account?
Buksan ang account at piliin ang **Followers** o **Following**. Ipinapakita ng listahan ang 100 sa bawat pagkakataon na may **Show more**, at naaabot ng **Search** ang buong listahan. Ipinapakita ng **No longer listed** ang mga taong umalis.

### Paano ko ie-export ang mga follower sa spreadsheet?
Buksan ang account → Followers (o Following) → **Export CSV**.

### Bakit mas kaunti ang laman ng listahan ng follower kaysa sa sinasabi ng profile?
Bahagi lang ng malaking listahan ang ibinibigay ng TikTok, at ibang bahagi sa bawat pagkakataon. Iniingatan ng app ang lahat ng naibigay dito. Dahil dito, walang minamarkahang "no longer listed" maliban kung halos buong listahan ang bumalik.

### Paano ko bubuksan ang TikTok profile ng isang tao?
I-right-click sila at piliin ang **View profile** (sa loob ng app) o **Open profile in web browser**. Ganoon din ang ginagawa ng pag-double-click sa isang follower o ranked na viewer.

### Paano ko makikita ang lahat ng sinabi o ipinadala ng isang tao?
I-right-click sila at piliin ang **Find their comments and gifts**. Bubukas ang Search sa taong iyon sa bawat naka-save na live.

---

## 9. Mga numero para sa mga host

Lahat dito ay kinukuwenta mula sa mga live na nakakonekta ang app. Bantayan ang sarili mong account para makuha ang sarili mong numero.

### Paano ko makikita kung kumusta ang mga live ko sa kabuuan?
Analytics → Host → **Scorecard**. Ibinibigay nito ang mga takeaway sa payak na pangungusap, walong pangunahing numero na may pagbabago ng kamakailan kumpara sa nauna, chart bawat live na maaari mong ilipat sa siyam na sukat, bawat live sa isang talahanayan, katapatan ng audience at ang battle record mo.

### Paano ko makikita ang ulat ng isang live?
Analytics → Host → **Broadcasts** → i-click ang live; lalabas ang ulat nito sa ilalim. O buksan ito mula sa Live → Past lives.

### Paano ko makikita kung anong mga gift ang natatanggap ko?
Analytics → Gifters → **Gifts**: mga kabuuan at halaga, top gifters, uri ng gift, pinakamalalaking gift, laki ng gift, kailan dumarating ang mga gift, streak at segment ng gifter.

### Paano ko makikita kung aling live o post ang nagdala ng mga follower?
Analytics → Audience → **Followers**. Ang bawat dagdag o bawas ay iniuugnay sa huling live o post bago nito. Muling binabasa ang listahan ng follower mga isang beses sa isang araw, kaya ang pagbabago ay alam lamang sa loob ng panahong iyon.

### Paano ko makikita kung kumusta ang isang post?
Analytics → **Posts**. Inihahambing ng Scoreboard ang bawat post sa karaniwan mo, at ipinapakita ng **Post by post** ang kurba ng isang post. Sini-sample sa paglipas ng panahon ang views at likes, kaya nabubuo ang mga kurba mula sa araw na magsimula ka.

### Paano ko makikita kung aling mga guest ang nakakatulong?
Inihahambing ng Analytics → Audience → **Guests** ang oras ng bawat guest sa screen sa iba pa sa parehong live, at ipinapakita ang audience na ibinabahagi ng mga host na binabantayan mo.

### Paano ko mahahanap ang pinakamagandang oras para mag-live?
Analytics → Host → **Best times**: heatmap ng linggo bawat oras. Kailangan ng oras ang hindi bababa sa 10 minuto ng oras ng live para mabilang.

### Paano ko gagamitin ang co-pilot sa sarili kong live?
Pindutin ang **Co-pilot** sa Analytics, o ang eye button sa viewer. Isang maliit na window ang nananatili sa ibabaw na nagpapakita ng mga tanong na hindi pa nasasagot, mga bumabalik na supporter, mga unang beses na nagcha-chat at ang goal mo. I-click ang isang tanong kapag nasagot mo na ito. Itakda ang goal mo sa Settings → **Live co-pilot**.

### Paano ko makukuha ang lingguhang digest?
Pindutin ang **Weekly digest** sa Analytics para gawin ito ngayon. Ginagawa rin ito sa araw at oras sa Settings → **Weekly digest**, at maaaring pumunta ang headline sa telepono mo.

---

## 10. Paghahanap

### Paano ako maghahanap ng komento, gift o tao sa kahit anong naka-save na live?
Buksan ang **Search**. Mag-type ng mga salita, pagkatapos paliitin ito:

1. ayon sa uri: chat, gift, follow, guest o battle;
2. ayon sa account at ayon sa panahon;
3. ayon sa tao (**From**);
4. ayon sa laki ng gift (**Gifts from N diamonds**).

I-double-click ang resulta para i-replay ang eksaktong sandaling iyon. Sine-save ng **Export CSV** ang mga resulta.

### Paano ko mahahanap ang pinakamalalaking gift sa lahat ng live ko?
Search → **Gifts** → itakda ang **Gifts from 500 diamonds** (o kahit anong laki).

### Paano ko hahanapin ang napansin ng app, hindi ang sinabi?
Buksan ang **Activity** at gamitin ang mga filter at search box nito. I-right-click ang isang entry para sa **Replay this moment of the live**.

### Paano ako mabilis na tatalon sa isang account o page?
Pindutin ang **Ctrl+K** at mag-type. Nahahanap nito ang mga account, viewer, follower, page at aksyon.

---

## 11. Mga post at story

### Paano ko awtomatikong sine-save ang mga bagong post?
Naka-on ito bilang default: Settings → Posts → **Auto-download new posts** at **Auto-download stories**. Nawawala ang mga story pagkalipas ng 24 oras, kaya bawat story na nakita ay sine-save.

### Paano ko sine-save ang mga post na umiiral bago ko idinagdag ang account?
Settings → Posts → **Download existing posts at first check**, bago idagdag ang account. Para sa account na naidagdag na, i-right-click ang kahit anong post at piliin ang **Download all not yet saved**.

### Paano ko sine-save o binubuksan ang isang post?
I-right-click ito para sa **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** at **Copy link**.

### Paano ako manonood ng post sa loob ng app?
Buksan ang **Browse**, piliin ang account at mag-click ng video. Tumutugtog ito sa panel sa kanan.

### Nasaan ang mga naka-save na post?
`Downloads\<username>` sa iyong data folder, o ang tab na **Posts & stories** ng account.

### Kumusta ang isang post kumpara sa karaniwan ko?
Inililista ng Analytics → Posts → **Scoreboard** ang bawat post na may views, likes at like rate nito, at ang views nito pagkalipas ng 1 oras, 24 oras at 7 araw, bawat isa ay minarkahang mas mataas, mas mababa o karaniwan. Ang karaniwan mo ay ang gitnang halaga ng 20 pinakabagong ibang post ng account sa parehong edad. Tingnan ang [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Bakit – ang ipinapakita ng isang post sa halip na ang views nito pagkalipas ng 1 oras o 24 oras?
Itinatala ng app ang views ng bawat kamakailang post mga bawat oras at kinukuwenta ang numero sa pagitan ng dalawang pagbasa sa paligid ng sandaling iyon. Kung hindi ito tumatakbo noon, o luma na ang post nang idagdag mo ang account, walang pagbasang sapat na malapit, kaya – ang ipinapakita at hindi ito nanghuhula.

### Bakit walang minarkahang mas mataas o mas mababa?
Inihahambing ang isang post sa hindi bababa sa 5 iba pang post na may pagbasa sa parehong edad. Hangga't wala pang ganoon karami ang account, ipinapakita ng scoreboard ang mga numero nang walang hatol. Baguhin ang 5 sa Settings → Goals & reports → Analytics.

### Lumalaki pa ba ang isang post, o tapos na?
Analytics → Posts → **Growth**. Tapos na ang isang post kapag ang huling 24 oras ng mga pagbasa nito ay nagdagdag ng wala pang 2% sa views nito. Ipinapakita rin ng view kung gaano katagal bago naabot ng mga tapos na post ang 95% ng views nila, at kurba para sa bawat isa sa pinakabagong post.

### Ano ang alertong "post is taking off"?
Ang post na nasa pagitan ng 1 oras at 3 araw ang edad ay may hindi bababa sa 3 beses ng views na karaniwang nakukuha ng mga post mo sa parehong edad. Sasabihan ka nang minsan bawat post, sa PC at sa telepono mo. I-off ito, o i-off para sa isang account, sa Settings → Notifications → **A post is taking off**. Baguhin ang 3 sa Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Kailan ang pinakamagandang oras para mag-post?
Inihahambing ng Analytics → Posts → **Best time to post** ang araw ng linggo at oras ng pag-post sa views pagkalipas ng 24 oras. May pinangangalanang pinakamagandang araw o oras lamang kapag hindi bababa sa dalawa ang may tig-3 post; bago iyon, sinasabi nitong "not enough posts yet". Ipinapakita nito kung ano ang naging maganda hanggang ngayon, hindi kung ano ang sanhi nito.

---

## 12. Mga clip, reel at export

### Paano ako gagawa ng clip mula sa isang live?
Analytics → Host → Broadcasts → piliin ang live → pindutin ang **Clip** sa tabi ng isang highlight. Dapat na na-record ang live. Itakda ang lead-in at lead-out sa Settings → Insights & clips.

### Ginagamit ba ng mga clip na may caption ang sinabi ko?
Hindi. Sa isang replay, sinusunog ng **Clip with captions…** ang naka-save na chat ng bahaging iyon, hanggang sampung minuto. Walang speech-to-text ang app. Kailangan nito ng recording at ffmpeg.

### Paano ako gagawa ng highlight reel?
Analytics → Host → Broadcasts → piliin ang live → **Highlight reel**. Pinuputol nito ang pinakamagagandang sandali sa isang patayong video. Itakda ang haba at mga caption nito sa Settings → Insights & clips.

### Ano ang maaari kong i-export mula sa isang live?
Analytics → Host → Broadcasts → **Export**: ang ulat ng broadcast (HTML), listahan ng chapter, mga marker ng highlight (CSV), mga marker ng DaVinci Resolve (EDL), ang chat bilang subtitle (SRT) at ang chat at mga gift (CSV).

### Paano ako mag-e-export ng listahan?
I-right-click ang kahit anong listahan o talahanayan sa app at piliin ang **Export this list (CSV)**. Sine-save ang buong listahan, kasama ang mga row sa likod ng "Show more". Inilalagay ng **Copy this list** ito sa clipboard, handa nang i-paste sa spreadsheet. May button ding **Export** ang Top gifters, Ranking, People at ang mga talahanayan ng Whole live.

### Paano ko ie-export ang chat at mga gift ng isang replay?
Sa Replay, i-right-click ang listahan ng Chat o ang listahan ng Gifts → **Export this list (CSV)**. Ang bawat row ay may oras sa loob ng live, ang petsa at oras, sino, ano at ang diamonds. Ine-export ng listahan ng Chat ang ipinapakita ng filter at paghahanap nito.

### Saan napupunta ang mga export?
Ang folder na `Exports` sa iyong data folder. Binubuksan ng app ang folder kapag natapos ang isang export.

---

## 13. Paglilibot sa app

### Ano ang ginagawa ng right-click?
| Right-click sa | Makukuha mo |
|---|---|
| Isang account | Watch, record, mga nakaraang live, detalye, mga post, follower, insight, pagsusuri ng gift, profile, kopyahin ang username, check now, pause |
| Isang tao | View profile, buksan sa web browser, kopyahin ang username, Gifter profile, kasaysayan ng supporter, kanilang mga komento at gift, start watching |
| Isang nakaraang live | Replay, mga numero, gift, tao, sariling window, export, ipakita ang recording |
| Isang recording | Play kasama ang chat at gift, sarili mong video player, ipakita sa folder, ipadala sa telepono, keep for ever, burahin |
| Isang entry ng activity | I-replay ang sandaling iyon, ang mga gift at tao ng live, buksan ang post o file, kasama ang tao at ang account |
| Isang post o recording | Buksan, i-save, i-download, ipakita sa folder |

### Ano ang arrow at ang tatlong tuldok sa dulo ng isang row?
Binubuksan ng arrow ang row: pinapatugtog nito ang recording, binubuksan ang live, o tumatalon sa sandaling iyon. Ganoon din ang double-click at Enter. Binubuksan ng tatlong tuldok ang menu ng row, ang parehong binubuksan ng right-click. Ang isang click ay pumipili lang ng row. Sa mga listahan ng chat at gift ng Replay, ang isang click ay tumatalon sa sandaling iyon.

### Ano ang mga keyboard shortcut?
| Mga key | Ginagawa |
|---|---|
| Ctrl+K | Tumalon sa kahit ano |
| Ctrl+1 hanggang Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (ang menu mula sa itaas) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (button din sa page na About) |
| F5 | Suriin ngayon ang bawat account |
| Ctrl+M | Markahan ang sandaling ito sa isang live |
| Space, Left, Right | Sa Replay: play o pause, paatras o pasulong ng 10 segundo |
| Ctrl+W | Itago ang window |
| Esc | Isara ang window ng Replay o profile |

### Ano ang nasa tray menu?
I-right-click ang tray icon para sa: buksan ang app, sino ang naka-live, mga kamakailang post, check all now, pause monitoring, do not disturb, buksan ang downloads, settings, wika at quit.

### Humihinto ang isang listahan sa 100 tao. Paano ko makikita ang iba?
Pindutin ang **Show more** sa ilalim ng listahan para sa susunod na 100.

### Paano ko isasaayos ang isang listahan?
I-click ang heading ng column. I-click muli para baligtarin, at sa pangatlong beses para sa orihinal na ayos. Ang buong listahan ang isinasaayos, kasama ang mga row sa likod ng "Show more".

### Paano ko papalawakin ang isang column o panel?
I-drag ang gilid ng heading ng column; i-double-click ito para ayusin ang sukat. I-drag ang puwang sa pagitan ng dalawang panel (ang listahan at ang binubuksan nito) para baguhin ang laki; naaalala ng app kung saan mo ito iniwan.

### Paano ko makikita kung ano ang nasa likod ng isang numero?
I-right-click ang row → **Details**. Sa isang tao: bawat gift, komento at follow nila sa live o mga live na ipinapakita. Sa isang uri ng gift: sino ang nagpadala nito. Sa isang band ng laki ng gift, isang highlight o isang battle: lahat ng nasa loob nito. I-double-click ang isang row sa Details para patugtugin ang sandaling iyon.

---

## 14. Storage, paglilinis at privacy

### Nasaan ang mga file ko?
Inililista ng About → Locations ang bawat folder. Ang default na data folder ay `%LOCALAPPDATA%\TTHostKit\Data`; baguhin ito sa Settings → Storage. Nasa `%APPDATA%\TTHostKit\settings.json` ang mga setting.

### Paano ako maglalaan ng espasyo?
1. Buksan ang About → **Manage data** (o Ctrl+K at i-type ang "manage").
2. Lagyan ng tsek ang isang uri ng data at sabihin kung gaano katanda ito maaaring umabot. Maaari mo ring limitahan ang espasyong kinukuha ng mga recording.
3. Basahin ang **Would be removed**, pagkatapos pindutin ang **Clean up now**.

Mapupunta ang mga file sa Recycle Bin. Ang mga pansamantalang file, log at entry ng database ay buburahin nang tuluyan. Hindi kailanman ginagalaw ang mga file na isinusulat.

### Paano ko lilinisin nang awtomatiko?
Sa **Manage data**, itakda ang mga tuntunin, pindutin ang **Save these rules** at i-on ang **Automatic clean-up**. Naka-off ito hangga't hindi mo ito ino-on, at inaalis lamang nito ang sinasabi ng mga naka-save mong tuntunin.

### Paano ko lilinisin ang isang account lang?
Sa Manage data, piliin ang account sa ilalim ng **Apply to**.

### Paano ko buburahin ang mga naka-save na chat?
Buksan ang account → **Chat logs**, pumili ng isa o higit pa at pindutin ang Delete, o gamitin ang menu para alisin ang mga luma o lahat. Mapupunta sila sa Recycle Bin. Ang pag-alis ng chat ng isang live ay nag-aalis nito sa Replay, Search at Analytics.

### May viewer na humiling na alisin ang data nila. Paano ko ito gagawin?
1. I-right-click sila sa kahit anong listahan (chat, gifter, supporter, follower, guest, resulta ng search), o pindutin ang tatlong tuldok sa row nila, at piliin ang **Erase this person's data…**.
2. Basahin kung ano ang hawak ng app tungkol sa kanila: kanilang mga linya sa chat at gift, kanilang puwesto sa mga listahan ng guest at ranggo, kanilang entry sa listahan ng follower, ang tala mo tungkol sa kanila kasama ang mga naunang bersyon nito, ang naka-save nilang larawan.
3. Pindutin ang **Erase**.

Binubura ito nang tuluyan, hindi inililipat sa Recycle Bin. Nananatili nang eksakto ang mga linya ng iba. Kung sinasabi ng kahon na may live pang tumatakbo, mag-erase muli pagkatapos matapos ang live na iyon: hindi ginagalaw ang chat ng live na tumatakbo.

Ang **Do not store this person again** ay nilagyan na ng tsek para sa iyo. Kasama nito, hindi isinasama ng app ang tao sa bawat susunod na live, listahan at alerto. Para makilala sila, may iniingatan itong ginulong marka ng kanilang TikTok ID, hindi ang pangalan nila. Lumalabas pa rin sila sa live viewer habang tumatakbo ang live; walang naka-save mula rito.

### Ano ang nananatili kapag nag-erase ako ng isang tao?
1. Mga recording, clip, screenshot at card. Hindi maaaring alisin ang isang tao sa video o larawan; burahin ang file kung ipinapakita sila nito.
2. Mga file na na-export mo. Sinasabi ng kahon kung ilang file sa `Exports` ang may pangalan nila.
3. Ang isinulat ng ibang tao tungkol sa kanila sa chat.
4. Ang mga kabuuan ng isang live, gaya ng diamonds at komento nito. Payak na numero ang mga iyon.
5. Anumang naipadala na: isang ulat, isang alerto sa Discord o Telegram, isang file na ginawa para sa ibang PC.

Nililinis din ang mga kopya ng database sa `Backups`: ang mga araw-araw, at ang mga iniingatan nang mag-import ka ng file mula sa ibang PC (na may "before-import" o "replaced" sa pangalan).

Nahahanap ang isang tao sa pamamagitan ng TikTok ID nila, kaya hindi kailanman ginagalaw ang iba na may parehong display name. Ang account na binabantayan mo ay hindi binubura sa ganitong paraan: [alisin ang account](#how-do-i-stop-watching-an-account) sa halip.

### Paano ko muling iimbak ang isang taong binura?
I-right-click sila (sa viewer ng live na kasama sila) at piliin ang **Store this person's data again…**. Hindi bumabalik ang binura na.

### Ano ang naka-save para sa bawat live?
Bawat komento, gift, follow at share; likes bawat tao; pagbabago ng guest; score ng battle at laro; ang ranggo ng TikTok; ang bilang ng viewer sa paglipas ng panahon; at lahat ng nakita sa room. Ang mga taong sumasali nang isa-isa ay hindi sine-save maliban kung i-on mo ang Settings → Live → **Log viewer joins**.

### May lumalabas ba sa PC ko?
Ang mga ito lamang:

1. mga request sa TikTok;
2. ang username ng live na sinasalihan, sa signing service (Euler Stream) na ginagamit ng live-chat library para buksan ang chat;
3. mga request sa GitHub para sa pag-check ng update, at sa Python package index kapag nag-a-update ang app o ang mga download tool nito;
4. mga alertong pinili mong ipadala sa ntfy;
5. mga alertong pinili mong ipadala sa sarili mong Discord channel o Telegram chat. Parehong naka-off hangga't hindi mo sine-set up.

Walang telemetry. Inihahain ng sarili mong PC ang phone app sa sarili mong network at walang ipinapadala sa internet. Lumalabas lamang ang isang ulat, listahan ng pasasalamat o file para sa ibang PC kapag ikaw mismo ang nagpadala. Nasa [privacy page](https://tthostkit.github.io/privacy.html) ang buong pahayag.

### Paano ko ililipat ang lahat sa bagong PC?
Settings → Storage → Move to another PC. Gumawa ng file sa lumang PC, kopyahin ito, i-import sa bago at i-restart. Minsan lang itong kumokopya; hindi ito sync.

### Nagsasama ba ang pag-import sa nasa PC?
Hindi. Pinapalitan nito ang mga account, live, post, activity at tao roon, pagkatapos mag-ingat ng kopya ng lumang database sa Backups. Ang mga recording, chat file at post na nandoon na ay hindi kailanman binubura o pinapatungan.

### Ano ang nasa loob ng file na inililipat ko, at pribado ba ito?
Ang database, ang mga setting mo, ang mga larawan ng mga binabantayang account at ang mga nilagyan mo ng tsek: chat, post, recording. Karaniwang zip file ito na walang password, at naglalaman ito ng mga pangalan, komento at gift ng ibang tao at ng mga tala mo tungkol sa mga viewer. Panatilihin itong pribado at burahin ito pagkatapos ng paglipat. Ang pairing key ng telepono mo, ang mga setting ng phone app at ang listahan ng mga taong maaaring kumonekta ay hindi kailanman nasa loob nito; ang mga alert key ay kapag nilagyan mo lang ng tsek. Ang pag-import ng file ay hindi ginagalaw ang mga phone pairing ng PC na iyon.

---

## 15. Mga update

### Paano ko ia-update ang app?
About → **Check for updates**, pagkatapos **Install update**. Nananatili ang data at mga setting mo. Maaari ring mag-check ang app nang mag-isa: Settings → Updates.

### Paano ko malalamang tunay ang isang update?
Sinusuri ito ng app para sa iyo. Ang listahan ng mga checksum ng bawat release ay nilagdaan gamit ang key ng proyekto; tinatanggihan ng app ang update na ang listahan ay hindi nilagdaan nito, pagkatapos sinusuri ang download laban sa listahan. Kung mabigo ang alinman, walang ini-install. Nagsisimula ito sa bersyon 2.2.0: ang mas lumang bersyon ay checksum lang ang sinusuri. Ang installer file na ikaw mismo ang nagda-download ay hindi sinusuri ng anuman; maaari mo itong ihambing sa `SHA256SUMS.txt` nang mano-mano. Tingnan ang [Updating](updating.md).

### Paano ko ia-update ang mga download tool?
About → **Update download tools**. Naaayos nito ang karamihan sa mga problemang lumilitaw pagkatapos baguhin ng TikTok ang site nito.

### Na-install ko ito mula sa Microsoft Store. Paano ito ina-update?
Ng Store, gaya ng kahit anong Store app. Sa kopya ng Store, naka-off ang sariling pag-check ng update ng app at ang mga update nito ng mga download tool (yt-dlp, gallery-dl), at sinasabi ng About na **Updates come from the Microsoft Store**: hindi pinapayagan ng mga tuntunin ng Store ang app na mag-download ng bagong code, at hindi mababago ang mga file ng Store app. Dumarating ang mga bagong download tool sa bawat update ng Store.

### Maaari ba akong lumipat sa pagitan ng kopya ng Store at ng kopya mula sa website na ito?
Oo. Parehong iniingatan ang mga setting, recording at estadistika sa parehong mga folder, kaya nahahanap ng isa ang ini-save ng isa. Hindi binubura ng pag-alis ng kopya ng Store ang mga ito. Nilagdaan ng Microsoft ang kopya ng Store, kaya walang asul na babala ang Windows kapag ini-install mo ito.

### Paano ko makikita kung ano ang nagbago?
Basahin ang [changelog](../CHANGELOG.md) o ang [releases page](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Kapag may problema

### Paano ko susuriin na gumagana ang lahat?
About → **Test with TikTok**. Sinusuri nito ang bawat account, kumokonekta sa isang live kung mayroon, at nagre-record nang maikling sandali. Kailangan nitong maabot ang TikTok.

### Sinasabi ng sidebar na Offline. Ano ang gagawin ko?
Hindi maabot ang TikTok. Ikonekta ang VPN mo o suriin ang proxy mo. Sumusubok muli ang app nang mag-isa at nagpapatuloy kapag sumagot ang TikTok.

### Sinasabi nitong nililimitahan ng TikTok ang mga check. Ano ang ibig sabihin nito?
Sumasagot ang TikTok nang walang data sa ngayon, kadalasan dahil napakaraming request ang galing sa koneksyon mo. Pinapahinga ng app ang mga check na iyon, nang mas matagal sa bawat pagkakataon, at sumusubok muli nang mag-isa. Kadalasang gumagana pa rin ang mga live, chat at pagre-record. Nakakatulong ang pagtaas ng mga oras ng check sa Settings → Monitoring.

### Numero ang ipinapakita ng isang guest. Bakit?
Ipinapadala ng TikTok ang mga guest bilang user id. Napupunan ang pangalan kapag nag-chat, nag-like o nagka-ranggo sila, at naaalala ito para sa mga susunod na live.

### Saan ko makikita kung ano ang ginagawa ng app?
About → **Open logs**, o **Ctrl+Shift+G** mula kahit saan. Nasa `Logs` sa iyong data folder ang mga file; binubuksan ito ng **Open log folder** sa About.

### Paano ko ire-reset ang mga setting ko?
Isara ang app, palitan ang pangalan ng `%APPDATA%\TTHostKit\settings.json` at simulan muli ang app. Hindi ginagalaw ang data mo.

### Saan ako mag-uulat ng problema?
[Magbukas ng issue](https://github.com/tthostkit/tthostkit/issues/new/choose) na may bersyon mula sa About, ang ginawa mo, ang nangyari, at ang mga huling linya ng log. Alisin ang anumang username na ayaw mong maging public. Mas marami pang ayos sa [Troubleshooting](troubleshooting.md).

---

## 17. Tungkol sa app

### Mababantayan ba nito ang mga private na account?
Hindi. Iniuulat ang private na account bilang private, at walang mababasa tungkol dito.

### Eksakto ba ang numero ng pera?
Hindi. Minumultiplika nito ang diamonds sa halagang itinakda mo, bilang pagtataya. Iba ang bayad ng TikTok sa isang creator.

### Sakop ba ng mga numero ang buong live?
Sakop nila ang nakita ng app habang nakakonekta ito. Anumang bago ito sumali, o habang hindi ito nakakonekta, ay nawawala.

### Kaanib ba ito ng TikTok?
Hindi. Isa itong independiyenteng tool. Gamitin ito nang responsable, at igalang ang mga karapatan at privacy ng mga creator.

---

## 18. Pag-capture at pagbabahagi

### Paano ako kukuha ng screenshot ng app?
Pindutin ang **Ctrl+Shift+S** sa kahit anong window ng app, o i-click ang **Capture** sa ilalim ng sidebar → **Screenshot**. Sine-save ang window sa harap bilang PNG sa `Screenshots/<account>` at kinokopya sa clipboard.

### Paano ko ire-record ang app na may tunog?
Pindutin ang **Ctrl+Shift+R**, o Capture → **Record**. Isang maliit na pulang badge na may timer at stop button ang lilitaw sa ibabaw ng title bar; wala ito sa recording. Pindutin muli ang shortcut o ang stop button para tapusin. Sine-save ang MP4 sa tabi ng mga screenshot. Ang tunog ay kung anuman ang pinapatugtog ng PC; i-off ito sa Capture → **Record sound**.

### Paano ako magre-record sa hugis ng TikTok?
Capture → **Recording shape** → 9:16. Para sa larawang pumupuno sa frame, i-on muna ang **Presentation mode**.

### Ano ang presentation mode?
Capture → **Presentation mode**, o **Ctrl+Shift+P**. Nawawala ang sidebar, lumalaki ang teksto at nagiging 9:16 ang window, kaya ang recording ay hugis-TikTok na at nababasa sa telepono. Lumalabas ka rito gamit ang **Esc**.

### Paano ko ika-capture ang isang panel lang?
I-right-click ang kahit anong board (Top gifters, isang chart, ang scorecard) → **Save as image** o **Record this**. Walang ibang nasa screen na kasama sa resulta.

### Paano ako gagawa ng thank-you card para sa top gifters ko?
Analytics → Host → Broadcasts → piliin ang live → **Export** → **Share card** → **Top gifters card**. Sine-save ang larawan, ipinapakita sa preview, at kinokopya sa clipboard kasama ang isang drafted na caption. Lumalabas ang mga gifter na may profile picture nila.

### Anong iba pang card ang mayroon?
**Battle result**, **Live recap** at **Milestone** (milestone ng follower, o bagong rekord ng peak viewer). Gumagawa ang **Animated card** ng mga maikling video: karera ng leaderboard, pagbilang pataas ng diamonds at replay ng score ng battle.

### Paano ko makukuha ang lahat para sa isang post nang sabay-sabay?
Export → **End-of-live pack**. Isang folder na may recap card, ang top gifters card, ang mga caption at, kapag na-record ang live, ang highlight reel.

### Paano ko babaguhin ang laki ng mga card?
Settings → Capture → **Card size**: 9:16 para sa TikTok, Reels at Shorts, 1:1 para sa feed post, 16:9 para sa YouTube.

### Paano ko ilalagay ang mga kulay at credit ko sa lahat?
Settings → Capture → **Brand kit**: dalawang kulay, ang credit ng editor mo at ang mga hashtag para sa mga caption. Puwedeng magkaroon ng sarili ang bawat account (Accounts → ang account → sarili nitong mga setting). Ang mga screenshot, larawan ng panel at recording ng host na iyon ay may manipis na strip na may larawan ng host, handle at credit mo.

### Ano ang TikTok safe-zone guide?
Minamarkahan nito kung nasaan ang sariling mga button at caption ng TikTok sa isang patayong video. I-on ito mula sa menu ng Capture o sa preview ng card. Gabay lamang ito at hindi kailanman nasa naka-save na file. Tinatayang ang mga zone: walang inilalathalang eksaktong numero ang TikTok.

### Paano ko sine-save ang sandaling kakatapos lang sa isang live?
Pindutin ang **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Pinuputol nito ang huling 30 segundo mula sa recording na tumatakbo na papunta sa `Clips/<account>`. Dapat nire-record ang live; sinasabi ito ng app kapag hindi. Nasa Settings → Capture ang haba.

### Saan galing ang mga larawan ng gifter?
Sine-save ng app ang larawan ng bawat gifter pagdating ng gift nila. Para sa mga live na na-save bago ang bersyon 1.9.0, sinusubukan nito ang link ng TikTok mula sa panahong iyon; nag-e-expire ang mga link na iyon pagkalipas ng ilang araw, kaya maaaring initial ang ipakita para sa mga mas lumang gifter.

---

## 19. Analytics at mga ulat

### Paano nakaayos ang page ng Analytics?
Anim na lens sa itaas: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** at **Reports**, bawat isa may sarili nitong mga view sa ilalim. Pareho ang hugis ng bawat view: ang tanong, ang sagot sa isa o dalawang pangungusap, ang mga pangunahing numero, isang chart, pagkatapos ang mga talahanayan.

### Saan ako magsisimula sa Analytics?
Pumili ng lens. Bubukas ito sa isang **Summary**: ang mga pangunahing sagot ng lens na iyon, isang chart, at bawat view na nakalista kasama ang sinasabi nito. Pindutin ang **See more** o **Open** para basahin nang buo ang isang view.

### May mga nawawalang button ng Analytics sa maliit na window. Saan sila napunta?
Sa **More** sa dulo ng bar (compare, ang halaga ng isang diamond, Goal), mga tab sa **More views** sa dulo ng hilera ng tab, at mga lens sa **More lenses**. Walang inalis: palakihin ang window at babalik sila sa hilera.

### Paano ko titingnan ang isang panahon, o ihahambing ang dalawa?
Piliin ang panahon sa tabi ng mga lens (all time, huling 7, 30 o 90 araw, ngayong buwan, nakaraang buwan, ngayong taon, o **Custom dates…** para sa kahit anong dalawang petsa). Idinadagdag ng **Compared with the period before** ang pagbabago ng bawat numero kumpara sa panahong kakauna lang. Sumusunod sa pareho ang bawat view sa page.

### Paano ko makikita ang pagbibigay ng gift sa isang panahon, para sa isang account o lahat?
Analytics → Gifters → **Over time**. Piliin ang panahon sa bar. Makukuha mo ang diamonds, halaga, gift at gifter bawat araw, linggo o buwan (binabago ng **Steps** ang hati), ang top gifter ng bawat hakbang, at kung sino ang nagbigay sa buong panahon. Pinagsasama ng **All accounts together** ang bawat account, at ang dalawang talahanayan sa ibaba ay naglalagay ng bawat account na idinagdag mo nang magkatabi. Binibilang nito ang mga gift na nakita ng app habang nakakonekta sa bawat live.

### Paano ko itatakda kung magkano ang halaga ng isang diamond?
I-click ang diamond-value button sa Analytics bar (sa makitid na window ay nasa ilalim ito ng **More**). Itakda ang halaga at ang simbolo ng currency, para sa bawat account o para lang sa ipinapakita. Ang parehong dalawa ay nasa Settings → Insights & clips. Ginagamit ng bawat numero ng pera sa app ang mga ito. Pagtataya ito: nag-iiba ang tunay na bayad ng TikTok.

### Paano ako magtatakda ng buwanang goal?
Analytics → **Goal**. Itakda ang diamonds at bagong follower para sa buwan. Ipinapakita naman ng Overview → **Goals** kung nasaan ka, kung saan matatapos ang buwan sa takbong ito, at ilang live pa ang kailangan.

### Sino ang dapat kong subukang ibalik?
Analytics → Gifters → **Win back**: mga regular na gifter na lumiban sa huling tatlong live o higit pa, nakaranggo ayon sa dati nilang ibinibigay. Ipinapakita ng **Lifecycle** kung gaano katagal nananatili ang mga gifter at kailan sila karaniwang huminto.

### Kailan dumarating ang mga gift, at ano ang halaga ng mga battle?
Ipinapakita ng Gifters → **Gift timing** ang pinakamagandang bahagi ng live at gaano karami ang dumating sa mga battle o kapag may guest sa screen. Inihahambing ng Host → **Battles** ang diamonds bawat minuto sa loob at labas ng mga battle, ayon sa kalaban, at inililista ang mga gifter na nagbibigay lamang sa mga battle.

### Lumalaki ba o nawawala ang audience ko?
Audience → **Loyalty**: sa mga taong unang nakita sa isang linggo, ilan ang bumalik sa mga sumunod na linggo. Ipinapakita ng **Funnel** kung ilang viewer ang nagcha-chat, nagfo-follow at nagbibigay ng gift. Ipinapakita ng **New followers** kung ilan sa mga nag-follow ang bumalik.

### Ano ang dapat kong ulitin, at gaano katagal dapat akong mag-live?
Host → **What to repeat** ay niraranggo ang mga live mo ayon sa araw, oras ng araw, haba, at kung may battle o guest. Ipinapakita ng **Length** kung saan bumababa ang diamonds bawat minuto.

### Ano ang pinag-uusapan ng mga tao sa chat?
Host → **Chat topics**: ang mga salitang pinakamadalas gamitin (ng hindi bababa sa dalawang tao) at ang mga tanong na itinanong, kasama ang tumataas kumpara sa panahong nauna.

### Paano ko ihahambing ang ilang host?
Reports → **Hosts side by side**: isang row bawat binabantayang host sa parehong sukat, bawat isa may sariling halaga ng diamond.

### Paano ako makakakuha ng ulat na ipapadala?
Para sa isang panahon: Reports → **Make the report** ay nagbubukas ng isang-pahinang ulat para sa account at panahon sa bar; sine-save ito ng **Save as PDF** bilang PDF. Awtomatiko ring ginagawa ang buwanang ulat sa simula ng bawat buwan (Settings → Goals & reports). Para sa isang live, tingnan ang [Paano ko ipapadala sa host ang ulat ng isang live?](#how-do-i-send-the-host-a-report-of-one-live)

### Ano ang mga alerto tungkol sa mga di-pangkaraniwang live?
Pagkatapos ng live, sinasabi ng app kung ito ay rekord, napakababa kumpara sa karaniwan mo, o nagbalik ng top gifter pagkatapos ng agwat. Piliin kung alin ang makukuha mo sa Settings → Notifications.

### Gaano kalayo ang saklaw ng mga ito, at ano ang hindi nila nakikita?
Sakop nila ang bawat naka-save na live sa panahon. Sakop lamang ng mga numero ang nakita ng app habang nakakonekta. Kailangan ng Loyalty at New followers ng mga live sa hindi bababa sa dalawang magkaibang linggo bago sila may masabi.

### Paano ko pasasalamatan ang mga nagbigay sa huling live ko?
Analytics → Gifters → **Thank-you list**. Inililista nito ang mga top giver, first-time giver, mga bumalik at bagong follower ng pinakabagong live, na may tatlong **Copy** button: maikling teksto para sa caption, mas mahaba para sa naka-pin na komento, at ang mga @handle lamang. May mabilis na kopya rin ang **Supporters to thank** ng Dashboard. Walang ipino-post ang app; ikaw ang magpe-paste.

### Magkano ang kinita ko bawat buwan?
Analytics → Reports → **Income by month**: mga live, oras, diamonds at tinatayang halaga ng mga ito para sa bawat buwan, kasama ang bahagi ng platform at bayad ng agency kung naka-on ang take-home. I-save ito bilang spreadsheet o pahinang ipi-print. Pagtataya ito mula sa mga gift na nakita ng app, hindi ang bayad ng TikTok; binibilang ng huling column ang mga live na bahagi lang ang nakita ng app.

### Maaari ko bang dalhin ang mga numero ko mula sa TikTok Studio?
Oo, mula sa file. Mag-download ng CSV o XLSX mula sa mga analytics page ng TikTok Studio, pagkatapos Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Suriin ang preview: isinulat ang app nang walang sample ng mga file ng TikTok, kaya ipinapakita nito ang bawat column at itinatanong kung ano ang bawat isa bago mag-imbak ng anuman. Minamarkahang imported ang mga imported na numero, at inaalis silang muli ng **Remove imported numbers…**. Tingnan ang [guide](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Mga katulong sa live at tool para sa host

### Bakit hindi nagsi-sync ang mga follower ng isang account, at paano ko makikita kung ano ang ginagawa nito?
Buksan ang account → Followers. Sinasabi ng linya sa ilalim ng bilang kung ano ang nangyayari: nagbabasa ngayon (na may spinner, tumatakbong bilang at progress bar), kailan dapat ang susunod na pagbasa, o bakit ito naghihintay (hindi maabot ang TikTok, nililimitahan ng TikTok ang pagbasa ng listahan, naka-pause ang monitoring, naka-off o private ang listahan). Muling binabasa ang mga listahan isang beses sa isang araw bilang default; binabasa ngayon ng **Sync**. Ipinapakita ng sidebar at ng header ng account ang parehong bagay habang may tumatakbong check.

### Paano ako maba-babalaan kapag nauubusan ng tao ang room?
Nagbababala ang **Alerts** panel ng co-pilot kapag bumaba ang mga viewer o ang bilis ng chat ng itinakdang bahagi sa loob ng itinakdang oras. Itinatakda ng Settings → Live helpers → Drop alerts ang bahagi, ang oras, ang tahimik na panahon pagkatapos ng babala, at kung viewer, chat o pareho ang babantayan.

### Paano ko malalamang dumating ang isang top supporter?
Sinasabi ito ng co-pilot nang minsan kapag may sumali o unang nagsalita na nasa mga segment na pinili mo, na may opsyonal na tunog. Settings → Live helpers → Supporter arrives. Hindi ipinapadala ng TikTok ang bawat pagsali sa malaking room, kaya maaaring lumabas ang pagdating sa unang komento o gift nila sa halip.

### Ano ang linya sa ilalim ng battle bar?
Ang agwat, gaano kabilis nag-i-score ang bawat panig, at ang kailangan mo bawat minuto para makahabol. Naka-highlight ang huling mga segundo. Itinatakda ng Settings → Live helpers → Battles ang haba ng window na iyon.

### Ano ang makukuha ko pagkatapos ng bawat live?
Isang digest: ang mga pangunahing sandali, ang pinakamalalaking pagbaba ng viewer, sinumang bago sa top gifters mo at hanggang limang mungkahi. Sine-save ito sa Exports at lumalabas sa Activity. Settings → Live helpers → After a live.

### Paano ako maglalagay ng goal bar, leaderboard o mga kamakailang gift sa OBS?
Settings → Live helpers → **Overlays for OBS**, pagkatapos i-restart ang app. Buksan ang `http://127.0.0.1:8765/` para sa mga address (goal bar, leaderboard, mga kamakailang gift, poll at nanalo) at magdagdag ng isa bilang Browser source. Gumagana lamang sila sa PC na ito at ginagamit ang mga kulay ng brand mo.

### Paano ko makikita kung ano ang natitira sa akin pagkatapos ng platform at ng agency ko?
Settings → Goals & reports → Take-home: itakda ang bahagi ng platform at ang bayad ng agency. Ipinapakita naman ng Analytics → Overview ang take-home sa tabi ng tinatayang halaga.

### Maaari bang tumaas nang mag-isa ang live goal?
Oo. Settings → Goals & reports → "Raise the live goal when it is reached", na may hakbang at opsyonal na limitasyon.

### Paano ako magmemensahe sa supporter na tumahimik na?
I-right-click sila → **Copy a message for them**. Pinupunan at kinokopya ang sarili mong template; i-paste ito kung saan mo gustong ipadala. Walang ipinapadala ang app.

### Nakakatulong ba ang mga post sa susunod na live, at anong agwat ang pinakamainam?
Inihahambing ng Analytics → Posts → **Posts and lives** ang live pagkatapos ng bawat post sa karaniwan mo, at ipinapakita kung aling agwat sa pagitan ng pag-post at pag-live ang pinakamahusay, kasama kung ilang post ang batayan nito.

### Paano ko ihahambing ang sarili ko sa isang ibang host?
Analytics → Reports → **Rival**. Piliin ang karibal sa Settings → Goals & reports, o iwanang walang laman para sa binabantayang host na pinakamarami mong kabahaging viewer. Inililista rin nito ang mga gifter nila na hindi pa kailanman nakita sa mga live mo.

### Ano ang forecast?
Tinataya ng Analytics → Overview → **Forecast** ang diamonds para sa mga oras na plano mong mag-live, mula sa mga kamakailang live mo, na may malamang na saklaw. Pagtataya ito, hindi pangako.

### Paano ko itatago ang spam at mamarkahan ang mga salita sa co-pilot?
Settings → Live helpers → Spam and warn words. Ang mensaheng sobrang madalas na inuulit ay hindi isinasama sa mga listahan. Ang "My warn words" ay sarili mong listahan; wala itong sinasabi tungkol sa mga tuntunin ng TikTok.

### Ano ang moderator view?
Ang co-pilot na walang numero ng pera, para sa taong tumutulong sa room. Maaari mo ring piliin kung aling mga panel ang ipapakita nito.

### Mababasa ba ng app nang malakas ang mga gift habang naka-live ako?
Oo, habang bukas ang co-pilot para sa live na iyon. I-click ang speaker button sa co-pilot. Piliin kung ano ang sasabihin at ang pinakamaliit na gift na sulit sa isang linya. Sa PC mo lang ito maririnig; walang ipinapadala sa live. Isara ang co-pilot at hihinto ito. Ang PC na walang naka-install na boses ay nagpapatugtog ng maiikling tunog sa halip.

### Paano ako magpapatakbo ng patas na giveaway?
Co-pilot → Giveaway. Itakda ang tuntunin, basahin ito nang malakas, at pindutin ang Draw. Pinipili ang nanalo ng ligtas na random source ng computer. Ibinibigay ng "Copy proof" ang oras, ang tuntunin, kung ilan ang sumali at ang nanalo. Ang muling pagpili ay itinatala bilang muling pagpili.

### Maaari bang mag-post ang app ng poll o nanalo sa chat?
Hindi. Binabasa lamang ng app ang isang live. Ipinapakita ng tab na Poll ang linyang sasabihin nang malakas, pagkatapos binibilang ang isang boto bawat tao mula sa chat, hangga't bukas ang co-pilot na tumatakbo ang poll.

### Paano ako ipapaalala bago ang isang live na pinlano ko?
Menu ng Co-pilot → **Before you go live…**, o ang button na **Before you go live** sa Live page ng account → Weekly plan. Idagdag ang mga slot mo. Dumarating ang alerto 15 minuto bago; baguhin iyon sa tabi ng "Remind me". Dumarating lamang ito habang tumatakbo ang app.

### Maaari bang tumugon ang ibang tool sa malalaking gift?
Settings → Live helpers → Gift-tier triggers. May isinusulat na linya sa `Triggers/events.jsonl` sa data folder kapag umabot sa isang tier ang gift, at ipinapadala sa `/api/events` kapag naka-on ang mga overlay. Sa PC na ito lamang.

---

## 21. Pakikipagtulungan sa isang team

### Paano ko papayagan ang isang katulong na gumamit ng phone app?
Settings → Phone app → **People who can connect**. I-type ang pangalan nila, piliin ang **Full access** o **View only**, at pindutin ang **Add a person**. Ipinapakita nang minsan ang isang link at code: sina-scan nila ang code, o ipinapadala mo ang link. Dapat nasa parehong network sila ng PC. Huwag ibigay kaninuman ang sarili mong code. Tingnan ang [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Ano ang makikita ng katulong na view-only?
Lahat ng nakikita ng taong may full access: mga live, chat, gift, supporter, recording, analytics at handover note. Nililimitahan ng View only kung ano ang mababago ng isang tao, hindi kung ano ang makikita. Hindi sila makakapag-pause, makakapag-record, makakapagdagdag ng account o, maliban kung payagan mo, makakasulat ng mga tala.

### Sino ang makakabasa ng mga tala ko tungkol sa mga viewer?
Ikaw lamang, sa PC, hangga't hindi mo ino-on ang Settings → Phone app → **Show notes about viewers in the phone app**. Naka-off ito bilang default. Kapag naka-on, mababasa ito ng lahat ng naka-pair sa phone app, at makakasulat nito ang may full access. Iba ang mga handover note sa isang account: laging mababasa iyon ng lahat ng naka-pair.

### Paano ko ititigil ang isang katulong?
Settings → Phone app → People who can connect → ang bin sa tabi ng pangalan nila. Titigil sa paggana ang link nila at puputulin sa loob ng ilang segundo ang teleponong bukas nila. Walang ibang maaapektuhan. Ang **New link** ay nagbibigay sa kanila ng bagong link at tinatapos ang luma.

### Paano ko ipapadala sa host ang ulat ng isang live?
Buksan ang nakaraang live at pindutin ang **Report** (o Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Nagbibigay ang Save HTML ng isang file na bumubukas sa kahit anong browser at napi-print bilang PDF; nagbibigay ang Copy text ng pareho para sa chat app. Pinangangalanan nito ang mga viewer at ang mga gift nila, kaya ipadala lamang ito sa mga taong dapat makakita niyon.

### Maaari bang pumunta ang mga alerto sa Discord o Telegram ng team ko?
Oo, gamit ang sarili mong Discord webhook o Telegram bot: Settings → Notifications → Alerts for a team. I-paste ang link ng Discord webhook, o ang token ng Telegram bot at chat ID, i-on ito at magpadala ng test. Piliin kung aling mga alerto ang pupunta roon sa talahanayan ng Events.

### Ano ang ipinapadala ng alerto sa Discord o Telegram, at sino ang nakakakita nito?
Ang teksto lamang ng mga alertong nilagyan mo ng tsek: ang account, kung ano ang nangyari at kung minsan ang pangalan o mga salita ng isang viewer. Pumupunta ito sa Discord o Telegram, at mababasa ito ng lahat sa channel o chat na iyon. Walang ipinapadala habang naka-off ang channel.

### Ligtas ba sa app ang link ng Discord webhook o token ng Telegram bot ko?
Iniingatan ito sa settings file sa PC na ito, tina-type nang nakatago at hindi kailanman isinusulat sa log. Ipinapadala lamang ito ng app sa sariling mga address ng Discord at Telegram. Ituring ito na parang password; kung tumagas ito, burahin ang webhook o bawiin ang token.

### Ano ang dapat pagkasunduan ng isang team?
Sino ang maaaring makakita ng mga pangalan at gift ng viewer, saan ipinapadala ang mga ulat at alerto, at sino ang nagbubura ng mga file pagkatapos gamitin. May maikling listahan sa [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
