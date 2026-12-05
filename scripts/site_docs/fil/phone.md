# TT HostKit sa phone mo

May dalawang magkahiwalay na bagay, at puwede mong gamitin ang isa o pareho. Ang [Part 3](#part-3-privacy-when-a-team-uses-it) ay para kapag may ibang tumutulong sa mga live mo: sino ang nakakakita ng ano, at magandang gawi para sa isang team.

| | Phone alerts | Phone app |
|---|---|---|
| Ano ito | Isang mensahe sa phone mo sa sandaling may mangyari | Kasama ng app sa PC mo: ang TT HostKit mismo, kasinlaki ng phone, sa kahit anong browser |
| Gamitin para sa | "Nova is LIVE", mga bagong post, tapos na ang isang recording | Pagtingin ng mga bagay, pag-replay ng live kasama ang chat, mga gifter, analytics, pagsisimula ng recording |
| Gumagana saan | Kahit saan may internet ang phone mo | Sa bahay, sa parehong Wi-Fi ng PC mo |
| Kailangan sa phone | Ang libreng **ntfy** app | Walang ii-install: browser lang. Gumagana rin ang tablet o ibang computer |
| Kailangan sa PC | Tumatakbo ang TT HostKit | Tumatakbo ang TT HostKit |
| Sine-set up sa | Settings → **Notifications** | Settings → **Phone app** |

Ginagawa ng PC ang lahat ng trabaho sa dalawang kaso. Kung naka-off o natutulog ang PC, o sarado ang TT HostKit, walang sinusuri at walang maipapakita ang alinman.

---

## Part 1. Phone alerts

Ipinapadala ang mga alerto sa pamamagitan ng **ntfy**, isang libreng notification service. Nagpo-post ang PC mo ng bawat alerto sa isang pribadong channel, at ipinapakita ito ng ntfy app sa phone mo.

### I-set up

1. Sa phone mo, i-install ang **ntfy** mula sa Play Store (Android) o App Store (iPhone).
2. Sa PC mo, buksan ang TT HostKit → **Settings** → **Notifications**. May code na ipinapakita sa itaas.
3. Sa ntfy app, i-tap ang **+** at i-scan ang code. Kung web page ang binuksan ng camera ng phone mo, i-tap ang **Subscribe** sa pahinang iyon.
4. Pagbalik sa PC, i-on ang **ntfy push to phone**.
5. Pindutin ang **Send test to phone**. Dapat mag-vibrate ang phone mo sa loob ng ilang segundo.

### Tingnan ito nang walang phone

Ang Settings → Notifications → **See it on a phone** ay nagpapakita ng lock screen ng isang phone na may mga halimbawa ng alertong ipapadala ng mga switch mo, sa sariling mga salita ng app. Walang ipinapadala. Nakadepende sa phone ang eksaktong itsura; sinusubukan ng **Send test to phone** ang totoong phone.

### Piliin kung ano ang aabot sa phone mo

- **Aling mga event.** May hilera ang Settings → Notifications para sa bawat uri ng event, na may isang switch para sa PC at isa para sa phone.
- **Aling mga account.** Buksan ang isang account → ang sarili nitong mga setting → **Alerts on**, para patahimikin ang isang account nang hindi ginagalaw ang iba.
- **Kailan.** Pinipigil ng **Quiet hours** ang mga alerto sa magdamag; pinipigil ng **Do not disturb** ang lahat hanggang i-off mo ito.
- **Gaano kalakas.** May priority na 1 hanggang 5 ang bawat event. Puwedeng iba ang trato ng ntfy app sa mataas na priority, halimbawa ay pinapadaan ito sa sariling do-not-disturb ng phone mo.

### Panatilihin itong pribado

Mahaba at random ang pangalan ng channel, at gumagana ito na parang password: **mababasa ng sinumang nakakaalam nito ang mga alerto mo**. Huwag mag-post ng screenshot ng code. Kung maaaring nag-leak ito, pindutin ang **New topic** sa Settings → Notifications at i-scan ang bagong code.

Dumadaan ang mga alerto sa ntfy.sh service sa internet. Naglalaman ang mga ito ng nakikita mo sa alerto: ang pangalan ng account at ang nangyari. Kung ayaw mong gumamit ng public na service, puwedeng patakbuhin ang ntfy sa sarili mong server; ilagay ang address nito sa **ntfy server**.

### Phone alerts: kapag may mali

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Hindi dumarating ang test | Hindi naka-subscribe ang phone sa channel na ito | I-scan ulit ang code sa ntfy app, at tiyaking tumutugma ang channel sa listahan ng app sa link na ipinapakita sa PC. |
| Dumarating ang test, pero hindi ang mga totoong alerto | Naka-off ang phone switch ng event na iyon, o naka-off ang mga alerto ng account | Settings → Notifications: i-on ang phone column para sa mga event na gusto mo. Tingnan ang sariling **Alerts on** ng account. |
| Walang dumarating sa ilang oras | Quiet hours o Do not disturb sa TT HostKit | Settings → Notifications → **Quiet**. Ipinapakita ng **Quiet** sa ibaba ng sidebar kung naka-on ang Do not disturb. |
| Huli ang dating ng mga alerto sa Android | Nagtitipid ng baterya ang phone sa pamamagitan ng pagpapatulog sa ntfy | Android Settings → Apps → ntfy → Battery → **Unrestricted**. Sa ntfy, puwede ring gamitin ng mga setting ng channel ang "instant delivery". |
| Dumarating ang mga alerto nang walang tunog | Ang mga notification setting ng phone para sa ntfy | Phone Settings → Notifications → ntfy: payagan ang tunog. Sa ntfy, tingnan na hindi naka-mute ang channel. |
| Walang dumarating at ipinapakita ng PC ang "ntfy failed" sa Logs | Hindi maabot ng PC ang ntfy server | Tingnan ang internet ng PC. Kung gumagamit ka ng VPN o proxy, tingnan na pinapayagan nito ang ntfy.sh. |
| Huminto ang mga alerto pagkatapos ng "New topic" | Nakikinig pa rin ang phone sa lumang channel | I-scan ang bagong code. Alisin ang lumang channel sa ntfy app. |

---

## Part 2. Ang phone app

I-on ito at mabubuksan ng phone mo ang TT HostKit sa browser nito: walang app store, walang ii-install, at walang ipinapadala sa internet. Sa sarili mo lang na PC nakikipag-usap ang phone mo.

Isa itong **kasama** ng app sa PC mo, hindi hiwalay na app na may sariling data. Ang PC pa rin ang nagbabantay, nagre-record at nagse-save; ang kasama ay isang bintana lang papunta rito. Dahil isa itong web page na inihahain ng PC mo, **mabubuksan ito ng kahit anong modernong browser sa home network mo**: phone, tablet, laptop o ibang PC.

### Ano ang magagawa mo rito

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | Ano ang nandoon |
|---|---|
| **Home** | Sino ang naka-live ngayon, may tumatakbong orasan. Mga button na Check all, Pause at Quiet. Pagkatapos ay ang parehong mga seksyon ng Dashboard sa PC, sa pagkakasunod-sunod na pinili mo roon gamit ang **Customise**: na-record at na-miss, huling live laban sa karaniwan, ngayong linggo, mga supporter na dapat pasalamatan, natitirang espasyo, takbo ng mga follower, kamakailang aktibidad. |
| **Accounts** | Bawat account na binabantayan mo. Buksan ang isa para sa takbo ng follower, mga live, pinakabagong post at ang tatlong switch nito: watch, alerts, record every live. Magdagdag ng account gamit ang **+**. |
| **Replays** | Bawat naka-save na live. Buksan ang isa para **patugtugin ang recording na umuusad ang chat, gift at battle nang kasabay**. I-tap ang kahit anong linya ng chat, highlight o guest para tumalon doon ang video. |
| **Insights** | Ang analytics mula sa PC: overview, goals, gifting, supporters, sino ang ibabalik, oras ng gift, battles, ano ang epektibo, pinakamagandang haba, kumusta ang bawat post, paglago ng post, pinakamagandang oras mag-post, listahan ng pasasalamat, kita bawat buwan, mga numerong na-import mula sa TikTok Studio at iba pa, para sa kahit anong panahon. |
| **More** | Lahat ng aktibidad na may search, paghahanap sa mga account at tao, nagamit na storage, madilim o maliwanag, ang wika, at "Forget this phone". |

**Wika.** Ang phone app ay nasa wika ng app sa PC, at nagbabago kasabay nito: piliin ito sa PC sa Settings → General → **Language**. Para magkaroon ng ibang wika ang isang phone, buksan ang **More → Language** sa phone na iyon at pumili ng isa; ang **Same as the PC** ay nagbabalik. Ang phone na iyon lang ang nagbabago, at nananatili sa phone ang pinili. Ang mga numero at ulat na kinalkula sa PC ay nananatili sa wika ng PC. Nasa unahan ng listahan ang English at laging nakasulat na "English". Ang Arabic at Urdu ay nakaayos mula kanan pakaliwa. Gawa ng makina ang mga salin at hindi pa nababasa ng mga native speaker; ang chat, mga pangalan at pangalan ng gift ay ipinapakita ayon sa ipinadala ng TikTok.

Kapag naka-live ang isang account, ang pag-tap dito sa Home ay nagbubukas ng **live room** nito: viewers, diamonds, likes at gifts habang nagbabago, ang mga top gifter sa ngayon, ang chat habang dumarating, at mga button para **Record** at **Mark moment**.

### Ano ang kailangan mo

- TT HostKit 2.1 o mas bago, bukas sa PC mo. Ang link para sa bawat katulong, view-only na access at shared na mga tala ay nangangailangan ng 2.2.
- Ang phone at ang PC sa **parehong Wi-Fi o home network**.
- Kahit anong modernong browser: Chrome sa Android, Safari sa iPhone o iPad, o Edge, Chrome o Safari sa ibang computer.

### I-pair ang phone mo

1. Sa PC: **Settings** → **Phone app** → i-on ang **Phone app**.
2. Kung may lumabas na asul na kahon ng **Windows Defender Firewall** sa Windows, lagyan ng tsek ang **Private networks** at pindutin ang **Allow access**. Ito ang nagpapahintulot sa phone mo na maabot ang PC; iwanang walang tsek ang "Public networks".
3. May lalabas na code sa itaas ng pahinang iyon. Itutok ang **camera** ng phone mo rito at i-tap ang link na lalabas.
4. Magbubukas ang TT HostKit sa browser ng phone. Naka-pair na ang phone na iyon at mananatiling naka-pair.

Isang beses lang pini-pair ang bawat phone. Para mag-pair ng isa pang phone o tablet, i-scan ang parehong code dito.

### Buksan ito sa tablet o ibang computer

Gumagana ang pag-pair ng tablet na tulad ng phone: i-scan ang code gamit ang camera nito. Walang camera na itututok ang computer, kaya gamitin ang link.

1. Sa PC na nagpapatakbo ng TT HostKit: Settings → Phone app → **Copy link**.
2. Ipadala sa sarili mo ang link, halimbawa sa email o tala na ikaw lang ang makakabasa.
3. Sa kabilang computer, buksan ang link sa browser nito. Naka-pair na ito, tulad ng phone.

Dapat nasa parehong network ang kabilang computer. Nasa link ang pairing key, kaya ipadala lang ito sa sarili mong mga device. Sa malapad na screen, nananatiling maayos na column sa gitna ng window ang kasama.

### Subukan muna ito sa PC

Ang Settings → Phone app → **Try it on this PC** ay nagbubukas ng phone app sa window na kasinlaki ng phone sa computer, na may sarili mong data. Hindi kailangan ng phone, kaya mabilis itong paraan para makita kung ano ang ginagawa nito, at para malaman kung sira ang app o ang network: kung gumagana ito rito pero hindi sa phone, ang sanhi ay ang Wi-Fi, ang firewall o isang VPN (tingnan ang talahanayan sa ibaba).

Gumagamit ang window ng Edge o Chrome kung may naka-install, kung hindi ay ang karaniwan mong browser.

### Ilagay ito sa home screen mo

Magbubukas ito nang full-screen mula sa isang icon, tulad ng kahit anong ibang app.

- **Android (Chrome):** i-tap ang **⋮** sa kanang itaas → **Add to Home screen**.
- **iPhone (Safari):** i-tap ang **Share** button → **Add to Home Screen**.

### Tumingin lang, o tumingin at kumontrol

Settings → Phone app → **Let the phone make changes** (sa ilalim ng **Advanced** sa pahinang iyon).

- **On:** puwedeng mag-pause at mag-resume ng pagsusuri ang phone, mag-check ngayon, patahimikin ang mga alerto, magsimula at huminto ng recording, mag-mark ng sandali, magdagdag ng account, at i-flip ang tatlong switch ng isang account.
- **Off:** makakatingin lang ang phone.

Sa alinmang kaso, **hindi makakapagbura ng anuman** ang phone, hindi mababago ang iba pang setting ng app, at hindi nito makikita ang mga file mo: mga larawan at video lang na ini-save mismo ng TT HostKit ang ibinibigay dito.

### Magpadala ng isang recording sa phone

Sa pahina ng **Recordings** sa PC, pindutin ang tatlong tuldok sa isang recording → **Send to phone…** at i-scan ang code gamit ang naka-pair na phone sa parehong Wi-Fi. Magpapatugtog doon ang recording, at puwede itong i-save ng browser ng phone. Walang key ang code: ang phone na hindi naka-pair ay hihilingang mag-pair muna. Mga recording at clip lang ang puwedeng ipadala sa ganitong paraan.

### Ibahagi ito sa mga katulong: isang link para sa bawat tao

Ang code sa itaas ng Settings → Phone app ay **sa iyo**. Kung may ibang tumutulong sa mga live, huwag ibigay sa kanila ang code mo: bigyan ang bawat isa ng sarili nilang link, na may pangalan nila. Pagkatapos ay makikita mo kung sino ang nakakonekta, mapapatingin lang ang ilan sa kanila, at mapapahinto mo ang isang tao nang hindi ginugulo ang iba.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Magdagdag ng tao**

1. Sa PC: Settings → Phone app → **People who can connect**.
2. I-type ang pangalan nila, piliin ang **Full access** o **View only**, at pindutin ang **Add a person**.
3. May lalabas na code at link, **isang beses lang**. I-scan nila ang code gamit ang phone nila, o ipadala mo sa kanila ang link. Dapat nasa parehong Wi-Fi sila ng PC.

Scrambled na anyo lang ng key ng bawat tao ang itinatago ng app, kaya hindi na maipapakita ang link sa pangalawang pagkakataon. Kung nawala ito, pindutin ang **New link** sa tabi ng pangalan nila; agad titigil sa paggana ang lumang link.

**Ano ang magagawa ng bawat uri ng tao**

| | Ikaw (ang sarili mong code) | Full access | View only |
|---|---|---|---|
| Makita kung sino ang naka-live, replay, chat, gifter, supporter, analytics, aktibidad | Oo | Oo | Oo |
| Basahin ang handover note sa isang account | Oo | Oo | Oo |
| Basahin ang mga tala tungkol sa viewer | Kung i-on mo lang iyon | Kung i-on mo lang iyon | Kung i-on mo lang iyon |
| Mag-pause, mag-check ngayon, patahimikin ang mga alerto, mag-record, mag-mark ng sandali, magdagdag ng account, i-flip ang mga switch ng account | Oo | Oo | **Hindi** |
| Sumulat ng handover note, at mga tala tungkol sa viewer kapag naibahagi na ang mga iyon | Oo | Oo | Hindi, maliban kung payagan mo |
| Magbura ng anuman, magbago ng ibang setting, makita ang mga file mo, magdagdag o mag-alis ng tao | Hindi. Ginagawa iyon sa PC | Hindi | Hindi |

Nakikita ng view-only na tao ang **View only** sa itaas ng bawat screen, at wala ang mga button na may binabago. Ang PC ang nagpapatupad ng patakaran, hindi ang pahina: tinatanggihan ang pagbabagong ipinadala mula sa view-only na phone anuman ang ipinapakita ng phone na iyon. Ang pag-off sa **Let the phone make changes** ay humihinto sa bawat pagbabago mula sa bawat phone, kasama ang sa iyo, at saklaw nito ang pagsulat ng mga tala. Pagkatapos ay sasabihin ng phone mo sa ilalim ng **More** na naka-off sa PC ang mga pagbabago mula sa phone.

Sinasabi ng screen ng bawat tao kung sino sila: **More** → **Signed in as Maya · view only**.

**Baguhin o alisin ang isang tao**

- **Baguhin ang access nila:** piliin ang Full access o View only sa tabi ng pangalan nila. Kakabisa ito sa susunod nilang tap.
- **Bigyan sila ng bagong link:** **New link**. Agad titigil sa paggana ang link na hawak nila.
- **Alisin sila:** ang basurahan sa tabi ng pangalan nila, pagkatapos ay **Remove**. Titigil sa paggana ang link nila at puputulin sa loob ng ilang segundo ang phone nilang bukas. Itinatago ang mga tala na sinulat nila, kasama ang pangalan nila. Walang ibang maaapektuhan.

Ang **New key** (sa tabi ng sarili mong code) ay ang sarili mong code lang ang binabago. Hindi nito inaalis ang mga tao sa listahan: alisin sila roon.

Ipinapakita ng listahan kung kailan huling kumonekta ang bawat tao. Itutok ang pointer sa linyang iyon para makita ang address sa network mo na pinanggalingan nito.

### Mga tala na ibinabahagi ng team mo

May dalawang uri ng tala, at magkaiba ang paraan ng pagbabahagi sa kanila.

- Ang **Handover notes** ay para sa team. Mababasa ito ng lahat ng naka-pair, palagi.
- Ang **Notes about viewers** ay nananatili sa PC. Walang phone na makakabasa o makakasulat sa mga ito hangga't hindi mo i-on ang **Show notes about viewers in the phone app**. Naka-off ito bilang default, para hindi aksidenteng makita ng mga katulong ang mga talang isinulat mo para sa sarili mong mata.

**Isang tala tungkol sa viewer.** Kapag na-on mo na iyon, buksan ang isang supporter sa phone app (isang account → **Supporters** → isang tao) para basahin ang tala tungkol sa kanila, at isulat ito kung pinapayagan ka: isang kaarawan, ang gusto nila, ang ipinangako. Ito ang parehong tala na ipinapakita ng app sa PC kapag binuksan mo ang supporter na iyon, at sinasabi ng PC kung alin ito: "Private note (only on this PC)" o isang tala na mababasa ng mga naka-pair. Sa ilalim nito ay kung sino ang huling nagbago at kailan, halimbawa "Last edited by Maya, 2 h ago", at ang **History** ay naglilista ng bawat naunang bersyon. Ang maliit na lapis sa tabi ng pangalan sa listahan ng Supporters ay nangangahulugang may tala ang taong iyon.

Kung dalawang tao ang magbago ng parehong tala sa parehong sandali, ang mas huling save ang ipapakita. **Hindi nawawala** ang naunang teksto: nasa History ito, at sasabihan ang taong nag-save pangalawa na nagbago ang tala habang nagsusulat siya. Sa PC, nagtatanong muna ang app: kung may nagbago ng tala tungkol sa viewer habang bukas ito sa iyo, ipapakita nito ang tala nila at ang iyo at walang masi-save hangga't hindi ka pumipili ng **Keep theirs**, **Keep mine** o **Go back** para magpatuloy sa pag-edit.

**Isang handover note sa isang account.** Isang maikling tala "para sa susunod na mag-aasikaso", sa itaas ng screen ng account na iyon: ano ang plano, ano ang dapat bantayan. Mababasa ito ng lahat ng naka-pair, anuman ang sabi ng switch para sa mga tala ng viewer. Sa PC, nasa itaas ito ng Overview ng account. Mayroon din itong parehong linyang "last edited by" at History.

Plain text ang mga tala, hanggang 2,000 character para sa viewer at 500 para sa handover note.

Dalawang switch sa Settings → Phone app → **Notes** (sa ilalim ng **Advanced** sa pahinang iyon):

- **Show notes about viewers in the phone app.** Naka-off bilang default: nananatili sa PC ang mga tala tungkol sa viewer, at walang naka-pair na phone ang makakabasa o makakasulat sa mga ito. I-on ito at mababasa ng lahat ng naka-pair ang mga ito sa pahina ng supporter. Basahin muna ang mga tala mo: ang anumang isinulat para sa mata mo lang ay makikita ng mga katulong mo.
- **View-only people may write notes.** Naka-off bilang default. I-on ito para payagan ang mga view-only na sumulat ng handover note at, kapag naibahagi ang mga iyon, mga tala tungkol sa viewer. Hindi pa rin nila mababago ang iba pa.

### Sino ang nakakakita ng ano

Sinasabi nang malinaw, para walang sorpresa:

- **Sinumang na-pair mo**, gamit ang code mo o sarili nilang link, ay nakakakita ng ini-save ng app tungkol sa mga account na binabantayan mo: mga live, chat, gift, supporter, recording, post, analytics, aktibidad, gaano karaming espasyo sa disk ang nagamit, at ang mga handover note. Nililimitahan ng View only ang maaaring **baguhin** ng isang tao, hindi ang **makikita** niya.
- Ang **Notes about viewers** ay hindi makikita ng sinuman sa phone hangga't hindi mo i-on ang "Show notes about viewers in the phone app". Kapag naka-on na, makikita ito ng lahat ng naka-pair.
- Ang **pangalan ng isang tao** ay ipinapakita sa tabi ng mga tala na isinulat niya, sa lahat ng naka-pair.
- **Ikaw**, sa PC, ay nakikita ang pangalan ng bawat tao, ang access nila, kung kailan sila huling kumonekta at ang address sa network mo na pinanggalingan ng koneksyon nila. Walang ibang itinatala tungkol sa phone nila.
- **Walang sinuman sa labas ng network mo** ang nakakakita ng anuman. Sumasagot lang ang phone app sa mga device na nasa parehong network ng PC, at walang ipinapadala sa internet mula rito. Hindi ito magagamit ng katulong sa ibang bahay; para sa kanila, gamitin ang mga phone alert o ang mga team alert sa Settings → Notifications.
- Ang **pagbura sa isang tao** kapag hiniling (ang data nila, mula sa PC) ay inaalis din ang tala tungkol sa kanila at ang bawat naunang bersyon nito.

### Paano ito pinananatiling ligtas

- Ito ay **naka-off** hangga't hindi mo ito i-on.
- Sumasagot lang ito sa mga device na nasa sariling network ng PC na ito. Tinatanggihan ang tumatawag mula sa internet, o mula sa kabilang panig ng isang VPN, anuman ang hawak nitong key.
- Walang bubukas nang walang **pairing key**, na nasa loob ng code na iniscan mo. Ituring ang larawan ng code na iyon na parang password.
- Napakahaba ng key para hulaan. Pagkatapos ng sampung maling key mula sa isang address sa network mo sa loob ng sampung minuto, sasabihan ang address na iyon na maghintay ng sampung minuto; gumagana agad ang tamang key, kaya walang makakapag-lock out sa iyo.
- Para i-unpair ang isang phone: sa phone na iyon, **More** → **Forget this phone**.
- Para i-unpair nang sabay ang bawat phone na gumamit ng **sarili mong code**: sa PC, Settings → Phone app → **New key**. Puputulin sa loob ng ilang segundo ang phone na nakakonekta sa sandaling iyon. Pagkatapos ay i-scan ang bagong code sa mga phone na gusto mo pang panatilihin.
- Para pahintuin ang taong idinagdag mo: Settings → Phone app → **People who can connect** → ang basurahan sa tabi ng pangalan nila. Puputulin sila sa loob ng ilang segundo. May sariling key ang bawat tao, at scrambled na anyo lang nito ang itinatago sa PC.
- Para pahintuin ang lahat nang sabay: i-off ang **Phone app**.

Isang dapat malaman: sa loob ng home network mo, hindi naka-encrypt ang koneksyon, katulad ng printer o smart TV. Gamitin ito sa network na pinagkakatiwalaan mo. Huwag itong i-on habang nasa public Wi-Fi ang PC, tulad ng sa café o hotel.

### Ang phone app: kapag may mali

| Ang nakikita mo | Bakit | Ano ang gagawin |
|---|---|---|
| Hindi naglo-load ang pahina ("site can't be reached") | Hindi nasa parehong network ang phone at PC | Ilagay ang phone sa parehong Wi-Fi ng PC. Hindi gagana ang mobile data. Karaniwang hindi maabot ng **guest** Wi-Fi network ang ibang device: gamitin ang pangunahin. |
| Hindi ito naglo-load, at parehong nasa iisang Wi-Fi | Hinaharang ito ng Windows Firewall | Sa PC: Start → i-type ang **Allow an app through Windows Firewall** → Change settings → hanapin ang **Python** (ito ang pinagtatakbuhan ng TT HostKit) → lagyan ng tsek ang **Private** → OK. Pagkatapos ay subukan ulit. |
| Hindi ito naglo-load, at pinapayagan ang firewall | Pinuputol ito ng VPN sa PC mula sa home network | Sa VPN app, i-on ang "allow local network access" (puwedeng tawaging LAN access o split tunnelling). Kung wala iyon, itinatago ng VPN ang PC sa phone mo. |
| Gumana ito, at ngayon ay hindi naglo-load | Natulog ang PC, isinara ang TT HostKit, o binigyan ng router ng bagong address ang PC | Gisingin ang PC at buksan ang TT HostKit. Kung nabibigo pa rin, i-scan ulit ang code: ang address sa loob nito ay laging ang kasalukuyan. |
| Lumalabas ang pahinang "Pair this phone" | Walang key ang phone na ito, o binago ang key gamit ang **New key** | I-scan ulit ang code sa Settings → Phone app. |
| "That code is no longer valid" | Na-scan ang code mula sa lumang larawan o lumang link | I-scan ang code kung ano ito sa screen ng PC ngayon. |
| "Too many wrong tries" | Sampung maling key ang nanggaling sa phone na ito, kadalasan mula sa lumang link | I-scan ang code kung ano ito sa screen ng PC ngayon. Gumagana agad ang tamang key. |
| Sinasabi ng Settings na "could not start on this port" | May ibang program na gumagamit ng numero ng port na iyon | Settings → Phone app → **Port**: subukan ang 8788 o 8790. Kusang nag-a-update ang code; i-scan ulit ito. |
| Walang ipinapakitang code | Naka-off ang phone app | I-on ang **Phone app** sa pahinang iyon. |
| May chat ang replay pero "No recording for this live" | Hindi na-record ang live na iyon | I-on ang **Record every live** para sa account. Nase-save ang chat, gift at mga numero para sa bawat live na sinasalihan ng app (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Na-save ito bilang MKV, na hindi pinapatugtog ng mga phone | Settings → Live → **Recording format** → MP4. Ang mga recording na gagawin mula ngayon ay mapapatugtog sa phone. |
| Itim ang video o hindi magsimula, sa mas lumang phone | Gumagamit ang recording ng mas bagong format ng video na hindi ma-decode ng phone | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, para sa mga recording na gagawin mula ngayon. Patugtugin ang isang ito sa PC. |
| Nawawala ang mga button tulad ng Record | Naka-off ang kontrol | Settings → Phone app → Advanced → **Let the phone make changes**. |
| May "View only" sa itaas, at nawawala ang mga button | Na-pair ang phone na ito gamit ang view-only na link | Ang may-ari ang magbabago nito sa PC: Settings → Phone app → People who can connect → **Full access** sa tabi ng pangalan mo. |
| Biglang nakikita ng isang katulong ang "Pair this phone" | Inalis sila, o binigyan ng bagong link | Ipadala sa kanila ang bagong link, o idagdag ulit sila sa People who can connect. |
| Walang tala sa pahina ng supporter | Nananatili sa PC ang mga tala tungkol sa viewer hangga't hindi mo ibinabahagi | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Mababasa na ng lahat ng naka-pair ang mga ito. |
| "Too many wrong tries" sa phone lang ng isang katulong | Paulit-ulit na binubuksan ng phone na iyon ang lumang link | Bigyan sila ng **New link**. Hindi apektado ang ibang tao: binibilang ito para sa bawat address sa network mo. |
| Sinasabi ng live room na "not connected to this live's chat" | Hindi pa sumasali ang app sa room na iyon | Settings → Live → **Auto-connect to live chat**, o buksan ang live sa viewer sa PC. |
| Nasa wikang hindi ko mabasa ang phone app | Binago ang wika ng PC, o may wikang pinili sa phone na ito | Sa phone: **More** (ang huling tab) → buksan ang drop-down na listahan sa screen na iyon → **English**. Malapit ito sa itaas ng listahan at laging nakasulat na "English". Para baguhin ang PC at bawat phone na sumusunod dito, tingnan ang [Troubleshooting](troubleshooting.md#language). |
| Mukhang luma ang mga numero | Nasa background ang pahina | Buksan itong muli; kusa itong nagre-refresh. I-pull down o buksan ulit ang tab kung hindi. |
| Hindi ito gumagana kapag wala sa bahay | Sinadya ito | Ang phone app ay para sa home network mo. Kapag wala sa bahay, gamitin ang phone alerts (Part 1). |

Hindi pa rin maayos? Tingnan ang [Troubleshooting](troubleshooting.md), o [magbukas ng issue](https://github.com/tthostkit/tthostkit/issues/new/choose) kasama ang sinubukan mo.

---

## Part 3. Privacy kapag ginagamit ito ng team

Sine-save ng TT HostKit ang ginawa ng ibang tao sa mga public na live: ang mga pangalan nila, komento nila, gift nila, at mga recording na kasama sila. Kung mag-isa ka, nananatili iyon sa PC mo. Kapag may team, may bahagi nitong aabot sa ibang tao. Sinasabi ng bahaging ito kung ano mismo, at kung paano ito pananatilihing maayos.

### Bawat paraan na may aabot sa ibang tao

| Ang ino-on mo o ginagawa | Ano ang lumalabas sa PC | Sino ang makakakita nito | Paano ito ihihinto |
|---|---|---|---|
| Ang phone app, gamit ang sarili mong code | Walang pumupunta sa internet. Mababasa ng mga device sa network mo na may hawak ng key mo ang ini-save ng app | Ikaw, sa sarili mong mga device | **New key** (sarili mong code lang ang binabago nito; nananatili sa mga katulong ang kanilang mga link), o i-off ang phone app |
| Isang link para sa isang katulong (full access o view only) | Pareho, para sa device ng taong iyon | Ang taong iyon: mga live, chat, gift, supporter, recording, post, analytics, aktibidad, handover note | Ang basurahan sa tabi ng pangalan nila |
| **Show notes about viewers in the phone app** (naka-off bilang default) | Ang mga tala mo tungkol sa viewer, sa mga naka-pair na device | Lahat ng naka-pair, kasama ang pangalan ng sumulat ng bawat tala | I-off itong muli |
| Phone alerts (ntfy) | Ang teksto ng bawat alerto, sa pamamagitan ng ntfy service | Sinumang nakakaalam ng pangalan ng channel mo | **New topic** |
| **Alerts for a team** (Discord o Telegram) | Ang teksto ng bawat alertong nilagyan mo ng tsek, at ang link nito kung mayroon. Walang larawan, walang file | Lahat ng nasa channel o chat na iyon, at ang Discord o Telegram mismo | I-off ang channel; burahin ang webhook o bawiin ang bot token |
| Isang **Report** ng live, listahan ng pasasalamat, na-export na listahan | Isang file o teksto na ikaw mismo ang magpapadala | Sinumang pagpapadalhan mo, at sinumang pagpapasahan nila | Hindi na mababawi kapag naipadala na |
| **Send to phone…** | Isang recording, sa naka-pair na phone sa network mo | Ang taong may hawak ng phone na iyon, na puwedeng mag-save ng file | Hindi na mababawi kapag nai-save na |
| **Move to another PC** | Isang zip file na may database at ang nilagyan mo ng tsek | Sinumang may hawak ng file. Walang password ito | Burahin ang file pagkatapos ng paglipat |

Walang nasa talahanayang ito na naka-on hangga't hindi mo ito i-on o gawin. Walang sariling server ang app, at walang telemetry.

### Ano ang ibig sabihin at hindi ibig sabihin ng view only

Pinipigilan ng **View only** ang isang tao na magbago ng mga bagay: hindi sila makakapag-pause, makakapag-record, makakapag-mark ng sandali, makakapagdagdag ng account o, maliban kung payagan mo, makakasulat ng mga tala. Hindi nito itinatago ang anuman. Nababasa ng view-only na katulong ang parehong chat, gift, supporter at analytics na nababasa mo, kasama ang mga halaga ng pera. Kung hindi dapat makita iyon ng isang tao, huwag mo siyang i-pair; padalhan siya ng ulat o gamitin ang mga team alert.

### Ano ang nakikita mo, bilang may-ari, tungkol sa mga katulong

Ang pangalan ng bawat tao, ang access nila, kung kailan sila huling kumonekta at ang address sa network mo na pinanggalingan ng koneksyon nila. Walang ibang itinatala tungkol sa phone nila. Ipinapakita ang pangalan nila sa tabi ng mga tala na isinulat nila, sa lahat ng naka-pair, at nananatili ito sa mga talang iyon pagkatapos mo silang alisin.

### Ano ang itinatago saan

- **Mga pairing key.** Scrambled na anyo lang ng key ng bawat katulong ang itinatago ng app, kaya hindi maipapakita ang link nang dalawang beses. Ang sarili mong pairing key, at ang mga key ng Discord at Telegram, ay itinatago sa settings file sa PC nang walang pagbabago: mababasa ang mga ito ng sinumang makakapagbukas ng Windows account mo.
- **Sa network mo**, hindi naka-encrypt ang koneksyon ng phone app. Gamitin ito sa network na pinagkakatiwalaan mo.
- **Ang file para sa ibang PC** ay walang listahan ng mga katulong o anumang pairing key. Ang pag-import ng file ay hindi ginagalaw ang mga pairing ng PC na iyon, kaya sa bagong PC, i-on mo ang phone app at idagdag ulit ang mga katulong mo.

### Kapag may viewer na humihiling na alisin

Sa PC, i-right-click ang tao → **Erase this person's data…**. Binubura nito ang ini-save ng app tungkol sa kanila, kasama ang tala mo tungkol sa kanila at ang bawat naunang bersyon nito, at puwede nitong pigilan na maitago silang muli. Hindi nito maaabot ang nakaalis na sa PC: isang ulat na naipadala sa isang tao, isang mensahe sa Discord o Telegram, isang recording na naka-save sa phone ng katulong, isang file na ginawa para sa ibang PC. Hilingin sa mga may hawak nito na burahin ang mga iyon. Hindi rin binabago ang mga recording, clip at screenshot na nagpapakita sa tao; burahin ang mga file kung dapat silang mawala. Nasa [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that) ang mga detalye.

### Magandang gawi para sa team

1. **Isang link bawat tao.** Huwag kailanman ibahagi ang sarili mong code o ang link ng isang katulong sa pangalawang tao. Sa ganoon, ang pag-alis sa isa ay hindi nakakagulo sa iba, at tama ang pangalan sa bawat tala.
2. **Magsimula sa View only.** Ibigay ang Full access sa mga taong talagang kailangang mag-pause, mag-record o magdagdag ng account.
3. **Basahin ang mga tala mo bago ibahagi.** I-on lang ang mga tala tungkol sa viewer kapag lahat ng nasa mga ito ay angkop basahin ng buong team. Isulat ang mga tala na parang maaaring humingi balang araw ang viewer na makita ang mga ito.
4. **Alisin ang mga tao kapag umalis sila sa team,** sa parehong araw. Silipin paminsan-minsan ang "last connected"; alisin ang sinumang hindi mo kilala at pindutin ang **New key** para sa sarili mong code.
5. **Panatilihin ang mga team alert sa pribadong channel.** Gumamit ng Discord channel o Telegram chat na team lang ang nandoon, at lagyan lang ng tsek ang mga alertong kailangan ng team. Puwedeng magdala ang mga alerto ng pangalan o mga salita ng viewer.
6. **Ituring na parang password ang mga link, code at key.** Ipadala ang pairing link nang diretso sa tao, huwag sa group. Huwag mag-post ng screenshot ng pahina ng Phone app o Notifications.
7. **Magpadala ng mga ulat sa host lang at sa mga taong pinangalanan ng host.** Inililista nito ang mga viewer at kung ano ang ibinigay ng bawat isa.
8. **Burahin ang kailangan lang minsan:** isang file na ginawa para sa ibang PC, isang recording na ipinadala sa phone, isang na-export na listahan.
9. **Responsibilidad mo ang mga recording ng ibang tao.** Kung puwede kang mag-record, magtago o mag-post ng live ng iba ay nakadepende sa batas kung nasaan ka at sa mga karapatan nila. Magkasundo sa team kung sino ang puwedeng mag-post ng ano, at burahin ang isang recording kapag humiling ang taong nasa loob nito.
10. **Sa network lang na pinagkakatiwalaan mo.** I-off ang phone app habang nasa public Wi-Fi ang PC.
