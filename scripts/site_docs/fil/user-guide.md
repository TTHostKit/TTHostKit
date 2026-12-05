# Gabay ng user

Bawat page ng TT HostKit, mula itaas hanggang ibaba ng menu. Para sa mga sagot na hakbang-hakbang ("paano ko…?") tingnan ang [FAQ](faq.md).

## Mga nilalaman

1. [Paglilibot sa app](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [Ang live co-pilot at mga tool para sa live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Mag-capture at mag-share](#capture-and-share)
12. [Settings](#settings)
13. [Ang phone app](#the-phone-app)
14. [Pakikipagtrabaho sa team](#working-with-a-team)
15. [About at Logs](#about-and-logs)
16. [Pamamahala ng data](#data-management)
17. [Tray icon](#tray-icon)
18. [Mga keyboard shortcut](#keyboard-shortcuts)
19. [Pag-sign in sa TikTok (opsyonal)](#signing-in-to-tiktok-optional)
20. [Ano ang sakop at hindi sakop ng mga numero](#what-the-numbers-do-and-do-not-cover)
21. [Data ng ibang tao](#other-peoples-data)

## Paglilibot sa app

### Ang menu

Ang menu sa kaliwa ay may dalawang grupo. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings at About. Sa itaas nito, hinahanap ng **Jump to…** ang kahit ano habang nagta-type ka.

Sa ibaba ng sidebar, may card na nagsasabi kung ano ang ginagawa ng app (Watching, Someone is live, Recording, Paused, Offline o Do not disturb) at kung ilang account ang live at nire-record. Sa ilalim nito ay apat na button:

| Button | Ano ang ginagawa nito |
|---|---|
| **Pause** / **Resume** | Itinitigil at ibinabalik ang lahat ng check |
| **Capture** | Binubuksan ang Capture menu: screenshot, record, presentation mode |
| **Quiet** | Do not disturb: tuloy ang mga check, humihinto ang mga alerto |
| **Light** / **Dark** | Pinapalitan ang theme |

Ang pin sa itaas ng sidebar ang nagpapanatiling bukas nito o hinahayaan itong lumiit sa mga icon; kapag maliit, bumubukas ito kapag itinuro mo.

Puwede mong alisin sa menu ang mga bahaging hindi mo ginagamit: tingnan ang [Show these areas](#show-these-areas).

**Menu sa kaliwa o sa kanan.** Inililipat ito ng button sa tabi ng pin sa itaas ng menu sa kabilang gilid. Ito rin ang Settings → General → **Sidebar side**: Left, Right, o Follow the language (kanan para sa Arabic at Urdu, kaliwa para sa bawat ibang wika). Agad itong lumilipat, walang restart.

### Back at Forward

*Binago sa 2.3.1 (5 Disyembre 2026): wala na ang hanay ng mga naunang page; i-right-click ang **Back** para sa mga kamakailang page. Habang may napiling isang account, sinasabi ito ng simula ng bar ("Showing @… only") kasama ang **Show all accounts**. Ang setting ng Back and Forward bar ay nagtatago na lang ngayon ng Back at Forward: laging nananatili ang account switch.*

Ang bar sa itaas ng bawat page ay nagpapakita kung saan ka nanggaling: ang huling ilang page, tapos ang page na bukas ngayon ay nakadiin (bold). I-click ang naunang page para diretsong bumalik doon. Ang **Back** at ang forward na arrow ay nasa kanang itaas. Bumabalik ang bawat page kung paano mo ito iniwan: parehong account, parehong tab at parehong lugar sa page. Ganoon din ang ginagawa ng **Alt+Left** at **Alt+Right**, at ng back at forward na side button ng mouse (sa Browse, ang mga button na iyon ay bumabalik at sumusulong sa web page). Itinatago ng Settings → General → **Back and Forward bar** ang bar; gumagana pa rin ang mga key at mouse button.

### Isang account, o lahat

*Binago noong 5 Disyembre 2026, pagkatapos ng 2.3.0: wala nang sariling account box ang Activity, Recordings, Search at Analytics; ang switch sa itaas na lang ang mayroon. Habang All accounts ang nakasaad dito, binabanggit ng Analytics sa tabi ng pamagat nito ang account na ipinapakita nito.*

Ang **account switch** sa itaas ng bawat page, sa tabi ng Back, ay nagsasabi kung kaninong mga numero ang ipinapakita ng app: **All accounts**, o isang account. Pumili ng isa at susunod ang bawat page: ang mga card at counter ng Dashboard, Activity, Recordings, Search, ang listahan sa Live page at Analytics. Naka-highlight ang switch habang may napiling isang account, at ang **✕** sa tabi nito ay nagbabalik sa lahat ng account. Ang pagpili ng account sa account box ng Activity, Recordings, Search o Analytics ay nagtatakda rin ng switch. Pinananatili ng Accounts page ang buong listahan nito at ipinapakita ang napiling account. Dumarating pa rin ang mga alerto para sa bawat account. Natatandaan ang pinili kapag isinara ang app.

### Apat na nakagawiang gumagana kahit saan

1. **Ang arrow at ang tatlong tuldok.** Sa isang table, may arrow sa dulo ng bawat row na nagbubukas nito at tatlong tuldok na nagbubukas ng menu nito. Nagbubukas din ang double-click at Enter. Ang isang click ay pumipili lang ng row.
2. **Right-click.** Ang bawat account, tao, nakaraang live at activity entry ay may menu na may lahat ng paraan papasok dito. Ito ang parehong menu na binubuksan ng tatlong tuldok.
3. **Ctrl+K.** Hinahanap ng "Jump to…" ang kahit anong account, viewer, follower, page o aksyon habang nagta-type ka.
4. **Hover.** Ang bawat button at setting ay may isang linyang tip.

![Jump to anything](images/dark_jump.png)

### Mga listahan at table

Ang mahahabang listahan ay nagpapakita ng 100 row sa isang pagkakataon na may **Show more** sa ilalim. Umaangkop ang mga page sa maliit na window: bumabalot ang mga hilera ng button at nagpapatong ang magkatabing panel.

**May litrato ang mga tao** sa tabi ng pangalan nila sa bawat table, o ang inisyal nila kung walang na-save na litrato. Ang mga salitang naghahanay ng row sa isang uri, gaya ng "regular", "rising", "finished" o "above", ay iginuguhit bilang maliliit na may-kulay na label. Ang gitling (–) ay nangangahulugang walang numero ang app, hindi zero.

**I-export ang kahit anong listahan.** I-right-click ang kahit anong listahan o table at piliin ang **Export this list (CSV)** o **Copy this list**. Ise-save ang buong listahan, hindi lang ang mga row na nakikita, sa folder na `Exports`. Maraming listahan ang may **Export** button din.

**Sinasabi ng kulay kung nasaan ang isang numero.** Ang numerong may hatol ay iginuguhit sa kulay nito, at laging nasa tabi nito ang salita: berde para sa mas mataas sa karaniwan mo, pagtaas ("+12%") o post na sumisikat, pula para sa mas mababa sa karaniwan mo o pagbaba ("−8%"). Ang mga number card sa Dashboard at sa Analytics ay may kulay ding gilid at numero: sa Dashboard, pula kapag may account na live o may account na hindi ma-check, amber kapag may ibang nangangailangan ng pansin, berde kapag maayos ang lahat at may na-record; sa Analytics, berde o pula ayon sa pagbabago kumpara sa naunang panahon.

**Buong row lang.** Ang row na hindi kasya nang buo sa itaas o ibabang gilid ng table o listahan ay hindi iginuguhit hangga't hindi ito kasya, at humihinto ang mouse wheel sa gilid ng row. Ang table na mas malapad kaysa sa panel nito ay nag-i-scroll pahalang, at ang pagturo sa cell na putol ang text ay nagpapakita ng buong text.

**Pag-uri at laki.** I-click ang heading ng column para i-sort ang buong listahan (ulit para baligtarin, pangatlong beses para bawiin). I-drag ang gilid ng heading para baguhin ang laki ng column, at ang puwang sa pagitan ng dalawang panel para baguhin ang laki nila. Natatandaan ng app kung saan mo iniwan ang divider.

**Details.** I-right-click ang row → **Details** para makita ang nasa likod ng mga numero nito: mga gift at komento ng isang tao, sino ang nagpadala ng gift, ano ang nangyari sa isang highlight, kumusta ang isang battle.

![Details: one person's gifts in a live](images/dark_details.png)

### Mga naka-pin na account

Buksan ang isang account at pindutin ang **Pin**, o i-right-click ito kahit saan → **Pin to the top of every list**. Ang naka-pin na account ay nauuna sa bawat listahan ng mga account sa app, may maliit na pin sa tabi ng pangalan. Mag-pin ng kasing-dami ng gusto mo; **Unpin** mula sa parehong lugar.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Ang home screen mo. Binabati ka nito, at sa kanang itaas ay may **Customise**, **Add account** at **Check all**.

*Binago sa 2.3.1 (5 Disyembre 2026): **All good** ang sinasabi ng **Needs attention** kapag walang nangangailangan ng pansin, at ang pag-click sa **Live right now**, **Recorded** o **New posts** ay nagbubukas ng Live, Recordings o Activity. Karaniwang button na ngayon ang **Check all**.*

**Apat na counter** ang una: live ngayon, na-record sa loob ng 7 araw, mga bagong post sa loob ng 7 araw, at kung ilang bagay ang nangangailangan ng pansin mo. Ituro ang **Needs attention** para mabasa kung ano ang mga iyon.

Sa ilalim ng mga ito, ang page ay isang hanay ng mga seksyon. May seksyon lang kapag may maipapakita ito.

| Seksyon | Ano ang ipinapakita nito |
|---|---|
| **Live now** | Lahat ng naka-live, bawat isa ay may **Watch** button. I-right-click ang row para sa menu ng account. |
| **Recorded and missed** | Ang pinakabagong mga recording kasama ang haba at laki; i-click ang isa para patugtugin ito kasama ang chat nito. Sa ilalim nila, ang anumang live sa nakaraang 7 araw na hindi na-record, kasama ang dahilan. |
| **Last live against usual** | Para sa bawat account, ang diamonds, peak viewers at haba ng pinakabago nitong natapos na live, minarkahang above, below o as usual. I-click ang row para buksan ang live na iyon. |
| **This week** | Diamonds, at take-home kung binuksan mo ito, para sa mga account na nakatanggap ng gift sa nakaraang 7 araw. |
| **Supporters to thank** | Ang mga top giver ng pinakabagong mga live. Kinokopya ng **Copy thank-you list** ang mga pangalan bilang plain text. |
| **Space left** | Libreng espasyo sa disk na may hawak ng data mo, na may babala bago huminto ang pagre-record, at **Manage data** button. |
| **Follower trend** | Chart para sa isang account sa loob ng 24 oras, 7 araw, 30 araw o buong panahon. |
| **Recent activity** | Ang mga pinakahuling pangyayari. I-right-click ang isa para i-replay ang sandali o buksan ang account; binubuksan ng **View all** ang Activity. |

Ang "Usual" ay ang gitnang halaga ng sampung naunang live ng account na iyon. Ang live ay mas mataas o mas mababa kapag lampas ito o kulang ng 40% mula rito, at kapag wala pang tatlong naunang live, sinasabi ng seksyon na hindi pa sapat.

Itinatago ng **Customise** ang mga seksyon at binabago ang pagkakasunod nila: alisin ang tsek para itago, o mag-drag o gamitin ang **Move up** at **Move down**. Ibinabalik ng **Reset** sa window na iyon ang lahat. Ang Home ng phone app ay nagpapakita ng parehong mga seksyon sa parehong pagkakasunod.

## Live
![Live](images/dark_live.png)

Dalawang trabaho sa isang page: tingnan kung sino ang naka-live ngayon, at i-replay ang mga nakaraang live.

### Ang listahan sa kaliwa
Bawat account na binabantayan mo. Una ang **Live now**, kasama kung gaano na sila katagal naka-live, ilan ang nanonood, at REC mark habang nire-record. Kasunod ang **Offline**, kasama kung kailan huling nag-live ang bawat isa at ilan sa mga live nila ang naka-save. Nauuna ang mga naka-pin na account sa bawat grupo. Maghanap sa kanang itaas; i-right-click ang account para sa menu nito.

### Pagtingin sa isang live
Pumili ng account na live. Tumutugtog ang video sa kaliwa at nasa kanan ang mga tab. Sa makitid na window, lumilipat ang mga tab sa ilalim ng video. Kapag kaunti ang espasyo ng mga tab, umiikli ang mga pangalan nila, at pagkatapos mga simbolo na lang ang makikita; ituro ang simbolo para sa pangalan nito.

| Tab | Ano ang ipinapakita nito |
|---|---|
| Chat | Mga komento, gift, follow at pagpasok habang nangyayari. I-click ang pangalan para sa menu ng taong iyon. |
| Gifts | Bawat gift, pinakabago muna. |
| Top gifters | Lahat ng nag-gift mula nang kumonekta ang app: diamonds, gift at bahagi. |
| Ranking | Ang sariling leaderboard ng TikTok para sa room. Nagpapadala ang TikTok ng kasalukuyang top ilan; itinatago ng app ang lahat ng na-rank nito. |
| People | Lahat ng nakita sa room at ang ginawa ng bawat isa. I-filter ayon sa role o maghanap ayon sa pangalan. |
| Guests | Sino ang nasa screen kasama ang host. Lumalabas ang mga pangalan kapag inilantad na ito ng TikTok o ng chat. |
| Stats | Nanonood ngayon, peak, kabuuang viewers, tagal ng live, mga komento, gift, diamonds, gifters, follow at likes. |

![Battle bar: a team battle, one against one, four sides, and a finished battle](images/battle_bars.png)

Sa itaas ng video:

1. **Battle bar.** Sa battle: parehong score, ang hatian, ang natitirang oras at ang top supporters ng bawat panig, tapos ang resulta. Sa team battle, ang bawat team ay isang panig, pinangalanan ng mga host nito, na may sariling puntos ng bawat host sa ilalim. Ang tatlo o higit pang panig ay ipinapakita bilang listahang may ranggo.
2. **Game board.** Sa multi-guest na live: ang puntos ng lahat ng nasa screen, pinakamataas muna, may marka ang host.

Mga kontrol sa header ng viewer: mute at volume, **Record**, **Mark** (Ctrl+M) para i-flag ang isang sandali, ang co-pilot, buksan sa Browse, at isara.

Ang **Before you go live** sa Live page ng isang account ay nagbubukas ng checklist at lingguhang plano mo. Tingnan ang [Before you go live](#before-you-go-live).

### Mga nakaraang live
![Past lives of an account](images/dark_live_past.png)

Pumili ng kahit anong account at piliin ang **Past lives** (ito lang ang view para sa offline na account). Ang bawat naka-save na live ay isang row na may petsa, haba, peak viewers, diamonds, gifters, mga komento at kung may recording. I-click ang heading para mag-sort at gamitin ang kahon para maghanap ng live. Pindutin ang arrow sa dulo ng row (o double-click, o Enter) para buksan ang live, at ang tatlong tuldok para sa menu nito.

![A past live's Stats tab](images/dark_pastlive_stats.png)

Ang nakaraang live ay may apat na tab:

1. **Replay.** Ang recording kasama ang lahat ng iba pang gumagalaw nang sabay. Tingnan sa ibaba.
2. **Stats.** Anim na pangunahing numero, chart bawat minuto, ang mga battle at laro ng live na iyon, at mga highlight.
3. **Gifts.** Top gifters, pinakamalalaking gift at uri ng gift para sa buong live.
4. **People.** Lahat ng nakita, ang pinakaaktibong chatter, mga guest at bagong follower.

Magbukas ng gift, guest, battle o highlight sa mga tab na iyon (arrow, o double-click) para ilipat ang Replay sa sandaling iyon. Gumagawa ang **Report** ng page tungkol sa live na ito na ipapadala sa host: tingnan ang [A report of a live to send](#a-report-of-a-live-to-send).

### Replay
![Replay with the chat moving in step](images/dark_replay.png)

Ang Replay ay nakaayos tulad ng live viewer, na may parehong pitong tab sa parehong pagkakasunod. Ipinapakita ng bawat tab ang live kung paano ito noong sandaling pinapatugtog, kaya nagbabago ang Top gifters, Ranking, Guests at Stats habang tumutugtog ang recording, at lumilitaw ang battle bar at game board sa itaas ng video kapag naroon ang mga ito.

1. **Timeline.** Ipinapakita ng lila ang mga na-record na bahagi. Ang dilaw na marka ay ang pinakamalalaking gift, asul ang pagpasok ng mga guest, pula ang pagsisimula o pagtatapos ng battle. Ang susi sa ilalim ng bar ay nagpapangalan sa bawat kulay kasama ang bilang. Ituro ang malapit sa marka at sinasabi ng caption sa itaas ng bar ang oras at kung ano ito; i-click para lumukso roon. Ang click sa marka ay magsisimula tatlong segundo bago ito, para makita mo itong mangyari. I-click ang kahit saan pa para lumukso sa puntong iyon, o mag-drag.
2. **Chat tab.** I-filter ayon sa lahat, chat, gift, o follow, guest at battle. Maghanap ayon sa salita o tao. I-click ang linya para lumukso roon. Pinapanatili ng **Follow the video** ang listahan sa kasalukuyang sandali.
3. **Mga kontrol.** Play, 10 segundo pabalik at pasulong, bilis mula 0.5× hanggang 4×, volume, at buksan ang file.
4. **Maraming recording** ng isang live ay pinagsasama sa isang timeline. Kung walang recording, tuloy ang chat at mga gift nang walang video.
5. **Walang recording kahit isa?** Tinatahak ng Replay ang chat at mga gift sa sarili nilang orasan.

![The Replay timeline: a caption over a mark, and the colour key under the bar](images/dark_replay_timeline.png)

![Top gifters at the moment being played](images/dark_replay_gifters.png)

**Buong live.** Ang huling tab ang hindi gumagalaw kasama ng video. Sakop nito ang live mula simula hanggang katapusan:

1. Sampung numero: tagal ng live, peak at kabuuang viewers, diamonds at tinatayang halaga nila, gift, gifters, komento, bagong follow at likes.
2. **What stands out**: ang top gifter at ang bahagi nila, kung gaano kakaunti ang nagbigay ng kalahati ng diamonds, ang pinakamalaking gift, ang pinakaabalang minuto, at kung magkano ang ibinigay sa mga battle.
3. **Top gifters, whole live**: lahat ng nag-gift, may ranggo, kasama ang bahagi, gift, pinakamalaking gift at unang gift.
4. **How gifting was spread**: ang bahagi ng top 1, 5 at 10 gifter, mga gift ayon sa laki, at ang bahaging ibinigay sa unang at huling sampung minuto.
5. **Biggest gifts**, **Gift types**, ang chart bawat minuto, **Battles**, **Games on screen**, **Most active in chat** at **Highlights**.

Magbukas ng row para patugtugin ang sandaling iyon. Sa Top gifters tab, magpalit sa pagitan ng **Up to this moment** at **Whole live**.

![The whole live, start to finish](images/dark_replay_whole.png)

Nananatiling mabilis ang Replay sa napakaabalang mga live: ang may mahigit 100,000 naka-save na sandali ay bumubukas sa loob ng wala pang isang segundo.

### Clip na may caption
Sa replay, ang **Clip with captions…** ay pumuputol ng bahagi ng recording, hanggang sampung minuto, bilang patayong video (1080×1920) na may chat ng bahaging iyon na nakasulat sa mismong video, at mga gift bilang naka-highlight na linya. Piliin ang posisyon (itaas, gitna o ibaba, malayo sa sariling mga button ng TikTok), ang laki, madilim na kahon sa likod ng bawat linya at kung ilang linya ang sabay na lalabas.

Ang hindi nito ginagawa: ang mga caption ay ang chat, hindi ang sinabi. Hindi ginagawang text ng app ang pagsasalita. Naroon lang ang button kapag na-record ang live, at kailangan nito ng ffmpeg. Hindi binabago ang recording mismo, at hindi kailanman pinapalitan ng clip ang mas lumang clip. Ise-save ang mga clip sa `Clips/<account>` sa ilalim ng data folder.

![Make a clip with captions: the stretch, the position and the size](images/dark_clip_captions.png)

### Ulat ng live na ipapadala

Magbukas ng nakaraang live at pindutin ang **Report**; sa Analytics ito ay Host → Broadcasts → **Export** → **Report to send to the host…**. Makakakuha ka ng isang page tungkol sa live na iyon: kailan ito at gaano katagal, peak at average na viewers, diamonds at tinatayang halaga nila (at take-home, kapag naka-on), mga bagong follower at komento; sino ang pasasalamatan (top giver, mga unang beses na nag-gift, mga supporter na bumalik); ang pinakamalalaking gift, guest at resulta ng battle; ano ang uulitin; at kung paano nahambing ang live sa karaniwan ng account.

Ise-save ito ng **Save HTML** bilang isang file na bubukas sa kahit anong browser, pati sa phone. Para gumawa ng PDF, buksan ito sa browser at i-print. Inilalagay ng **Copy text** ang parehong ulat sa clipboard bilang plain text para sa chat app. Gumagawa ang **Summary card** ng larawan ng recap. Habang naka-on ang **Digest after every live** (Settings → Live helpers, naka-on bilang default), kusang sine-save din ang ulat sa Exports folder pagkatapos ng bawat live na sinundan ng app, at ang alertong "After the live" ay may **Report** button na nagbubukas nito.

Pinangangalanan ng ulat ang mga viewer at ang ibinigay nila. Ipadala lang ito sa mga taong dapat makakita niyon. Wala itong ipinapadala sa kahit sino: ikaw ang magpapadala. Ginawa ito mula sa nakita ng app habang konektado ito; kung kulang para maghambing, sinasabi nitong "not enough yet".

![A report of one live, ready to send to the host](images/dark_live_report.png)

## Browse
Isang buong TikTok browser sa loob ng app, gawa sa Chromium. Nasa kaliwa ang mga account na binabantayan mo; i-click ang isa para buksan ang profile nila, tapos magpalit-palit sa profile, mga video at live. I-click ang video para patugtugin ito sa panel sa kanan, kung saan puwede mo rin itong i-save. Tumatanggap ang address bar ng kahit anong TikTok link.

## Accounts
![Accounts](images/dark_accounts.png)

Ipinapakita ng listahan sa kaliwa ang bawat account kasama ang takbo ng follower nito at pill para sa Live, Issue, Pending o Disabled. Nauuna ang mga naka-pin na account. I-right-click ang account para sa menu nito.

Tumatanggap ang **Add account** ng mga @username at TikTok profile link, isa o marami, at wala nang iba. Habang nagpa-paste ka, sinasabi ng kahon kung aling mga account ang idaragdag nito at aling mga piraso ang hindi username. Mga public na account lang ang mababantayan, at walang login na ginagamit.

Para sa napiling account:

1. **Header:** pangalan, @username, bio, followers, following, likes at posts, at **Pin**.
*Binago sa 2.3.1 (5 Disyembre 2026): ang mga button ay **Watch live** (habang live), **Check now**, **More** at ang **Monitoring** switch. Nasa **More** ang **Browse their TikTok**, **Overrides…** at **Stop watching and remove…**; wala na ang basurahan sa tabi ng switch.*

2. **Mga button:** **Check now**, **Watch live** (habang live), **Browse**, **Overrides**, ang **Monitoring** switch at ang basurahan.
3. **Overview:** ang handover note, kasaysayan ng follower at ang mga pinakabagong post.
4. **Posts & stories:** lahat ng naka-save. I-right-click para sa Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab at Copy link.
5. **Recordings:** ang mga na-record na live ng account na ito. Magbukas ng isa para i-replay ito kasama ang chat at mga gift. Ang mga recording ng lahat ng account nang magkakasama ay nasa [Recordings](#recordings) page.
6. **Chat logs:** ang naka-save na chat ng bawat konektadong live. Pumili at pindutin ang Delete para alisin; mapupunta sila sa Recycle Bin. Hindi ginagalaw ang chat ng live na ang recording ay may markang Keep for ever maliban kung sabihin mo.
7. **Followers** at **Following:** ang mga naka-save na listahan, 100 bawat beses, may paghahanap, **Current** at **No longer listed**, **Sync** at **Export CSV**. Umaangkop ang laki ng listahan sa window.

Binibigyan ng **Overrides** ang isang account ng sarili nitong oras ng check, recording, download at alerto.

**Ang handover note** ay maikling tala "para sa susunod na hahalili": ano ang plano, ano ang dapat bantayan. Mababasa ito ng lahat ng naka-pair sa phone app. Tingnan ang [Working with a team](#working-with-a-team).

*Binago sa 2.3.1 (5 Disyembre 2026): mag-alis ng account gamit ang **More** → **Stop watching and remove…**; ang iba ay gaya ng nasa ibaba.*

**Ang pag-alis ng account** (ang basurahan) ay nagtatanong muna. Agad bumubukas ang kahon at binibilang sa background ang mga file ng account; pagkatapos ay iniaalok nito ang **Also remove its library** kasama ang bilang ng mga file at laki nila. Lagyan ng tsek at mapupunta sa Recycle Bin ang mga post, story, recording, chat log, clip at export nito. Ang folder na may hawak ng mga recording na may markang Keep for ever ay nananatili kung nasaan ito, gayundin ang mga folder na ibinabahagi ng ibang account.

## Recordings

![Recordings: every recording from every account in one list](images/dark_recordings.png)

Bawat recording ng bawat account sa isang listahan, pinakabago muna. Maghanap ayon sa pangalan ng account o petsa (gumagana rin ang araw ng linggo), o pumili ng isang account sa itaas. Ang mga column ay account, petsa, haba, laki, status at file.

| Gawin ito | Paano |
|---|---|
| Patugtugin kasama ang chat at mga gift nito | **Play**, ang arrow, double-click o Enter |
| Buksan sa sarili mong video player | Ang tatlong tuldok → **Open in your video player** |
| Hanapin ang file | **Show in folder** |
| Protektahan mula sa bawat clean-up | **Keep for ever** |
| Patugtugin o i-save sa phone | Ang tatlong tuldok → **Send to phone…** |
| Burahin ito | **Delete**, o ang Del key. Mapupunta ito sa Recycle Bin pagkatapos ng tanong |

**Keep for ever.** Walang clean-up, mano-mano man o awtomatiko, ang nag-aalis ng recording na nakatago, ng chat at mga gift ng live nito, o ng larawang ginawa mula rito. Nilalaktawan din ito ng "Recordings to keep per account". Ang mano-manong pagbura ng recording na nakatago ay magtatanong muna tungkol dito sa pangalan nito.

Ang **Send to phone…** ay nagpapakita ng code. I-scan ito gamit ang phone na naka-pair sa phone app at nasa parehong Wi-Fi: tutugtog ang recording doon, at maisi-save ito ng browser ng phone. Walang susi ang code, kaya ang phone na hindi naka-pair ay hihilingang mag-pair muna. Kailangan nito na naka-on ang phone app (Settings → Phone app).

### Status at mga hindi nasalong live

Ang ikalawang tab ng page, at ang strip sa tabi ng mga tab, ay sumasagot sa "gumagana ba ang recording?".

Sinasabi ng **Recording status** na **Recording**, **Armed** (kusang ire-record ang mga live) o **Not armed**, sa isang pangungusap, kasama ang libreng espasyo sa drive ng mga recording. Inililista ng **Accounts** ang bawat account kung kusang nire-record o hindi, kasama ang dahilan. Ang problema, gaya ng nawawalang ffmpeg o puno na ang disk, ay ipinapakita kasama ng button na nag-aayos nito.

Inililista ng **Missed lives** ang tatlong uri:

| Uri | Kahulugan | Alerto? |
|---|---|---|
| **Not recorded** | Nagkaroon ng live at walang na-record, halimbawa dahil puno ang disk, hindi nahanap ang ffmpeg, o hindi nakasali ang app | Oo |
| **Recorded in part** | Nahuli ang simula ng recording, naputol, o umabot sa pinakamataas na haba. Sinasabi ng entry kung gaano ang kulang | Oo |
| **May have been missed** | Hindi nakapag-check ang app nang dalawampung minuto o higit pa: sarado ito, tulog ang PC, naka-pause ang pag-check, o hindi maabot ng TikTok o nililimitahan ang mga check | Hindi, nakalista lang |

Ang hindi nito kaya: hindi malalaman ng app kung may nag-live habang hindi ito tumatakbo. Sinasabi ng "May have been missed" kung kailan hindi ito nakatingin, hindi na may nangyaring live. Ang account na naka-off ang recording ay nakalista bilang "Recording was off for this account", walang alerto.

![Recording status and the list of missed lives](images/dark_recordings_status.png)

## Activity
Ang timeline ng lahat ng napansin ng app. I-filter ayon sa uri (Live, Posts, Profile, Guests & audience, System), ayon sa account, ayon sa panahon, o ayon sa text. Buksan ang entry gamit ang arrow nito o double-click. Ang tatlong tuldok, o right-click, ay nagbibigay ng **Replay this moment of the live**, ang mga gift at tao ng live, ang post o file, at mga submenu para sa taong kasangkot at sa account.

## Analytics

Para sa mga host at editor. Lahat dito ay kinukuwenta mula sa mga live na konektado ang app, kaya bantayan ang sarili mong account para makuha ang sarili mong numero. Piliin ang account sa kanang itaas.

Ang page ay may isang bar na sinusunod ng bawat view: ang **period**, kung ihahambing sa **naunang panahon**, **ang halaga ng isang diamond**, at ang buwanang **Goal** ng account. Sa ilalim nito ay anim na lens.

| Lens | Mga view |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (one-page report, PDF, year in review), Hosts side by side, Rival, Income by month |
| **Explore** | Hiwain ang mga naka-save na live sa kahit anong paraan (tingnan ang [Explore](#explore-slice-and-dice)) |

Sinasagot ng bawat view ang isang tanong at pare-pareho ang hugis: ang sagot sa isa o dalawang pangungusap, ang mga pangunahing numero, isang chart, tapos ang mga table. Nagso-sort, nag-e-export at nagbubukas ng Details ang mga table gaya ng iba.

![Analytics overview](images/dark_analytics_overview.png)

**Summary.** Bumubukas ang bawat lens sa **Summary** nito, ang unang tab ng hanay nito: ang dalawa o tatlong pangunahing sagot ng lens na iyon kasama ang pangunahing numero nila, isang chart, at listahan ng bawat view sa lens kasama ang sinasabi nito. Ipinapakita ng **See more** sa ilalim ng sagot, o **Open** sa tabi ng view, ang view na iyon nang buo. Kinukuwenta ang summary sa background, kaya agad bumubukas ang page at sinasabi nito habang gumagana.

![A lens summary: the headline answers, one chart and every view of the lens](images/dark_analytics_summary.png)

**Sa makitid na window** nananatili sa isang linya ang bar at ang mga tab. Ang kontrol na hindi kasya ay lumilipat sa **More** sa dulo ng bar; ang mga tab na hindi kasya ay naghihintay sa ilalim ng **More views**, at ang mga lens sa ilalim ng **More lenses**. Walang inaalis.

**Ang period** ay puwedeng buong panahon, nakaraang 7, 30 o 90 araw, ngayong buwan, nakaraang buwan, ngayong taon, o **Custom dates…** para sa kahit anong dalawang petsa.

Ang **Host → Broadcasts** ay ang listahan ng mga live: isang row bawat naka-save na live kasama ang petsa, haba, peak viewers, diamonds, gifters, komento at kung may recording. I-click ang row para sa ulat nito sa ilalim; pindutin ang arrow sa dulo ng row (o double-click, o Enter) para buksan ang live kasama ang replay nito, at ang tatlong tuldok para sa menu nito. Ang parehong listahan ang ginagamit saanman naglilista ang app ng mga nakaraang live.

Ang **Gifters → Over time** ay ang pagbibigay sa buong period, hinati sa araw, linggo o buwan (pinili para sa iyo, o piliin gamit ang **Steps**): diamonds, halaga, gift, gifters at top gifter ng bawat hakbang, tapos kung sino ang nagbigay sa buong period. Palitan ang **This account** ng **All accounts together** para pagsamahin ang bawat account. Sa ibaba, ipinapakita nang magkatabi ang bawat account na idinagdag mo, hakbang-hakbang at sa kabuuan, bawat isa sa sarili nitong halaga ng diamond.

![Gifting over time](images/dark_analytics_giving.png)

<table>
<tr>
<td><img src="images/dark_analytics_winback.png" alt="Win-back list"></td>
<td><img src="images/dark_analytics_cohorts.png" alt="Loyalty by week"></td>
</tr>
<tr>
<td><img src="images/dark_analytics_repeat.png" alt="What to repeat"></td>
<td><img src="images/dark_analytics_timing.png" alt="Gift timing"></td>
</tr>
</table>

Ilan sa mga view, at ang tanong na sinasagot ng bawat isa:

| View | Ano ang sinasagot nito |
|---|---|
| Host → Broadcasts | Kumusta ang isang live? Report, highlight, clip, Replay, highlight reel at export. |
| Host → Scorecard | Kumusta ang mga live ko sa kabuuan? Mga takeaway, walong pangunahing numero kasama ang pagbabago, chart bawat live, bawat live sa isang table, katapatan ng audience at rekord ng battle. |
| Host → Best times | Kailan pinakamahusay ang mga live ko? Heatmap ng linggo laban sa oras. |
| Gifters → Gifters | Sino ang nagbibigay, at paano ito nagbabago? Bawat gifter kasama ang segment at takbo, tumataas, humihina, mga bagong gifter at sino ang bumabalik. |
| Gifters → Gifts | Ano ang natatanggap ko? Kabuuan at halaga, uri ng gift, laki, tiyempo, streak at segment. |
| Gifters → Supporters | Sino ang sumusulpot? Lahat ng nag-gift o nag-chat, kasama ang mga tala at **Gone quiet**. |
| Audience → Followers | Aling live o post ang nagdala ng mga follower, at alin ang sinundan ng pagkawala? |
| Audience → Guests | Ano ang nangyari habang nasa screen ang bawat guest? Aling mga host ang may parehong audience? |
| Reports → Rival | Paano ako kumpara sa isa pang host na binabantayan ko? |

![Scorecard](images/dark_scorecard.png)

![Gifters board](images/dark_gifters.png)

### Posts: scoreboard, paglago at pinakamagandang oras

Ang **Posts** lens ay gawa sa mga na-save na ng post check: ang public na bilang ng view at like ng bawat kamakailang post, itinatala mga bawat oras sa unang 14 araw nito (Settings → Posts → Performance). Walang karagdagang kinukuha, at hindi binibilang ang mga story.

| View | Ano ang ipinapakita nito |
|---|---|
| **Scoreboard** | Bawat post kasama ang view, like at like rate nito, at ang view nito pagkalipas ng 1 oras, 24 oras at 7 araw. Ang bawat isa sa tatlo ay minarkahang **above**, **below** o **usual**. |
| **Growth** | Kung ang bawat post ay **still growing** o **finished**, kailan humina ang natapos na post, kumusta ang kamakailang post kumpara sa karaniwan mo ngayon, at kurba ng view mula nang i-post para sa mga pinakabagong post. |
| **Best time to post** | Araw ng linggo at oras ng pag-post laban sa view sa 24 oras. |

**Mga komento, share at engagement.** Ang parehong pagbasa ay itinatala na rin ngayon ang mga komento at share ng bawat post, mula sa listahang kinukuha na ng post check. Ipinapakita ito ng Scoreboard sa tatlong column sa dulo ng table, **Comments**, **Shares** at **Engagement** (likes, komento at share na pinagsama, hinati sa view, mula 100 view), na may card para sa bawat isa sa itaas nito. Ang post na nabasa lang bago ang bersyong ito ay may – para sa mga iyon, hindi kailanman 0.

![Posts scoreboard: each post against the account's usual](images/dark_analytics_scoreboard.png)

Paano basahin ang mga ito:

1. **Ang karaniwan mo** ay ang gitnang halaga, sa parehong edad, ng 20 pinakabagong ibang post ng account. Ang post ay tinatawag lang na above o below kapag may hindi bababa sa 5 ibang post na may pagbasa sa edad na iyon; hanggang doon, numero lang ang ipinapakita. Ang above ay hindi bababa sa 1.25 beses ng karaniwan, ang below ay hindi hihigit sa 0.8 beses.
2. **Ang gitling (–) ay nangangahulugang hindi alam.** Mga isang oras ang pagitan ng mga pagbasa, kaya ang "views after 24 hours" ay kinukuwenta sa pagitan ng mga pagbasa sa magkabilang panig. Kapag walang pagbasang sapat na malapit, gaya ng post na luma na nang idagdag mo ang account o na-post habang sarado ang app, ipinapakita ng app ang – at hindi humuhula.
3. **Finished** ay nangangahulugang ang huling 24 oras ng mga pagbasa ay nagdagdag ng wala pang 2% sa view ng post. Kapag wala pang 24 oras ng pagbasa, ang post ay **too new to say**.
4. **Best day at best hour** ay pinapangalanan lang kapag hindi bababa sa dalawang araw (o oras) ang may tig-3 post; kung hindi, sinasabi ng view na "not enough posts yet". Ang araw at oras ay oras ng computer mo. Ipinapakita nito kung kailan naging maganda ang mga post mo, hindi kung bakit.
5. **Like rate** ay like na hinati sa view, ipinapakita mula 100 view.

Ang tatlong numero (5 post para sa karaniwan, 3 post para sa araw o oras, at ang multiple sa ibaba) ay nasa Settings → Goals & reports → Analytics.

**Sumisikat ang isang post.** Kapag ang post na nasa pagitan ng 1 oras at 3 araw ang edad ay may hindi bababa sa 100 view at hindi bababa sa 3 beses ng karaniwang view ng mga post mo sa parehong edad, sasabihan ka ng app nang isang beses para sa post na iyon, sa PC at sa phone mo, at idaragdag ito sa Activity. Ang mga switch ng pop-up at phone ay nasa Settings → Notifications → **A post is taking off**. Maitatakda ang multiple bawat account. Kailangan ng alerto ng bagong pagbasa, kaya dumarating lang ito habang tumatakbo ang app.

Ang parehong tatlong view ay nasa phone app sa ilalim ng **Insights**: Posts, Post growth at Best time to post.

### Explore: hiwain at suriin

![Explore: diamonds by weekday and time of day, as a heat map](images/dark_insights_explore.png)

Sinasagot ng **Explore** ang mga tanong na hindi itinatanong ng mga nakatakdang view. Piliin kung ano ang bibilangin (gift, komento, follow, share o live), paano ito susumahin (bilang, diamonds, halaga, magkakaibang tao, bawat live, o bahagi ng kabuuan), kung ano ang bawat row at, kung gusto mo, kung ano ang bawat column. Ang account at ang period ay ang nasa bar, gaya ng bawat ibang view.

| Ang mga row at column ay puwedeng | |
|---|---|
| Oras | Araw ng linggo, oras ng araw (apat-na-oras na banda), oras, araw, linggo, buwan, ang live, minuto sa loob ng live (hakbang na sampu) |
| Mga tao at gift | Tao, segment ng gifter (whale, regular, new…), gift, laki ng gift |
| Ano ang nangyayari | Habang may battle (oo o hindi), may guest sa screen (oo o hindi) |

1. **Ang dalawang dimension ay lumalabas bilang heat map**: mas madilim ang cell, mas malaki ang numero, kasama ang kabuuan sa dulo ng bawat row at column. Ang isang dimension ay lumalabas bilang mga bar. Ang **Show as** ay nagpapalit sa payak na table anumang oras.
2. **I-click ang cell, bar, row o column** at inililista ng **Behind the numbers** ang mga gift, komento o follow na bumubuo rito. I-double-click ang isa para patugtugin ang sandaling iyon sa Replay; i-right-click ang tao para sa menu niya.
3. **Mga filter**: habang may battle o labas nito, may guest o wala, mga gift na hindi bababa sa ilang diamonds, isang tao, isang gift. Ibinabalik ng **Clear filters** ang lahat.
4. **Kumpara sa naunang panahon**: kapag naghahambing ang bar, sinasabi ng summary kung paano nagbago ang kabuuan, at ang hiwa ayon sa isang dimension na hindi petsa ay nagkakaroon ng mga column na **Period before** at **Change**.
5. **Mga view**: anim na panimula (kailan pumapasok ang diamonds, mga gift sa buong live, sino ang nagbibigay sa mga battle, uri ng gift bawat buwan, chat ayon sa oras ng araw, mga segment at guest) at ang mga view na sine-save mo gamit ang **Save view**. I-right-click ang isa sa iyo para palitan ang pangalan, palitan o burahin. Natatandaan ang hiwang nakikita kapag isinara ang app.
6. **Export** ay nagse-save ng table ng hiwa bilang CSV file.

Pinapangalanan ng "Stands out" ang pinakamalaking cell kapag hindi bababa sa isa't kalahating beses ito ng gitnang cell; sinasabi nito kung saan titingin, hindi kung bakit. Ang datos na walang laman para sa isang dimension (ang komento ay walang gift) ay nakalista sa ilalim ng –. Mga naka-save na live lang ang binibilang.

### Thank-you list

Ang **Gifters → Thank-you list** ay ginagawa pagkatapos ng bawat live, para sa pinakabagong live sa period sa bar. Inililista nito ang top giver at ang ipinadala nila, mga unang beses na nag-gift, mga supporter na bumalik matapos mawala nang tatlong live o higit pa, mga taong nag-gift sa tatlo o higit pang magkakasunod na live, mga bagong follower at guest. Tatlong **Copy** button ang naglalagay ng handang text sa clipboard: maikli para sa caption, mas mahaba para sa naka-pin na komento, at ang mga @handle lang.

Ang mga pangalan ay ayon sa pagkakasulat ng bawat viewer. Ang "First time" at "back" ay hinuhusgahan batay sa mga live na na-save ng app, hindi sa mga live na hindi nito na-record. Walang ipino-post ang app: ikaw ang magpa-paste ng text kung saan mo gusto.

### Income by month

Ang **Reports → Income by month** ay nagsusuma ng bawat buwan ng isang taon: mga live, oras na naka-live, diamonds, tinatayang halaga nila sa halaga ng diamond mo, at, kapag naka-on ang **Show take-home money** (Settings → Goals & reports → Take-home), ang bahagi ng platform, ang bayad ng agency at ang natitira. Ipinapakita nito ang taon kung saan nagtatapos ang period sa bar. Ang **Save as a spreadsheet (CSV)** at **Save a page to print** ay nagsusulat ng table sa Exports folder kasama ang halaga ng diamond, mga bahagi, currency, petsa at mga account na nakasaad sa itaas.

Mga pagtatantya ang mga ito mula sa mga gift na nakita ng app sa mga naka-save na live. Hindi ito ang mga numero ng payout ng TikTok. Nawawala ang live na hindi na-record ng app, at bahagya ang live na bahagi lang ang nakita nito: binibilang ng huling column ang mga live sa isang buwan kung saan nawalan ng koneksyon ang app, walang narinig sa loob ng limang minuto o higit pa, o huminto bago matapos. Hindi masasabi ng app kung kailan ito sumali sa live na nagsimula na.

![Income by month: an estimate from the gifts the app saw](images/dark_analytics_income.png)

### Mga numero mula sa TikTok Studio

Ipinapakita ng **Audience → From TikTok Studio** ang mga numerong dinownload ng may-ari ng account mula sa TikTok, katabi ng sinukat ng app mismo. Hindi nagsa-sign in ang app sa TikTok para dito; ikaw ang pipili ng na-download na file.

1. Sa TikTok Studio (sa web, naka-sign in bilang may-ari ng account), buksan ang mga analytics page. May paraan ang bawat isa para i-download ang data para sa saklaw ng petsa, bilang CSV o XLSX file. Paminsan-minsang inililipat ng TikTok ang mga button na ito, kaya hanapin ang **Download data** o **Export** malapit sa saklaw ng petsa.
2. Sa TT HostKit, buksan ang Analytics → Audience → From TikTok Studio at pindutin ang **Import from TikTok Studio…**, tapos piliin ang file.
3. Suriin ang preview. Inililista nito ang bawat column sa file, kasama ang mga halimbawa, at sinasabi kung alin ang kilala ng app sa pangalan. Itakda kung ano ang hindi kilalang column, itago ito sa sarili nitong pangalan, o iwanan. Kung ang mga petsa ay mababasa sa dalawang paraan (03/04 bilang 3 April o 4 March), piliin kung alin.
4. Pindutin ang **Import**. Walang nase-save bago ito. Ang pag-import ng parehong file nang muli ay walang binabago; ang mas bagong file ay pumapalit sa mga numero ng mga araw na sakop nito.

Basahin nang maingat ang preview. Isinulat ang app nang walang sample ng sariling mga file ng TikTok, kaya mga pinakamahusay na hula ang mga pangalan ng column na kilala nito, at maaaring ibang pangalan ang ibigay ng TikTok sa wika mo o baguhin ito. Iyon ang dahilan kung bakit walang nase-save hangga't hindi mo nakikita ang bawat column.

Pinakamahusay ang mga file na may isang row bawat araw. Binabasa ng app ang file sa computer mo at wala itong ipinapadala kahit saan, hindi kailanman kinukuwenta ang mga formula dito, at tinatanggihan ang mga file na masyadong malaki o hindi payak na spreadsheet. Ang mga na-import na numero ay laging minamarkahang mga numerong na-import mo mula sa TikTok: hindi ito sinukat ng app at hindi nito masusuri. Inaalis ulit ng **Remove imported numbers…** ang mga ito para sa account na iyon at wala nang ibang ginagalaw.

Ang Thank-you list, Income by month at ang mga numero ng Studio ay nasa phone app din sa ilalim ng **Insights** (ang pag-import ng file ay ginagawa sa PC).

### Gifter profile
![Gifter profile](images/dark_gifter_profile.png)

I-right-click ang kahit anong gifter at piliin ang **Gifter profile**. Ipinapakita ng isang window ang pagbibigay ng viewer sa isang host: segment, takbo, diamonds, halaga, ranggo at bahagi, mga live na pinagbigyan, pinakamalaking gift, kailan sa live sila karaniwang nagbibigay, pagbibigay habang may battle o may guest sa screen, mga paboritong gift, at table bawat live. Magpalit-palit sa **All time**, 90, 30 o 7 araw at **One live**; sa loob ng isang live makukuha mo ang bawat gift kasama ang paglukso sa sandaling iyon.

### Sa isang broadcast
Pumili ng live sa ilalim ng Host → Broadcasts:

1. Pinapatugtog ng **Replay** ang recording kasama ang chat at mga gift.
2. Pinuputol ng **Highlight reel** ang pinakamagagandang sandali sa isang patayong video. Dapat na-record ang live.
3. Ang **Clip**, sa tabi ng bawat highlight, ay pumuputol ng sandaling iyon gamit ang ffmpeg.
4. Ibinibigay ng **Export** ang ulat na ipapadala sa host, ang ulat ng broadcast (HTML), listahan ng chapter, marker CSV, DaVinci Resolve EDL, subtitle ng chat (SRT) at chat CSV, at ang mga share card.

### Mga button sa itaas ng Analytics
1. Ang **Weekly digest** ay gumagawa ng isang-pahinang buod ng linggong ito ngayon. Ginagawa rin ito sa araw at oras sa Settings → Weekly digest.
2. Binubuksan ng **Co-pilot** ang co-pilot, na inilalarawan sa susunod.

## Ang live co-pilot at mga tool para sa live

Ang co-pilot ay maliit na window na laging nasa ibabaw para sa sarili mong live: mga tanong na hindi pa nasasagot, mga supporter na bumalik, mga taong bago sa chat, mga alerto at ang goal mo. Buksan ito gamit ang **Co-pilot** sa Analytics o ang eye button sa live viewer. Puwede itong kusang magbukas kapag nag-live ang sarili mong account (Settings → Live co-pilot).

Isang bagay ang totoo sa lahat ng nandito: **binabasa lang ng app ang live. Hindi ito makakasulat sa chat.** Ikaw mismo ang magsasabi nang malakas ng mga patakaran at resulta.

Pinipili ng menu button sa itaas kung aling mga panel ang lalabas; sinasabi ng walang laman na panel kung ano ang lilitaw dito. May tatlong tab ang window: **Chat**, **Giveaway** at **Poll**.

![The co-pilot with its Giveaway and Poll tabs and the speaker button](images/copilot_tools.png)

### Before you go live

Buksan ito mula sa **Before you go live** sa Live page ng isang account, o mula sa menu ng co-pilot.

1. **Checklist.** Ang sarili mong listahan na lalagyan ng tsek bago ka magsimula. Nawawala ang mga tsek kapag tapos na ang live.
2. **Weekly plan.** Ang mga slot mo ng live para sa linggo. Makakatanggap ka ng alerto bago ang bawat slot, 15 minuto bago maliban kung babaguhin mo ang **Remind me**, bilang pop-up sa PC at, kung naka-on ang phone alert, sa phone mo. Sinasabi ng plano kung nangyari ang huling slot.
3. **Suggested time.** Kapag may tatlong naka-save na live, may mumungkahing oras mula sa Best times mo.

Ang hindi nito ginagawa: hindi ito nagsisimula ng live o nagpo-post ng kahit ano, at dumarating lang ang paalala habang tumatakbo ang app. Ang "No live was seen" ay nangangahulugang hindi ito napansin ng app; ang live na hindi nito nakita ay hindi binibilang.

### Boses at tunog na alerto

I-click ang **speaker** button sa co-pilot. Habang bukas ang co-pilot para sa isang live, kaya ng PC na sabihin ang gift na kasinlaki o mas malaki sa piniling laki mo ("Maya sent a Lion"), ang pagdating ng top supporter at, kung bubuksan mo, mga bagong follower at tanong. Puwedeng maikling tunog na lang ang bawat pangyayari. Ang mga setting ay nasa Settings → Live helpers → Voice alerts din.

1. Hindi nagsasapawan ang mga linya. Sa bagyo ng gift, itinatapon ang pinakamatagal nang naghihintay na linya, at nilalaktawan ang linyang masyadong matagal nang naghintay.
2. Agad nagmu-mute ang speaker button.
3. Binabasa ang mga pangalan ayon sa pagkakasulat ng viewer, walang emoji. Ang mga taong binura mo na ay hindi kailanman pinapangalanan.

Ang hindi nito ginagawa: gumagana lang ito habang bukas ang co-pilot para sa live na iyon, at naririnig lang ito sa PC mo; walang ipinapadala sa live. Kung kinukuha ng stream mo ang tunog ng PC, maririnig din ito ng mga viewer mo. Ang PC na walang naka-install na boses ay magpapatugtog ng maiikling tunog.

### Giveaway

Sa **Giveaway** tab, itakda kung sino ang kasali: mga taong nag-type ng keyword, nagpadala ng gift (anumang laki, o mula sa isang bilang ng diamonds), o nag-follow sa live. Pumili ng isang entry bawat tao o isa bawat aksyon, ilang panalo, at kung hindi isasama ang mga naunang nanalo. Ipinapakita ng tab kung ilang tao ang kasali. Pumipili ang **Draw** gamit ang secure random source ng computer.

Bawat draw, at bawat re-draw, ay itinatago sa **draw log** sa PC na ito kasama ang patakaran nito at bilang ng kalahok; may marka ang re-draw. Ibinibigay ng **Copy proof** ang oras, ang patakaran, kung ilan ang sumali at ang nanalo, na i-paste kung saan makikita ng mga viewer mo.

Ang hindi nito ginagawa: hindi nito ina-anunsyo ang nanalo o kinokontak sila, at binibilang lang nito ang nakita ng app sa chat habang konektado.

### Poll

Sa **Poll** tab, magsulat ng dalawa hanggang walong opsyon, itakda kung gaano katagal ito tatakbo, pindutin ang **Start poll** at basahin nang malakas ang ipinapakitang linya. Bumoboto ang mga viewer sa pag-type ng numero o salita ng opsyon. Isang boto bawat tao ang binibilang, una o huli ayon sa pipiliin mo. Ang linyang may dalawang opsyon ay binabalewala.

Ang hindi nito ginagawa: hindi maipo-post ng app ang poll sa chat, at binibilang lang nito ang mga komentong dumarating habang bukas ang co-pilot na tumatakbo ang poll.

### Poll at nanalo sa stream mo

Kapag naka-on ang mga overlay (Settings → Live helpers → **Overlays for OBS**), ang `/poll` at `/winner` ay mga browser-source page para sa tumatakbong poll at pangalan ng nanalo, katabi ng goal bar, leaderboard at mga kamakailang gift. Lumalabas lang ang mga ito pagkatapos mong pindutin ang **Show on overlay**. Sa PC na ito lang inihahain ang mga overlay.

## Search
![Search](images/dark_search.png)

Maghanap ng kahit anong komento, gift, follow, guest o battle sa kahit anong naka-save na live.

1. Mag-type ng mga salita: bawat salita ay dapat lumitaw sa mensahe, pangalan ng gift o pangalan ng tao.
2. Paliitin ayon sa uri, account, period, tao (**From**) at laki ng gift.
3. Binibilang ng linya ng buod ang mga resulta, tao, live at diamonds.
4. Magbukas ng resulta (ang arrow, o double-click) para i-replay ang eksaktong sandaling iyon. Ibinibigay ng tatlong tuldok ang menu ng tao o **Only this person**.
5. Ang **Export CSV** ay nagse-save ng mga resulta.

## Mag-capture at mag-share

Ang **Capture** sa ibaba ng sidebar ay nagbubukas ng Capture menu. Gumagana ang mga shortcut nito sa bawat window ng app.

| Gawin ito | Paano | Resulta |
|---|---|---|
| Screenshot | **Ctrl+Shift+S** | PNG ng window na nasa harap, kinopya sa clipboard |
| Record | **Ctrl+Shift+R** para magsimula at huminto | MP4 kasama ang tunog ng PC |
| I-save ang huling 30 segundo | **Ctrl+Shift+L** | Clip na pinutol mula sa tumatakbong live recording |
| Presentation mode | **Ctrl+Shift+P**, **Esc** para umalis | Walang sidebar, mas malaking text, 9:16 na window |
| Isang panel | I-right-click ang board → **Save as image** o **Record this** | Ang board na iyon lang |

Ise-save ang mga capture sa `Screenshots/<account>` sa ilalim ng data folder; ang mga clip sa `Clips/<account>`.

![Presentation mode](images/dark_presentation.png)

**Share cards.** Ang Analytics → Host → Broadcasts → **Export** → **Share card** ay gumagawa ng larawan mula sa mga numero ng live: top gifters kasama ang mga profile picture nila, resulta ng battle, milestone, o recap ng live. Ang **Animated card** ay gumagawa ng maikling video ng karera ng leaderboard, pagbibilang ng diamond o score ng battle. Ang **End-of-live pack** ay naglalagay ng recap card, top gifters card, mga caption at highlight reel sa isang folder. Bumubukas ang bawat card sa preview at kinokopya sa clipboard kasama ang naka-draft na caption.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: dalawang kulay ng brand, ang credit at mga hashtag mo, para sa buong app o bawat account. Ang mga laki ay 9:16, 1:1 at 16:9.

**Safe-zone guide.** Ipinapakita kung nasaan ang mga button at caption ng TikTok. Iginuguhit lang ito sa mga preview at sa presentation mode, hindi kailanman sa naka-save na file.

## Settings
![Settings](images/dark_settings_notifications.png)

Bawat timer at switch, na-save habang binabago mo. Bawat isa ay may isang linyang paliwanag, at hinahanap ng search box sa itaas ang setting ayon sa pangalan. Ang mga seksyon ay Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage at Updates. Tingnan ang [settings reference](settings.md).

### Essentials at Advanced

Ang unang entry, **Essentials**, ay nagpapakita ng dalawang dosenang setting na kailangan ng karamihan sa isang page. Sa bawat ibang seksyon, nauuna ang mga iyon at ang iba ay nasa ilalim ng **Advanced: N more settings**, na bumubukas sa isang click at nananatili kung paano mo iniwan. Ang **Show all advanced** sa tabi ng search box ay binubuksan ang mga ito saanman. Laging tinitingnan ng paghahanap ang bawat setting, sinasabi kung ilan ang nahanap nito, at binubuksan ang anumang tumugma.

![Settings: the Essentials page](images/dark_settings_essentials.png)

### Show these areas

Sa Essentials at sa General. Itinatago nito ang mga bahagi ng app na hindi mo ginagamit: Browse, Analytics, Search, Activity, Recordings at ang live co-pilot. Ang nakatagong page ay umaalis sa menu, at walang ginagawa ang Ctrl+number nito. Walang binubura; ibalik ito anumang oras. Laging ipinapakita ang Settings at About.

### First-run setup

Sa unang pagsisimula ng app na walang account, apat na maikling hakbang ang nag-aalok na magdagdag ng account, piliin kung ano ang ire-record, itakda ang mga alerto at quiet hours, at buksan ang phone app. Ang unang hakbang ay may Language list sa itaas nito. Puwedeng laktawan ang bawat hakbang, at ordinaryong setting ang bawat pinili. Ang **Run setup again** sa ibaba ng Essentials ay binubuksan ito anumang oras.

### Wika

May 26 na wika ang app: English, Gujarati at Nepali, tapos Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu at Vietnamese. Hanggang wala kang pinipili, ginagamit nito ang wika ng PC mo kung mayroon ito, at English kung wala.

![Settings, General: the Language list with the English button beside it](images/dark_settings_language.png)

![The dashboard in Gujarati](images/dark_dashboard_gujarati.png)

![The dashboard in Arabic, laid out from right to left](images/dark_dashboard_arabic.png)

Sa dalawang larawang ito, English pa rin ang mga linya ng activity: na-save ang mga ito bago pinalitan ang wika, at pinananatili ng mga naka-save na linya ang wikang ginamit sa pagsulat nito.

May tatlong lugar na mapagpipilian:

1. **Settings → General → Language**, ang unang setting sa page na iyon. Nasa Essentials din ito.
2. Ang unang screen ng first-run setup.
3. Ang menu ng tray icon → **Language**. Sa ibang wika, ipinapakita ng entry ang sarili nitong salita at "Language" nang magkasama, at nauuna ang English sa listahan na may globo.

Nakalista ang bawat wika sa sarili nitong script kasama ang pangalan nito sa English. Agad nagbabago ang app, walang restart: ang menu, bawat page, ang tray at ang mga alerto. Ang window na bukas na nang mag-isa (replay, co-pilot, live viewer) ay pinananatili ang text nito hanggang buksan mo itong muli.

**Ang English button.** Sa tabi ng listahan ay may button na may markang **English**. Nakasulat ito sa English anuman ang wika ng app, kaya ang taong hindi nakakabasa ng screen ay mahahanap pa rin ito. Isang click ang magbabalik sa app sa English.

Ang sumusunod sa wika:

- **Kanan pakaliwa.** Sa Arabic at Urdu, ang buong window ay nakaayos mula kanan pakaliwa. Pinananatili ng mga chart, timeline ng replay at video ang direksyon nila, dahil pareho ang takbo ng oras sa dalawa.
- **Mga petsa, numero at plural.** Mga pangalan ng buwan at araw, ang pagkakasunod ng petsa, kung paano pinagpapangkat ang mga digit, at mga anyong gaya ng "1 gift" at "5 gifts". Laging 0 hanggang 9 ang mga digit.
- **Ang phone app.** Sumusunod ito sa PC. Sa phone, ang **More → Language** ay pumipili ng iba para sa phone na iyon lang.
- **Ang ipinapadala mo.** Ang ulat, share card, na-export na listahan at alerto sa Discord o Telegram ay isinusulat sa wikang gamit ng app sa sandaling iyon. Ang mga pangalan ng file at ang mga petsa sa loob ng CSV file ay pinananatili ang isang anyo sa bawat wika, kaya nagso-sort at bumubukas ang mga ito kahit saan.
- **Mga listahang tina-type mo.** Sa Add accounts, sa mga chat keyword at sa mga setting ng listahan ng co-pilot at Analytics, ang kuwit ng keyboard na Japanese, Chinese, Arabic o Urdu ay naghihiwalay ng mga item gaya ng ordinaryong kuwit.

Ang hindi nito ginagawa:

- **Gawa ng makina ang mga salin.** Wala pang native speaker na nakabasa ng mga ito nang buo, kaya may mga salitang matigas o mali. Para itama ang isa, tingnan ang [The app in other languages](translating.md#8-translating-a-language) o [magbukas ng issue](https://github.com/tthostkit/tthostkit/issues).
- **English lang ang website at ang help na ito**, gayundin ang installer at ang mga install line.
- **Ipinapakita ang chat, mga pangalan, pangalan ng gift at pamagat ng live ayon sa ipinapadala ng TikTok.** Hindi isinasalin ng app ang isinulat ng mga tao, at pinananatili ang sarili mong mga tala ayon sa tina-type mo.
- **Ang ilang button ng system mismo** (Yes, No, Cancel) ay nananatili sa English.
- **Nananatiling English ang mga tina-type na keyword.** Kapag hinihiling ng setting na mag-type ka ng keyword mula sa ipinapakitang listahan, i-type ang salitang English na ipinapakita.
- **Pinananatili ng mga lumang entry ang wika nila.** Ang alerto sa Activity, draw log ng giveaway at checklist ng plano ay nananatili sa wikang ginamit nang gawin ang mga ito.

### Paglipat sa ibang PC

**Settings → Storage → Move to another PC.** Kinokopya nito ang data mo nang isang beses; hindi nito pinananatiling magkasabay ang dalawang PC pagkatapos.

1. Sa lumang PC, pindutin ang **Make a file to take to another PC**. Laging kasama ang database, ang mga setting mo at ang mga litrato ng mga account na binabantayan. Lagyan ng tsek ang iba pang gusto mo: chat at mga gift ng mga live (kailangan para sa Replay, Search at Analytics ng mga nakaraang live), mga naka-save na post, recording. Ipinapakita ng bawat isa ang laki nito bago ka magsimula, at sinusuri ang libreng espasyo sa drive na pinili mo.
2. Kopyahin ang file sa bagong PC at pindutin ang **Import a file from another PC** doon. Makikita mo kung ano ang nasa file katabi ng nasa PC na iyon bago magbago ang kahit ano.
3. I-restart ang TT HostKit kapag hiniling nito. Pumapalit ang mga na-import na listahan sa restart na iyon.

**Pinapalitan** ng pag-import ang mga account, live, post, activity at tao sa PC na iyon ng mga nasa file. Hindi maaaring pagsamahin ang dalawang set. Ang kopya ng database mula bago ay itinatago sa Backups folder ng data folder. Ang mga recording, chat file at post na nasa PC na iyon ay hindi kailanman binubura o pinapalitan.

Ang wala sa file: ang mga setting ng phone app, ang pairing key mo at ang listahan ng mga taong puwedeng kumonekta (buksan ang phone app at mag-pair ulit; pinananatili ng import ang mga pairing at listahan ng PC na pinagpapatakbuhan nito), ang mga folder, proxy at ffmpeg path ng lumang PC, at, maliban kung lalagyan mo ng tsek ang **Include my alert keys**, ang ntfy topic at token mo, Discord webhook link at Telegram bot token at chat ID.

Panatilihing pribado ang file. Ordinaryong zip file ito na walang password. Hawak nito ang chat, pangalan at gift ng ibang tao mula sa mga live mo, at ang mga tala mo tungkol sa mga viewer. Burahin ito kapag tapos na ang paglipat.

## Ang phone app

Ang **Settings → Phone app** ay nagbubukas ng TT HostKit na kasinlaki ng phone na inihahain ng sarili mong PC sa mga phone sa home network mo. I-scan ang code sa page na iyon gamit ang camera ng phone para i-pair ito. Ipinapakita ng phone ang parehong mga home section ng Dashboard, sino ang naka-live, bawat naka-save na live kasama ang recording at chat nito, mga gifter at analytics, at (kung naka-on ang **Let the phone make changes**) puwedeng mag-pause, mag-check now, mag-record, mag-mark ng sandali at magdagdag ng account. Hindi ito kailanman makakabura ng kahit ano. Nasa wika ng PC ang phone app; ang **More → Language** sa phone ay pumipili ng iba para sa phone na iyon lang. Ang **New key** ay nagbabago lang ng sarili mong code: ang mga phone na naka-pair dito ay nag-i-scan ng bago, at pinananatili ng mga taong idinagdag mo ang sarili nilang link.

Kung may ibang tao na tumutulong sa mga live mo, bigyan ang bawat isa ng sarili nilang link sa ilalim ng **People who can connect**, na may buong access o view only. Ang pag-pair, access, mga tala, kaligtasan at mga ayos ay nasa [TT HostKit on your phone](phone.md).

## Pakikipagtrabaho sa team

Apat na bagay ang nagpapahintulot sa ibang tao na sundan ang mga live mo nang hindi nakaupo sa PC mo. Naka-off ang bawat isa hanggang buksan mo.

| Ano | Saan | Sino ang nakakakita ng ano |
|---|---|---|
| Phone app link para sa bawat katulong | Settings → Phone app → **People who can connect** | Nakikita ng lahat ng naka-pair ang na-save ng app: mga live, chat, gift, supporter, recording, analytics. Nililimitahan ng **View only** ang mababago ng tao, hindi ang makikita niya. Home network lang. |
| Mga shared na tala | Overview ng account (handover note); page ng supporter (tala tungkol sa viewer) | Mga handover note: lahat ng naka-pair. Mga tala tungkol sa viewer: walang nasa phone hangga't hindi mo binubuksan ang **Show notes about viewers in the phone app**. |
| Mga alerto sa Discord o Telegram | Settings → Notifications → **Alerts for a team** | Binabasa ng lahat sa channel o chat na iyon ang text ng mga alertong pinili mo. |
| Ulat ng live | **Report** sa nakaraang live | Sinumang padadalhan mo ng file o text. |

Ang buong paliwanag kung sino ang nakakakita ng ano, at mabuting gawi para sa team, ay nasa [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).

### Mga alerto sa Discord o Telegram ng team

Ang **Settings → Notifications → Alerts for a team** ay nagpapadala ng mga alertong pipiliin mo sa Discord channel o Telegram chat, para makita ito ng support team nang hindi nakaupo sa PC na ito. Kailangan mo ng sarili mong Discord webhook o sarili mong Telegram bot; walang kasamang alinman ang app.

- **Discord:** sa mga setting ng channel buksan ang Integrations → Webhooks → New Webhook → Copy Webhook URL, at i-paste ang link.
- **Telegram:** gumawa ng bot gamit ang @BotFather, idagdag ang bot sa group mo, at i-paste ang token ng bot at chat ID ng group.

I-on ang channel at pindutin ang **Send a test message**. Aling mga alerto ang mapupunta roon ay pinipili bawat alerto sa **Events** table (sa ilalim ng Advanced sa parehong page), sa mga column ng Discord at Telegram. Sa simula, nakatsek ang mga ito: nag-live, natapos ang live, sumisikat ang post, natapos ang recording, paulit-ulit na error at ang digest pagkatapos ng live. Nalalapat din sa mga ito ang Do not disturb, quiet hours at ang "Alerts on" switch ng account.

Ano ang ipinapadala, at kanino: ang text ng bawat alertong nilagyan mo ng tsek (ang account, ano ang nangyari at, para sa ilang alerto, pangalan ng viewer o salita mula sa chat) at link kung may link ang alerto. Walang larawan at walang file. Pupunta ito sa Discord o Telegram, at mababasa ito ng lahat sa channel o chat na iyon. Walang ipinapadala hangga't hindi mo binubuksan ang channel.

Ang webhook link at bot token ay gumagana tulad ng password. Itinatago ang mga ito sa settings file sa PC na ito, tina-type nang nakatago, at hindi kailanman isinusulat sa log. Kung may tumagas, burahin ang webhook sa Discord o bawiin ang token gamit ang @BotFather at mag-paste ng bago.

## About at Logs
Ang **About** ay may bersyon, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, mga bersyon ng tool at bawat lokasyon ng file.

Ang **Logs** ay mararating mula sa About: ipinapakita ng **Open logs** kung ano ang ginagawa ng app, may filter ng level, at binubuksan ng **Open log folder** ang mga file. Binubuksan ng **Ctrl+Shift+G** ang Logs mula saanman.

Sinusuri ang mga update bago i-install: ang listahan ng checksum ng release ay dapat nilagdaan ng susi ng proyekto, at dapat tumugma ang download sa listahan. Tingnan ang [Updating](updating.md).

Sa kopya mula sa Microsoft Store, sinasabi ng About na **Updates come from the Microsoft Store** kapalit ng mga update button: ina-update ng Store ang app at ang mga download tool. Tingnan ang [the FAQ](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Pamamahala ng data
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Ipinapakita nito kung ano ang nakaimbak para sa labindalawang uri ng data: mga recording, naka-save na post, chat at gift ng mga live, clip, export, activity entry, kasaysayan ng follower, sample ng post, mga follower na hindi na nakalista, mga natatandaang viewer, pansamantalang file at log.

1. Lagyan ng tsek ang isang uri at sabihin kung gaano ito katanda maaaring umabot. May size cap para sa mga recording.
2. Ang **Would be removed** ay nagpi-preview nang eksakto kung ano ang pinipili ng mga patakaran, para sa lahat ng account o isa.
3. Pinapatakbo ito ng **Clean up now**. Mapupunta ang mga file sa Recycle Bin; ang mga pansamantalang file, log at database entry ay binubura nang tuluyan.
4. Pinapatakbo ng **Automatic clean-up** ang mga naka-save mong patakaran ilang beses sa isang araw. Naka-off ito hanggang buksan mo.

Hindi kailanman ginagalaw ang mga file na isinusulat pa.

**Keep for ever.** Markahan ang recording ng **Keep for ever** sa Recordings page. Walang clean-up ang nag-aalis nito, ng chat at gift ng live nito, o ng larawang ginawa mula rito; sinasabi ng preview kung ilan ang naitago. Hindi rin binibilang ang mga nakatagong recording sa size cap, kaya ang pagtatago ng isa ay hindi kailanman nagtutulak palabas ng iba. Kung hindi mabasa ang listahan ng mga nakatagong recording, o hindi mabasa ang folder hanggang dulo, walang aalisin ang clean-up mula rito sa pagkakataong iyon.

**Pagbubura sa isang tao.** Kapag hiniling ng viewer na alisin ang na-save ng app tungkol sa kanila, i-right-click sila → **Erase this person's data…**. Binibilang ng kahon ang hawak, tapos binubura ito nang tuluyan mula sa database, sa mga pang-araw-araw na kopya nito, sa mga kopyang naiwan ng import mula sa ibang PC sa Backups, at sa mga chat log, at iniiwan ang mga linya ng iba ayon sa dati. Kung ano ang hindi nito mabubura, at kung paano gumagana ang do-not-store list, ay nasa [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Tray icon
Nagbabago ang icon ayon sa estado:

| Estado | Badge |
|---|---|
| May naka-live | pulang tuldok |
| Nagre-record | pulang tuldok na may puting gitna |
| Naka-pause | amber |
| Offline (hindi maabot ang TikTok) | abo |
| Do not disturb | violet |

I-right-click ito para sa **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** at **Quit**. Ang click sa icon ay nagpapakita o nagtatago ng window.

Binubuksan ng **Language** ang listahan ng mga wika, na may tsek ang ginagamit at nauuna ang English. Ito ang pinakamabilis na pabalik kung nasa wikang hindi mo mabasa ang app: tingnan ang [Language](#language).

Bilang default, ang pagsasara ng window ay nagsasara ng app. Para panatilihin itong tumatakbo sa tray, buksan ang Settings → General → **Close button hides to tray**.

## Mga keyboard shortcut
| Mga key | Aksyon |
|---|---|
| `Ctrl+K` | Lumukso sa kahit anong account, viewer, follower, page o aksyon |
| `Ctrl+1` … `Ctrl+9` | Ang menu mula sa itaas: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | I-check ngayon ang lahat ng account |
| `Ctrl+M` | I-mark ang sandaling ito sa live |
| `Enter` | Buksan ang napiling row |
| `Del` | Sa Recordings page: burahin ang napiling recording |
| `Space`, `Left`, `Right` | Sa Replay: play o pause, 10 segundo pabalik o pasulong |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Screenshot, record, i-save ang huling 30 segundo, presentation mode |
| `Ctrl+W` | Itago ang window |
| `Esc` | Isara ang Replay o profile window |

Walang ginagawa ang numero ng page na itinago mo; nananatili ang ibang numero.

## Pag-sign in sa TikTok (opsyonal)

Gumagana ang lahat nang hindi nagsa-sign in. Kung gusto mong ipakita ng Browse ang nakikita ng sarili mong account, pumunta sa **Settings → TikTok account** at pindutin ang **Sign in to TikTok**. Nagsa-sign in ka sa sariling page ng TikTok; hindi kailanman nakikita ng TT HostKit ang password mo. Kinakalimutan ng **Sign out** ang session. Ginagawa ng **Use my sign-in for checks** na gamitin ng mga download at check ang session mo; naka-off ito bilang default.

## Ano ang sakop at hindi sakop ng mga numero

1. **Ang nakita lang ng app.** Lahat ay galing sa mga live na konektado ang app. Anumang nauna bago ito sumali, o habang naka-disconnect ito, ay nawawala.
2. **Mga pagtatantya ang kita:** diamonds na minultiply sa halagang itinakda mo. Iba ang payout ng TikTok. Ang Income by month at take-home ay parehong pagtatantya, pinagsama.
3. **Hindi mailista ng kahit anong tool ang mga tahimik na viewer.** Nakikita ng app ang mga taong iniuulat ng TikTok: ang nagcha-chat, nagbibigay ng gift, nagla-like, nagfo-follow, nagsha-share, pumapasok o na-rank.
4. **Bahagya ang mga listahan ng follower para sa malalaking account.** Bahagi lang ng malaking listahan ang ibinibigay ng TikTok, kaya walang minamarkahang "no longer listed" maliban kung halos buong listahan ang bumalik.
5. **Mas kaunti ang laman ng mga lumang live.** Naka-save ang mga score ng battle mula 1.4.0; puntos ng multi-guest, ranking ng TikTok, share, like bawat tao at mga taong nanood lang mula 1.5.0.
6. **Tumatakbo ang mga check ayon sa timer,** kaya ang alerto ay puwedeng dumating isa o dalawang minuto pagkatapos ng pangyayari.
7. **Ang mga numerong na-import mo mula sa TikTok Studio** ay sa TikTok, hindi sa app. Minarkahan ang mga ito bilang na-import at hindi sinusuri.

## Data ng ibang tao

Sine-save ng app ang ginawa ng ibang tao sa mga public na live: ang mga pangalan, komento at gift nila, at mga recording na lumilitaw sila. Nananatili ito sa PC mo maliban kung ipapadala mo sa ibang lugar. Ilang bagay na dapat malaman:

1. **Ikaw ang may responsibilidad sa mga recording ng ibang tao.** Kung puwede mong i-record, itago o i-post ang live ng iba ay nakadepende sa batas kung nasaan ka at sa mga karapatan nila. Magtanong bago mag-post ng live ng ibang tao, at burahin ang recording kapag hiniling nila.
2. **Puwedeng hilingin ng viewer na alisin siya.** Binubura ng **Erase this person's data…** ang na-save ng app tungkol sa kanila. Hindi nito sila maaalis sa recording, clip, screenshot o file na na-export mo na; burahin ang mga file na iyon kung lumilitaw sila.
3. **Dala ng ibinabahagi mo ang mga pangalan nila.** Ang ulat ng live, thank-you list, alerto sa Discord o Telegram at file na ginawa para ilipat sa ibang PC ay may hawak na pangalan ng mga viewer, at ang ilan ay may salita nila. Ipadala lang ang mga ito sa mga taong dapat makakita niyon.
4. **Nakikita ng mga katulong ang nakikita mo.** Ang sinumang ipa-pair mo sa phone app ay mababasa ang naka-save na chat, gift at supporter. Tingnan ang [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
