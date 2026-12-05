# Pag-aayos ng problema

## Magsimula rito: tatlong check na lumulutas sa karamihan ng problema

1. **Tingnan ang Logs.** Ang About → **Open logs** (o Ctrl+Shift+G) ay nagsasabi kung ano ang nabigo at bakit, sa simpleng salita. Nasa `<data folder>\Logs` ang mga file.
2. **Tingnan ang ibaba ng sidebar.** Sinasabi nito kung nagbabantay ang app, naka-pause, offline, o nililimitahan ng TikTok.
3. **Tingnan ang bersyon.** Ipinapakita ito ng **About** at nandoon ang update button. Maraming problema ang naayos na sa pinakabagong bersyon.

Hanapin ang problema mo sa ibaba ayon sa kung saan ito nangyayari. Sinasabi ng bawat hilera kung ano ang nakikita mo, bakit, at ano ang gagawin.

- [Pag-install at pagsisimula](#installing-and-starting)
- [Wika](#language)
- [Pagkonekta sa TikTok](#connecting-to-tiktok)
- [Mga alerto sa PC](#alerts-on-the-pc)
- [Mga alerto sa phone mo](#alerts-on-your-phone)
- [Ang phone app](#the-phone-app)
- [Pagre-record](#recording)
- [Panonood at replay](#watching-and-replay)
- [Mga tao, listahan at numero](#people-lists-and-numbers)
- [Storage](#storage)
- [Pag-update](#updating)
- [Sa Mac](#on-a-mac)
- [I-reset ang mga setting](#reset-the-settings)
- [Mag-ulat ng problema](#report-a-problem)

## Pag-install at pagsisimula

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Isang asul na kahon: **Windows protected your PC** | Hindi pirmado ng bayad na certificate ang installer, kaya nagbababala ang Windows tungkol dito tulad ng kahit anong bagong program mula sa maliit na developer | I-click ang **More info**, pagkatapos ay **Run anyway**. Puwede mo munang suriin ang file: tingnan ang "Check your download" sa [pahina ng download](https://tthostkit.github.io/download.html). |
| Dina-download ng PowerShell line ang lahat, pagkatapos ay walang na-set up | Hindi napatakbo ng mas lumang kopya ng install line ang set-up nito sa PC na may default na script policy ng Windows | Patakbuhin ulit ang parehong line: sinisimulan na nito ngayon ang set-up sa paraang pinapayagan ng policy na iyon, at malinaw nitong sinasabi kung may hakbang na nabigo. |
| Parang nakabitin ang install nang ilang minuto | Dina-download ng unang install ang mga bahaging pinagtatakbuhan ng app | Hayaan lang. Kailangan nito ng internet at kadalasang inaabot ng ilang minuto. |
| Hindi magsimula ang app | Sira ang mga file o package nito | Patakbuhin ulit ang installer; inaayos nito ang app at pinananatili ang data at mga setting mo. Pagkatapos ay tingnan ang `Logs\tthostkit.log`. |
| Walang ginagawa ang Desktop icon, o may dalawa | Pinagsasaluhan ng mga PC ang Desktop mo sa pamamagitan ng OneDrive, at ginawa ang icon sa ibang PC | Gamitin ang icon na pinangalanang **TT HostKit (this PC's name)**, o ang entry sa Start menu. Mula sa bersyon 2.0.6, binibigyan ng installer ang bawat PC ng sarili nitong icon. |
| Nagbubukas ang app pero walang account o data | Ibang data folder ang binabasa nito | Settings → Storage → **Data folder**: ang walang laman ay ang default. Ituro ito pabalik sa folder na may data mo at i-restart. |
| Nawawala sa menu ang isang pahinang ginagamit ko | Itinago ito gamit ang **Show these areas** | Settings → Essentials → **Show these areas**: i-on itong muli. Walang binura. |
| Wala ang Logs sa menu | Lumipat ito sa About | About → **Open logs**, o Ctrl+Shift+G. |
| Ibang pahina ang binubuksan ng Ctrl+number kaysa dati | Sinusunod ng mga numero ang menu, na nadagdagan ng Recordings | Ang Ctrl+1 hanggang Ctrl+9 ay Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; ang Ctrl+0 ay About. |
| Nagsasara ang window pero tumatakbo pa rin ang app | Iyon ang setting na **Close button hides to tray** | I-right-click ang tray icon → **Quit**, o i-off ang setting sa Settings → General. |

## Wika

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Nasa wikang hindi ko mabasa ang app | May wikang napili nang hindi sinasadya, o kinuha ng app ang wika ng PC | I-right-click ang tray icon → ang entry na may globo na nagtatapos sa "· Language" → **English**, ang una sa listahan. O buksan ang Settings → General: ang button na may markang **English** sa tabi ng unang setting ay laging nakasulat sa English. Agad magbabago ang app. |
| Lumalabas na walang laman na kahon ang mga letra | Walang font ang PC para sa script na iyon. Ang Windows 11 ay may isa para sa bawat wika ng app; ang mas lumang Windows ay maaaring wala | Bumalik sa English tulad ng nasa hilera sa itaas. Ang pagdaragdag ng wika sa Windows Settings → Time & language ay maaaring mag-install ng mga font nito; pagkatapos ay piliin ulit ito. Pakisuyong [iulat ito](#report-a-problem) kasama ang wika at ang bersyon ng Windows mo. |
| May teksto pa ring nasa English | Ipinapakita ang chat, mga pangalan at pangalan ng gift ayon sa ipinadala ng TikTok; may ilang button ng system (Yes, No, Cancel) at mga type na keyword na nananatiling English; English lang ang help at website | Inaasahan ito. Ang buong pangungusap ng app na naiwan sa English ay kulang na salin: [iulat ito](#report-a-problem). Tingnan ang [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Mali o kakaiba ang basa ng isang salin | Gawa ng makina ang mga salin at hindi pa nababasa ng mga native speaker | [Iulat ito](#report-a-problem), o ayusin mo mismo: tingnan ang [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Nanatili sa lumang wika ang isang window pagkatapos kong magpalit | Ang window na bukas nang mag-isa (replay, co-pilot, live viewer) ay pinananatili ang teksto nito | Isara ang window na iyon at buksan ulit. |
| Nasa ibang wika ang isang lumang alerto sa Activity | Ang mga alerto ay isine-save sa wikang ginamit sa paggawa ng mga ito | Inaasahan ito. Ang mga bagong alerto ay gagamit ng bagong wika. |
| Iba ang wika ng phone app sa PC | May wikang pinili sa phone na iyon | Sa phone: More → Language → **Same as the PC**. |
| Binabalewala ng isang setting ang salitang tinype ko | Kapag may setting na naglilista ng mga keyword na ita-type, mga salitang English lang na ipinapakita ang naiintindihan nito | I-type ang salitang English na ipinapakita sa isang-linyang tulong ng setting. |

## Pagkonekta sa TikTok

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Sinasabi ng sidebar na **Offline - TikTok unreachable** | Naka-off ang VPN, o naka-block ang TikTok sa network mo | Ikonekta ang VPN, o magtakda ng proxy sa Settings → Network. Kusang magpapatuloy ang mga check. |
| May **Issue** ang isang account | Maling username, nabura o na-ban ang account, o pansamantalang block | Buksan ang account para basahin ang huling issue, pagkatapos ay pindutin ang **Check now**. Kung nagbago ang username, idagdag ulit ang account sa bago nitong pangalan. |
| Nabibigo ang bawat account sa mga profile o post check | Binago ng TikTok ang website nito | About → **Update download tools**, pagkatapos ay i-restart. Kung magpapatuloy, [iulat ito](#report-a-problem). |
| Sinasabi ng sidebar o ng isang account na **TikTok is limiting checks** | Sumasagot ang TikTok nang walang data sa ngayon, kadalasan pagkatapos ng maraming request mula sa connection mo | Walang gagawin: magpapahinga ang mga check na iyon nang 15 minuto, pagkatapos ay mas matagal, at kusang magpapatuloy. Naaalala ang pahinga kahit i-restart mo ang app, kaya hindi ito pinaiikli ng pag-restart. Kadalasang gumagana pa rin ang mga live, chat at pagre-record. Kung patuloy itong nangyayari, itaas ang mga interval sa Settings → Monitoring. |
| Napakaraming request, o mga pahina ng bot-check | Masyadong maikli ang mga interval para sa dami ng account | Itaas ang mga interval sa Settings → Monitoring. |
| Sinasabi ng **Add account** na "Not a username" | @username at mga link na tiktok.com/@name lang ang tinatanggap | I-paste ang username (mga letra, digit, _ at ., 2 hanggang 24 na character) o ang link ng profile. Hindi puwede ang link sa isang video o share link. |
| Sinasabi ng isang account na **is private now** | Ginawa itong private ng may-ari nito | Walang mababasa habang private ito. Patuloy na tahimik na nagche-check ang app at magpapatuloy kung maging public ulit ito. |

## Mga alerto sa PC

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Walang pop-up | Naka-on ang Do Not Disturb o Focus ng Windows, o naka-off ang pop-up para sa app na ito | Windows Settings → System → Notifications → **TT HostKit**: On. Sa app, tingnan ang Settings → Notifications at na hindi naka-on ang **Quiet** sa ibaba ng sidebar. |
| Walang pop-up para sa isang account | Naka-off ang mga alerto para sa account na iyon | Buksan ang account → ang mga setting nito → **Alerts on**. |
| Dumarating ang mga pop-up pero walang tunog | Naka-off ang **Toast sound**, o nakatakda sa wala ang tunog | Settings → Notifications → **Toast sound** at **Which sound**. |
| Hindi tumutugtog ang sarili kong sound file | Nalipat ang file o hindi ito .wav | Piliin ulit ito sa Settings → Notifications → **My own sound file**. Ang nawawalang file ay babalik sa tunog ng Windows. |
| Walang dumarating sa gabi | Quiet hours | Settings → Notifications → **Quiet**. |
| Walang sinasabi ang mga voice alert | Sarado ang co-pilot, naka-off o naka-mute ang mga voice alert, o walang naka-install na boses ang PC | Gumagana lang ang mga voice alert habang bukas ang co-pilot para sa live na iyon. I-click ang speaker button sa co-pilot. Kung walang naka-install na boses, pumili ng mga tunog, o magdagdag ng boses sa mga setting ng speech ng Windows. |
| Walang dumarating sa Discord o Telegram | Naka-off ang channel, mali ang link o token, o walang tsek ang alertong iyon | Settings → Notifications → **Alerts for a team** → **Send a test message**. Pagkatapos ay lagyan ng tsek ang alerto sa column ng Discord o Telegram ng talahanayan ng Events, sa ilalim ng Advanced. Pinipigil din ang mga ito ng Do not disturb, quiet hours at ng "Alerts on" ng isang account. |

## Mga alerto sa phone mo

Ang buong gabay, kasama ang set-up, ay [TT HostKit sa phone mo](phone.md#part-1-phone-alerts).

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Hindi dumarating ang test | Hindi naka-subscribe ang phone sa channel na ito | Settings → Notifications: i-scan ulit ang code sa ntfy app, i-on ang **ntfy push to phone**, pindutin ang **Send test to phone**. |
| Dumarating ang test, pero hindi ang mga totoong alerto | Naka-off ang phone switch ng event na iyon | Settings → Notifications: i-on ang phone column para sa mga event na gusto mo. |
| Huli ang dating ng mga alerto sa Android | Pinapatulog ng phone ang ntfy para makatipid ng baterya | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Huminto ang mga alerto pagkatapos ng **New topic** | Nakikinig pa rin ang phone sa lumang channel | I-scan ang bagong code. |

## Ang phone app

Ang buong gabay, kasama ang pairing, ay [TT HostKit sa phone mo](phone.md#part-2-the-phone-app).

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Hindi naglo-load ang pahina sa phone | Magkaibang network, ang firewall, o isang VPN | Parehong Wi-Fi ng PC (hindi mobile data, hindi guest network). Payagan ang **Python** sa mga **Private** network sa Windows Firewall. Kung gumagamit ng VPN ang PC, i-on ang "allow local network access" nito. |
| Lumalabas ang **Pair this phone** | Walang key ang phone na ito, o binago ang key | I-scan ang code sa Settings → Phone app. |
| Gumana kahapon, hindi ngayon | Natutulog ang PC, sarado ang app, o nagbago ang address ng PC | Gisingin ang PC, buksan ang app, i-scan ulit ang code. |
| Sinasabi ng Settings na **could not start on this port** | May ibang program na gumagamit ng port | Settings → Phone app → **Port**: subukan ang 8788. |
| Nakikita ng isang katulong ang **View only** at walang button | Idinagdag sila na may view-only na access | Settings → Phone app → People who can connect → **Full access** sa tabi ng pangalan nila. |
| Hindi nakikita sa phone ang mga tala tungkol sa viewer | Nananatili ang mga ito sa PC hangga't hindi mo ibinabahagi | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Mababasa na ng lahat ng naka-pair ang mga ito. |
| Sinasabi ng **Send to phone** na "Not ready to send" | Naka-off o hindi tumatakbo ang phone app | Settings → Phone app: i-on ito at i-pair nang isang beses ang phone. |
| Hindi mapatugtog sa phone ang isang recording | Hindi ito MP4, o hindi ito ma-decode ng phone | Settings → Live → **Recording format** → MP4 para sa mga susunod na recording. Patugtugin ang isang ito sa PC. |

## Pagre-record

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Hindi nagsisimula ang recording | Nawawala ang ffmpeg | Patakbuhin ang `winget install Gyan.FFmpeg` sa PowerShell, o itakda ang path nito sa Settings → Live. Sa Mac: `brew install ffmpeg`. |
| Hindi nagsisimula ang recording sa kopya mula sa Microsoft Store | Hindi kailanman ini-install ng kopya mula sa Store ang ffmpeg nang mag-isa | Patakbuhin ang `winget install Gyan.FFmpeg` nang isang beses sa PowerShell, pagkatapos ay simulan ulit ang app. |
| Hindi kusang nire-record ang mga live | Naka-off ang auto-record | Settings → Live → **Auto-record lives**, o i-on ito para sa isang account sa mga setting ng account na iyon. Sinasabi ng Recordings → **Status and missed lives** kung aling mga account ang nire-record at bakit hindi ang iba. |
| Hindi ko alam kung na-record ang isang live | May listahang itinatago ang app | Inililista ng Recordings → **Status and missed lives** ang bawat live na hindi na-record o bahagi lang, kasama ang dahilan, at ang mga oras na hindi nakatingin ang app. |
| Nakalista ang "May have been missed", pero walang naka-live | Ang alam lang ng app ay hindi ito nakatingin nang dalawampung minuto o higit pa | Walang gagawin. Sinasabi nito kung kailan hindi nagbabantay ang app, hindi na may nangyaring live. |
| Humihinto ang recording pagkalipas ng ilang oras | Naabot ang maximum na haba ng recording | Settings → Live → **Maximum recording length**. Puwede itong itakda bawat account. |
| Nawawala ang mga lumang recording | Nakatakda ang **Recordings to keep per account**, o inaalis ang mga ito ng isang patakaran sa paglilinis | Settings → Live: ang 0 ay itinatago ang lahat. Ipinapakita ng About → Manage data ang mga patakaran sa paglilinis. Markahan ang isang recording ng **Keep for ever** sa pahina ng Recordings at walang mag-aalis nito. |
| Wala ang **Clip with captions…**, o sinasabing hindi ito kaya ng ffmpeg | Walang recording ang live, o walang subtitles filter ang ffmpeg na ito | Kailangan ng mga clip ang recording ng bahaging iyon. I-install ang buong ffmpeg: `winget install Gyan.FFmpeg`. |
| Napakalaki ng mga recording | Itinatago ang mga ito nang eksakto kung paano ipinadala ng TikTok | Settings → Live → **Make recordings smaller**. Pinaliliit ng app ang bawat isa pagkatapos ng live. |
| Hindi na-record ang isang live at may error na mula sa lumang bersyon sa Logs | Luma na ang naka-install na kopya | About → update, o patakbuhin ang pinakabagong installer. |

## Panonood at replay

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Ipinapakita ng viewer ang **Can't play this stream** | Nag-expire ang address ng stream, o natapos ang live | Isara ang viewer at buksan ulit. |
| May chat ang replay pero walang video | Hindi na-record ang live na iyon, o ang bahaging iyon nito | I-on ang auto-record para mapanatili ang video sa susunod. Nase-save ang chat, gift at mga numero para sa bawat live na sinasalihan ng app (Settings → Live → **Auto-connect to live chat**). |
| Ipinapakita ang isang guest bilang **Guest #123456** | Numero lang ang ibinibigay ng TikTok para sa mga guest | Mapupunan ang pangalan kapag nag-chat, nag-like o nagka-rank sila, at mula noon sa bawat live. |
| Ipinapakita ng battle bar ang **Host 1234**, hindi pangalan | Sumali ang app sa gitna ng battle; pinapangalanan ng TikTok ang mga host kapag nagsimula ang battle | Lalabas ang mga pangalan kapag nagsimula ang susunod na battle at maaalala ang mga ito para sa live na iyon. |
| Walang battle o game score sa replay ng lumang live | Hindi isine-save ang mga score bago ang bersyon 1.4.0 (battles) at 1.5.0 (multi-guest points) | May mga ito ang mga live na na-save mula noon. |
| Kumikislap ang window sa unang pagbukas ng Browse | Lumang bersyon | Mag-update: naayos ito sa 2.0.3. |

## Mga tao, listahan at numero

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Mas maikli ang listahan ng follower kaysa sa bilang ng profile | Bahagi lang ng malaking listahan ang ibinibigay ng TikTok, mga 10,000 tao | Inaasahan ito. Itinatago ng app ang lahat ng naibigay dito at wala itong minamarkahang wala na maliban kung halos buong listahan ang bumalik. |
| Humihinto sa 100 hilera ang isang listahan | Naglo-load ang mahahabang listahan nang tig-100 | Pindutin ang **Show more** sa ilalim ng listahan. |
| Mukhang mali ang mga halaga ng pera | Pagtataya ang halaga ng isang diamond na puwede mong itakda | Settings → Insights & clips → **Value of one diamond** at **Currency symbol**. Puwedeng magkaroon ng sarili ang bawat account. |
| Sinasabi ng isang analytics view na walang maipapakita | Walang live sa napiling panahon | Pumili ng mas mahabang panahon sa itaas ng Analytics. |
| Nawawala ang mga button o tab ng Analytics | Makitid ang window | Nasa ilalim ang mga ito ng **More**, **More views** o **More lenses** sa dulo ng bawat hilera. |
| Maling mga numero ang na-import mula sa file ng TikTok Studio | Maling nahulaan ng app ang isang column; nag-iiba ang mga pangalan ng column ng TikTok | **Remove imported numbers…**, mag-import ulit, at itakda mo mismo ang bawat column sa preview. |
| Pinisil na parang hibla ang isang panel | Lumang naka-save na divider | I-drag ang agwat sa pagitan ng mga panel. Mula sa 2.2.0, hindi na naaalala ang pinisil na panel. |

## Storage

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Napupuno ang disk | Nag-iipon ang mga recording | About → **Manage data**: alisin ang mga recording na mas luma kaysa sa ilang araw, o limitahan ang kabuuang laki nila. Tingnan din ang **Make recordings smaller** at **Recordings to keep per account**. |
| Inalis ko ang isang account pero nananatili ang mga file nito | Hindi nalagyan ng tsek ang kahon na **Also remove its library** nang alisin ito | Nasa data folder ang mga file sa ilalim ng Recordings, Downloads at ChatLogs, sa folder na may pangalan ng account. Burahin ang mga folder na iyon, o idagdag ulit ang account at alisin ito nang may tsek ang kahon. |
| Sinasabi ng isang mensahe na **database was restored from a backup** | Nasira ang file na may hawak ng mga listahan (accounts, lives, activity), halimbawa dahil sa pagkawala ng kuryente o puno ang disk | Walang gagawin. Inilagay sa lugar nito ang pinakabagong pang-araw-araw na kopya at itinabi ang nasirang file. Hiwalay ang mga recording at chat file at hindi apektado; ang anumang nakalista pagkatapos ng kopya ng araw na iyon ay nawawala sa mga listahan. |
| Gusto ko ng mas lumang kopya ng database | Isa kada araw ang itinatago ng app sa loob ng isang linggo | Isara ang app. Sa data folder, hawak ng `Backups` ang isang file para sa bawat araw, na may petsa sa pangalan (`tthostkit-<date>.sqlite3`; ang kopyang ginawa bago ang bersyon 2.2 ay nagsisimula sa mas lumang pangalan at pareho ang paggana). Kopyahin ang gusto mo sa ibabaw ng `tthostkit.sqlite3` sa data folder, pagkatapos ay simulan ang app. |
| May pares ng file ang `Backups` na nagtatapos sa `-wal` at `-shm` na hindi ko ginawa | Iniwan ng isa pang kopya ng app, na nagsimula habang walang laman ang nakita nitong data folder, ang mga side file nito sa tabi ng database mo | Walang gagawin. Mula sa bersyon 2.2.1, inililipat ng app ang mga ganoong side file sa `Backups` at binubuksan ang database mo nang wala ang mga ito, dahil ang pagbubukas ng dalawa nang magkasama ay maaaring magpawalang-laman nito. Walang binubura, at hindi ginagalaw ang sariling mga side file ng database mo. |
| Ang database ay tinatawag na `tthostkit.sqlite3` at ang log ay `tthostkit.log`, hindi ang mga lumang pangalan | Pinalitan ng pangalan ng bersyon 2.2 ang mga ito | Pinapalitan ng app ang pangalan ng mga lumang file sa unang pagsisimula nito pagkatapos ng update. Kung ginagamit ang isang file noon, susubukan ulit ito sa susunod na pagsisimula; walang nawawala sa pagitan. |
| Gusto kong nasa ibang drive ang lahat | Puwedeng ilipat ang data folder | Isara ang app, ilipat ang folder, pagkatapos ay itakda ang Settings → Storage → **Data folder** sa bago nitong lugar. |
| Gusto kong nasa ibang PC ang lahat | May tool para rito | Settings → Storage → **Move to another PC**. Kinokopya ito nang isang beses at pinapalitan ang mga listahan sa kabilang PC; hindi ito nagsasama. |
| Pagkatapos mag-import ng file mula sa ibang PC, wala na ang mga lumang listahan | Pinapalitan ng pag-import ang mga account, live, post, aktibidad at tao | Nasa `Backups` ng data folder ang database mula bago nito, na may "replaced" sa pangalan. Isara ang app at kopyahin ito sa ibabaw ng `tthostkit.sqlite3` para bumalik. Hindi ginalaw ang mga recording at chat file. |

## Pag-update

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Nabibigo ang update button | Naantala ang download o hindi tumugma sa checksum nito, o hindi ma-install ang isang package | Walang nawawala: ibinabalik ng nabigong update ang lumang bersyon. Subukan ulit, o patakbuhin ang pinakabagong installer. |
| "This release is not signed with the project's key; nothing was installed" | Sinusuri ng app ang signature ng bawat update at wala nito ang isang ito, o mali | Walang na-install at walang nawawala. Subukan ulit mamaya. Kung mananatili ito, huwag i-install nang mano-mano ang release na iyon: [iulat ito](#report-a-problem). |
| Bumalik ang app sa lumang bersyon pagkatapos mag-update | Hindi nagsimula sa PC na ito ang bagong bersyon, kaya binawi ng app ang update | Hindi nito ia-install ulit ang bersyong iyon nang mag-isa sa loob ng isang linggo. Tingnan ang Logs para sa dahilan at [iulat ito](#report-a-problem); ang **Install and restart** sa pahina ng About ay susubok ulit kapag pinili mo. |
| Ipinapakita pa rin ng app ang lumang bersyon | Hindi pa ito nagre-restart | I-right-click ang tray icon → **Quit**, pagkatapos ay buksan ulit ang app. |

## Sa Mac

Beta ang bersyon sa Mac na hindi pa nasusubukan sa totoong Mac. Tingnan ang [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| "No Mac download for this chip yet" | Walang mga Mac file ang release na iyon | Gamitin ang pinakabagong release; kasama ang mga Mac file mula sa 2.0.6. |
| Hindi nagbubukas ang app sa Apple-silicon Mac | Para sa Intel ang build at kailangan nito ng Rosetta | Sa Terminal: `softwareupdate --install-rosetta` |
| Hindi nagsisimula ang recording | Hindi naka-install ang ffmpeg | Sa Terminal: `brew install ffmpeg` (nasa brew.sh ang Homebrew). |
| Nabibigo ang pagre-record ng app, o itim ang larawan | Hindi pa pinahihintulutan ang Mac na mag-record ng screen | System Settings → Privacy & Security → Screen Recording → payagan ang TT HostKit, pagkatapos ay magsimula ulit. |
| Naka-block ang na-download na .dmg | Hindi ito pirmado | Mag-install gamit ang line sa Terminal sa halip. |
| Kusang nagsara ang app nang lumabas sa presentation mode | Naayos sa 2.2.3 | Mag-update sa pinakabagong bersyon. Nakita lang ito sa mga awtomatikong pagsusuri sa Mac. |

## I-reset ang mga setting

Isara ang app, palitan ang pangalan ng `%APPDATA%\TTHostKit\settings.json` (sa Mac: `~/Library/Application Support/TTHostKit/settings.json`), at simulan ulit ang app. Wala sa file na iyon ang mga account, recording at kasaysayan mo at hindi ito ginagalaw.

## Mag-ulat ng problema

[Magbukas ng issue](https://github.com/tthostkit/tthostkit/issues/new/choose) at isama ang:

1. ang bersyon ng app, mula sa **About**;
2. Windows o Mac, at ang bersyon nito;
3. ang ginawa mo, ang inaasahan mo, at ang nangyari sa halip;
4. ang huling 50 linya ng `Logs\tthostkit.log`. Alisin ang anumang username na ayaw mong maging public.
