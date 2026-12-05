# Sanggunian sa mga setting

Ang bawat setting ay nasa pahina ng **Settings** at nase-save habang binabago mo ito. Ang pahinang ito ay nilikha mula sa `tthostkit/settings_schema.py`.

Ang mga setting na **Per-account** ay puwedeng i-override para sa isang account sa **Accounts → Overrides**. Ang **Restart** ay nangangahulugang magkakabisa ang pagbabago pagkatapos i-restart ang app.

## General

| Setting | Default | Paliwanag |
|---|---|---|
| Language | auto | Ang wika ng app. Ang English button sa tabi nito ay laging nagbabalik sa English. |
| Theme | Dark | Madilim o maliwanag na kulay. Ang 'Follow Windows' ay tumutugma sa setting ng Windows mo. |
| Sidebar | Pinned open | Ang Pinned ay nagpapanatiling bukas ng menu. Ang Auto-hide ay ginagawa itong mga icon lang at binubuksan kapag itinuro mo ito. |
| Sidebar side | Follow the language | Inilalagay ang menu sa kaliwa o kanan. Ang 'Follow the language' ay inilalagay ito sa kanan para sa Arabic at Urdu, at sa kaliwa para sa iba. |
| Back and Forward bar | On | Ipinapakita kung saan ka nanggaling, na may Back at Forward sa kanang itaas. Gumagana rin ang Alt+Left, Alt+Right at ang mga side button ng mouse. |
| Start with Windows | On | Awtomatikong binubuksan ang TT HostKit kapag nag-sign in ka sa Windows, para hindi ka makaligtaan ng live. |
| Start minimised to tray | On | Kapag nagsimula ito kasabay ng Windows, tahimik itong naghihintay sa tray sa halip na magbukas ng window. |
| Close button hides to tray | Off | On: itinatago ng X ang window sa tray icon at patuloy na nagbabantay. Off: tuluyang isinasara ng X ang app. |
| Ask before quitting | Off | Nagtatanong ng 'Are you sure?' bago lumabas, para hindi mo aksidenteng ihinto ang pagbabantay. |
| Log level | Info | Gaano karaming detalye ang mapupunta sa pahina ng Logs. Iwanan sa Info maliban kung mag-uulat ka ng problema. |
| Browse | On | Ipinapakita ang Browse sa menu. I-off kung hindi ka kailanman tumitingin sa TikTok sa loob ng app; walang binubura. |
| Analytics | On | Ipinapakita ang Analytics sa menu. I-off kung nagre-record ka lang ng mga live; walang binubura. |
| Search | On | Ipinapakita ang Search sa menu. I-off kung hindi ka kailanman naghahanap sa mga chat at tao; walang binubura. |
| Activity | On | Ipinapakita ang Activity sa menu. I-off kung hindi mo binabasa ang listahan ng mga event; nananatili pa rin ang mga ito. |
| Recordings | On | Ipinapakita ang Recordings sa menu. I-off kung hindi ka nagre-record ng mga live; nananatili ang mga file na na-save na. |
| Live co-pilot | On | Ipinapakita ang mga Co-pilot button sa Analytics at sa live viewer. I-off kung hindi ka kailanman nagla-live mismo; walang binubura. |

## Monitoring

| Setting | Default | Paliwanag |
|---|---|---|
| Profile check interval | 900 s | Gaano kadalas susuriin ang profile ng bawat tao para sa bagong follower at pagbabago ng pangalan, bio at larawan. _(per-account)_ |
| Posts check interval | 1200 s | Gaano kadalas maghahanap ng bagong video at photo post. _(per-account)_ |
| Stories check interval | 1800 s | Gaano kadalas maghahanap ng bagong story. Nawawala ang mga story pagkalipas ng 24 oras, kaya sapat na ang bawat 30 minuto. _(per-account)_ |
| Follower / following list interval | 86400 s | Gaano kadalas muling babasahin ang mga listahan ng follower at following. Malalaki ang mga ito, kaya makatwiran ang isang beses kada araw. _(per-account)_ |
| Live check interval | 60 s | Gaano kadalas susuriin kung nag-live na ang isang tao. Ang mas maikli ay mas mabilis na alerto pero mas maraming traffic. _(per-account)_ |
| Check more often near usual live times | On | Sa oras ng araw na karaniwang nagla-live ang isang account, dalawang beses na mas madalas ang mga check (hindi kailanman bababa sa 30 segundo). _(per-account)_ |
| Jitter | 20 % | Nagdaragdag ng kaunting pagkarandom sa oras ng bawat check para hindi masyadong parang robot ang kilos ng app. |
| Stagger between accounts | 8 s | Ikinakalat ang mga unang check kapag nagsimula ang app, sa halip na suriin ang lahat nang sabay-sabay. |
| Concurrent requests | 3 | Ilang check ang puwedeng tumakbo nang sabay. Mas mababa, mas magaan sa connection mo. |
| Request timeout | 30 s | Gaano katagal maghihintay ng sagot ng TikTok bago sumuko sa check na iyon. |
| Backoff base | 60 s | Pagkatapos ng nabigong check, maghihintay ng ganito katagal bago subukan ulit. Dumodoble ang paghihintay sa bawat pagkabigo. |
| Backoff ceiling | 600 s | Ang pinakamahabang paghihintay ng app sa pagitan ng mga retry kapag paulit-ulit na nabibigo ang isang bagay. |
| Alert after consecutive failures | 5 | Sasabihan ka kapag ganito karaming magkakasunod na check ang nabigo para sa isang account. |
| Follower milestone step | 1000 | Nag-aalerto kapag lumampas ang mga follower sa isang bilog na numero, hal. bawat 1,000. Itakda sa 0 para i-off. _(per-account)_ |
| Minimum gap between history points | 600 s | Gaano kadalas isine-save ang isang punto sa follower chart kapag walang nagbago. Palaging nase-save ang mga pagbabago. |

## Live

| Setting | Default | Paliwanag |
|---|---|---|
| Auto-connect to live chat | On | Kapag nag-live ang isang tao, tahimik na sumasali sa chat (walang login) para i-log ang mga komento, gift at guest. _(per-account)_ |
| Auto-open live viewer | Off | Awtomatikong binubuksan ang window ng live viewer sa sandaling mag-live ang isang tao. _(per-account)_ |
| Auto-record lives | Off | Awtomatikong nire-record ang bawat live sa isang video file sa PC mo. _(per-account)_ |
| Viewer starts muted | On | Nagbubukas ang live viewer na walang tunog. I-click ang speaker para i-unmute. |
| Viewer volume | 60 % | Panimulang lakas ng tunog para sa live viewer. |
| Stream quality | Best available | Kalidad ng video para sa panonood at pagre-record. Ang mas mababa ay mas kaunting internet at espasyo sa disk. |
| Save chat logs | On | Nagtatago ng kopya ng chat, gift at guest ng bawat live para mabasa mo mamaya. _(per-account)_ |
| Log viewer joins | Off | Ilo-log din ang lahat ng pumapasok sa live. Kapaki-pakinabang para makita ang mga tao, pero mas lumalaki nang husto ang mga log. |
| Chat lines kept in viewer | 2000 | Ilang chat message ang pananatilihin ng viewer sa screen. Nawawala ang mas luma. |
| Reconnect attempts | 5 | Kung maputol ang koneksyon ng live habang nagla-live pa sila, susubukang kumonekta ulit nang ganito karaming beses. |
| End-of-live grace | 90 s | Pagkatapos maputol ang koneksyon, maghihintay ng ganito katagal bago magpasya na tapos na talaga ang live. |
| Chat keywords to alert on | auto | Mga salita o pangalang pakikinggan sa mga live chat, pinaghihiwalay ng kuwit. Makakatanggap ka ng alerto kapag nasabi ang isa. _(per-account)_ |
| Keyword alert cooldown | 120 s | Pagkatapos ng alerto sa keyword, mananahimik tungkol sa parehong salita sa parehong live nang ganito katagal. |
| ffmpeg | auto | Ang libreng tool na nagre-record ng mga live. Iwanang walang laman at hahanapin ito ng app para sa iyo. |
| Recordings to keep per account | 0 recordings | Ang pinakabagong recording lang ng bawat account ang itatago; ang mas luma ay mapupunta sa Recycle Bin. Ang 0 ay itinatago ang lahat. _(per-account)_ |
| Make recordings smaller | Off: keep as recorded | Pagkatapos ng live, ie-encode muli ang recording para mas maliit ang kunin nitong espasyo. Gagamitin ang processor ng PC nang ilang sandali. _(per-account)_ |
| Custom: quality number | 29 | Para sa Custom. Ang 18 ay halos kapareho ng na-record, ang 40 ay napakaliit at malabo. Ang 26 hanggang 32 ay bagay sa karamihan ng live. _(per-account)_ |
| Custom: picture size | Keep the size | Para sa Custom. Pinaliliit ang mismong larawan, na pinakamalaki ang natitipid na espasyo. _(per-account)_ |
| Encode with | H.265: smallest | Ang H.265 ang gumagawa ng pinakamaliit na file. Ang H.264 ay mas malaki pero napapatugtog sa kahit ano, kasama ang mga lumang phone at editor. |
| Recording format | MP4 (remux after) | Uri ng file para sa mga recording. Napapatugtog ang MP4 kahit saan. Ang TS ay ang raw na file at pinakaligtas kung mag-crash ang PC. |
| Maximum recording length | 6.0 h | Hihinto ang recording pagkalipas ng ganito katagal, para hindi mapuno ang disk mo ng nakalimutang live. _(per-account)_ |
| Stop recording below free space | 5.0 GB | Hihinto sa pagre-record kung ganito na lang kalapit sa puno ang disk mo. |
| Warn when free space is below | 10.0 GB | Magbababala ang recording status kapag mas mababa dito ang libreng espasyo ng drive ng mga recording, bago pa kailangang huminto ang recording. |

## Guests & audience

| Setting | Default | Paliwanag |
|---|---|---|
| Detect guests in watched rooms | On | Ipinapakita kung sino ang sumasama sa host sa screen sa mga live na maraming guest. _(per-account)_ |
| Alert on every guest | Off | Alerto para sa bawat guest. Off: mag-aalerto lang kapag may sinusubaybayan kang sumali bilang guest. |
| Resolve guest names | On | Binibigyan ng pangalan ang mga guest sa pamamagitan ng pagtutugma sa mga taong nakita sa chat o sa mga naunang live. |
| Audience spotting | On | Binabantayan ang mga live chat para sa mga taong mahalaga sa iyo at sinasabi sa iyo kapag lumitaw sila. |
| Spot watched accounts in audiences | On | Hinahanap din ang mga account sa listahan mo ng Accounts kapag lumitaw sila sa live ng iba. |
| Extra people to spot | auto | Iba pang @username na hahanapin sa mga live, pinaghihiwalay ng kuwit. Hindi mo kailangang bantayan ang mga ito. |
| Spot alert cooldown per person/room | 1800 s | Pagkatapos makita ang isang tao, maghihintay ng ganito katagal bago mag-alerto tungkol sa kanila ulit sa parehong live. |

## Followers & following

| Setting | Default | Paliwanag |
|---|---|---|
| Cache follower and following lists | On | Nagtatago ng kopya kung sino ang sumusunod sa bawat account at sino ang sinusundan nila, para makapaghanap ka at makita ang mga pagbabago. _(per-account)_ |
| Cache followers | On | Isama ang listahan ng mga sumusunod sa kanila. _(per-account)_ |
| Cache following | On | Isama ang listahan ng mga sinusundan nila. _(per-account)_ |
| Most people kept per list | 20000 | Titigil sa pagbasa ng listahan pagkatapos ng ganito karaming tao. Ang malalaking listahan ay inaabot ng mahabang oras at maraming request. _(per-account)_ |
| Pause between pages | 1.5 s | Maikling pahinga sa pagitan ng bawat pahina ng listahan, para hindi masyadong mabilis na tamaan ang TikTok. |

## Insights & clips

| Setting | Default | Paliwanag |
|---|---|---|
| Value of one diamond | 0.005 | Humigit-kumulang kung magkano ang kinikita ng isang gift diamond, ginagamit sa pagtataya ng kita. Nag-iiba ang tunay na payout. _(per-account)_ |
| Currency symbol | $ | Ang simbolo ng pera na ipinapakita sa tabi ng mga pagtataya ng kita. _(per-account)_ |
| Clip lead-in | 15 s | Gaano karaming video ang itatago bago ang isang highlight kapag gumawa ka ng clip. |
| Clip lead-out | 20 s | Gaano karaming video ang itatago pagkatapos ng isang highlight kapag gumawa ka ng clip. |
| Clip export | Instant, lossless | Mabilis ang Instant at buo ang kalidad pero puwedeng magsimula nang isang segundong mas maaga. Ang Frame-accurate ay eksakto pero mas mabagal. |
| Chat subtitle display time | 4.0 s | Gaano katagal mananatili sa screen ang bawat chat message sa mga na-export na chat subtitle. |
| Gone quiet after | 3 lives | Mamarkahan ang isang top supporter bilang 'gone quiet' kapag hindi siya nakasama sa ganito karaming magkakasunod mong live. |
| Follower attribution window | 172800 s | Ang bago o nawalang follower ay iuugnay sa huling live o post sa loob ng ganitong tagal bago nito. |
| Highlight reel length | 60 s | Humigit-kumulang gaano katagal dapat ang awtomatikong highlight reel. |
| Captions on reel moments | On | Nagpapakita ng maikling caption sa bawat sandali sa reel, tulad ng 'Gift burst'. |
| Vertical reel (9:16) | On | Ginagawang patayo (9:16) ang reel para sa TikTok, Reels at Shorts. Kapag Off, pinananatili ang hugis ng recording. |

## Goals & reports

| Setting | Default | Paliwanag |
|---|---|---|
| Monthly diamond goal | 0 | Ipinapakita ng Analytics ang takbo mo laban dito. 0 = walang goal. Puwedeng magkaroon ng sariling goal ang bawat account. _(per-account)_ |
| Monthly follower goal | 0 | Mga bagong follower na dapat makuha sa isang buwan. 0 = walang goal. Puwedeng magkaroon ng sariling goal ang bawat account. _(per-account)_ |
| Make a monthly report | On | Sa simula ng bawat buwan, isang isang-pahinang ulat ng nakaraang buwan ang isine-save para sa bawat host na nag-live. |
| Tell me about unusual lives | On | Pagkatapos ng live: isang record, isang top gifter na bumalik pagkatapos ng pagkawala, o isang live na mas mababa nang malayo sa karaniwan mo. |
| Raise the live goal when it is reached | Off | Tumataas ang goal ng co-pilot ng hakbang sa ibaba sa bawat pagkakataong maabot mo ito. _(per-account)_ |
| Raise it by | 25 % | Gaano kataas ang susunod na goal. _(per-account)_ |
| Never raise it past | 0 | 0 = walang limitasyon. _(per-account)_ |
| Show take-home money | Off | Idinaragdag ang matitira sa iyo pagkatapos ng bahagi ng platform at bayad ng agency mo, sa tabi ng tinatayang halaga. _(per-account)_ |
| Platform's share | 0.0 % | Ang bahagi ng halaga ng isang diamond na itinatago ng platform. 0 kung ang halaga ng diamond mo ay ang mismong tinatanggap mo na. _(per-account)_ |
| Agency's fee | 0.0 % | Kinukuha mula sa natitira pagkatapos ng bahagi ng platform. _(per-account)_ |
| Show the forecast | On | Isang pagtataya ng mga diamond para sa mga oras na plano mo, sa Analytics → Overview. |
| Hours I plan to go live | 10.0 h | Ang pagtataya ay para sa ganito karaming oras. _(per-account)_ |
| Base it on my last | 12 lives | Ilang kamakailang live ang gagamitin ng pagtataya. |
| Ideal length: lives needed | 2 lives | Huhusgahan ang isang bahagi ng live kapag kahit ganito karaming live ang tumagal nang ganoon. |
| Ideal length: tailing off means | 40 % | Humina na ang rate kapag nananatili itong mas mababa sa bahaging ito ng pinakamagandang bahagi mo. |
| Hosts side by side: measures | auto | Iwanang walang laman para sa lahat. Pumili mula sa: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | Ang @username ng isa pang host na binabantayan ng app. Walang laman = ang binabantayang host na pinakamarami mong kaparehong viewer. _(per-account)_ |
| Posts: a live counts as following if within | 24 h | Mga oras sa pagitan ng isang post at ng simula ng susunod na live. |
| Posts: compare with my last | 10 lives | Ang karaniwan mo ay ang gitnang rate ng ganito karaming live bago nito. |
| Posts: a gap needs at least | 2 posts | Ang agwat sa pagitan ng pag-post at pag-live ay tinatawag lang na pinakamahusay kapag ganito karaming post ang meron. |
| Posts: your usual needs at least | 5 posts | Ang isang post ay tinatawag na higit o mas mababa sa karaniwan mo lang kapag kahit ganito karaming ibang post ang may reading sa parehong edad. |
| Posts: a best day or hour needs at least | 3 posts | Ang isang araw o oras ay pinapangalanan lang na pinakamagandang oras mag-post kapag kahit ganito karaming post ang meron ito. |
| Posts: taking off means | 3.0 times usual | Sumisikat ang isang kamakailang post kapag umabot ang views nito sa ganito karaming ulit ng karaniwan ng account sa parehong edad. Ang mas mababa ay mas madalas mag-alerto. _(per-account)_ |
| Best times: diamonds per viewer hour | On | Idinaragdag ang sukat na ito sa heatmap ng Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Kinokopya sa clipboard para ikaw mismo ang magpadala. Puwede mong gamitin ang {name}, {username}, {host} at {days}. _(per-account)_ |

## Live helpers

| Setting | Default | Paliwanag |
|---|---|---|
| Warn when the room is emptying | On | Nagbababala ang co-pilot kapag mabilis na bumaba ang viewers o chat. |
| Warn at a fall of | 30 % | Gaano kalaki ang pagbaba ng viewers o chat para ituring na pagbagsak. |
| Measured over | 120 s | Ang haba ng panahon kung saan sinusukat ang pagbaba. |
| Then stay quiet for | 300 s | Para hindi mag-babala ulit-ulit ang isang pagbagsak. |
| Watch | Viewers and chat | Kung babantayan ang bilang ng viewer, ang bilis ng chat, o pareho. |
| Tell me when a top supporter arrives | On | Ipinapakita sa co-pilot kapag may sumali sa live mo mula sa mga segment sa ibaba. |
| Which supporters | Whale, Regular | Mga segment mula sa Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Isang tunog kapag dumating ang top supporter, pinapatugtog sa PC na ito. |
| Show the battle gap | On | Sa ilalim ng battle bar: ang agwat, gaano kabilis nag-i-score ang bawat panig, at ang kailangan mo para makahabol. |
| Highlight the last | 30 s | Hina-highlight ang huling mga segundo ng isang battle. |
| Scoring rate measured over | 30 s | Ang mga scoring rate sa ilalim ng battle bar ay inaaverage sa ganito katagal. |
| Hide repeated messages | On | Ang message na paulit-ulit nang sobra ay inilalayo sa mga listahan ng co-pilot. |
| Repeated at least | 3 times | Ilang beses dapat lumitaw ang parehong message bago ito itago. |
| Within | 60 s | Dapat mangyari ang mga pag-uulit sa loob ng ganito katagal. |
| My warn words | auto | Sarili mong listahan. Namamarkahan ng co-pilot ang komentong may isa sa mga ito. Wala itong sinasabi tungkol sa mga patakaran ng TikTok. |
| Moderator view | Off | Ang co-pilot na walang mga halaga ng pera, para sa taong tumutulong sa room. |
| Panels to show | alerts, questions, returning, first, goal | Alinman sa: alerts, questions, returning, first, goal. |
| Digest after every live | On | Mga top moment, pinakamalaking pagbaba, bagong top gifter at ilang mungkahi, isine-save kapag natapos ang live. |
| Top moments to list | 5 | Ilan sa pinakamagagandang sandali ng live ang ililista ng digest. |
| Drop-offs to list | 3 | Ilan sa pinakamalalaking pagbaba ng viewers ang ililista ng digest. |
| A drop-off is a fall of | 20 % | Ang viewers ay bumababa nang ganito kalaking bahagi mula sa isang minuto hanggang sa susunod. |
| Top gifters to check for new faces | 5 | Papangalanan ng digest ang sinumang bago sa ganito karaming top gifter. |
| Overlays for OBS | Off | Naghahain ng limang browser-source na pahina sa PC na ito lang: goal bar, leaderboard ng gifter, mga kamakailang gift, resulta ng poll at nanalo sa giveaway. _(restart)_ |
| Port | 8765 | Ang mga pahina ay nasa http://127.0.0.1:<port>/ sa PC na ito. _(restart)_ |
| Leaderboard rows | 5 | Ilang gifter ang ipinapakita ng leaderboard overlay. |
| Recent gifts shown | 6 | Ilan sa pinakabagong gift ang ipinapakita ng recent-gifts overlay. |
| Gift-tier triggers | Off | Sumusulat ng isang linya sa Triggers/events.jsonl at sa overlay server kapag umabot ang isang gift sa isang tier, para sa ibang mga tool. |
| Tiers (diamonds) | 100, 1000, 5000 | Ang isang gift ay nagpapagana ng pinakamataas na tier na naaabot nito. |
| Remind me before a planned live | 15 min | Isang alerto nang ganito katagal bago ang isang slot sa lingguhang plano mo (co-pilot → Before you go live). 0 = walang paalala. |
| Speak alerts during a live | Off | Habang bukas ang co-pilot para sa isang live, sinasabi ng PC ang mga event na pinili sa ibaba. Walang ipinapadala sa mismong live. |
| Mute voice alerts for now | Off | Pinatatahimik ang boses at mga tunog nang hindi binabago ang mga pinili mo. Ginagawa rin ito ng speaker button sa co-pilot. |
| A gift arrives | Say it | Ang mangyayari kapag dumating ang gift na kasinlaki o mas malaki sa sukat sa ibaba: sinasabi ang nagpadala at pangalan nito, o may maikling tunog. |
| Only gifts worth at least | 100 diamonds | Mananatiling tahimik ang mas maliliit na gift, para hindi matabunan ang boses mo ng sunod-sunod na rosas. |
| A top supporter arrives | Say it | Kapag may sumali mula sa mga segment na pinili mo (Supporter arrives, sa itaas): 'Maya is here', o isang maikling tunog. |
| A new follower | Nothing | Kapag may sumunod habang nagla-live. Naka-off bilang default: sa abalang live, napakaraming sinasabi. |
| A question in chat | Nothing | Kapag nagtatapos sa tandang pananong ang isang komento, binabasa ito nang malakas. Naka-off bilang default. |
| Voice volume | 80 % | Gaano kalakas ang boses. Ang mga tunog ay gumagamit ng volume ng system mo. |
| Voice speed | 0 | Ang 0 ay ang normal na bilis ng boses. Mas mababa ay mas mabagal, mas mataas ay mas mabilis. |
| Voice | auto | Ang pangalan ng isang naka-install na boses. Walang laman = ang default ng system mo. Pumili mula sa listahan sa Voice alerts ng co-pilot. |
| Pause between lines | 1.5 s | Katahimikang iniiwan pagkatapos ng bawat binasang linya, para hindi kailanman magsama-sama ang mga alerto. |
| Lines that may wait | 5 | Kapag mas marami ang naghihintay na linya kaysa rito, ibinabagsak ang pinakaluma, para hindi magsalita nang ilang minuto ang bugso ng mga gift. |

## Live co-pilot

| Setting | Default | Paliwanag |
|---|---|---|
| Goal | Diamonds | Ang binibilang ng progress bar sa window ng co-pilot habang nagla-live. |
| Goal target | 1000 | Ang numerong gusto mong maabot sa isang live. Itinatago ng 0 ang goal bar. |
| Question stays open for | 180 s | Gaano katagal mananatili sa co-pilot ang tanong na hindi nasasagot bago ito mawala. |
| Window opacity | 92 % | Gaano ka-transparent ang window ng co-pilot, para mapanatili mo ito sa ibabaw ng ibang app. |
| Text size | 13 px | Laki ng teksto sa window ng co-pilot. |
| Open when my account goes live | Off | Awtomatikong binubuksan ang co-pilot kapag nag-live ang account sa ibaba. |
| My account | auto | Ang sarili mong @username. Itinuturing ng co-pilot ang account na ito bilang host. |

## Weekly digest

| Setting | Default | Paliwanag |
|---|---|---|
| Make a weekly digest | On | Isang beses sa isang linggo, gumagawa ng isang-pahinang buod ng paglago, pinakamagandang live, top supporter at pinakamagandang oras. |
| Day | Monday | Anong araw ginagawa ang weekly digest. |
| Time | 09:00 | Anong oras ng araw ginagawa ang weekly digest. |
| Send headline to phone | On | Ipinapadala rin ang mga pangunahing numero sa phone mo, kung naka-on ang mga phone alert. |
| Open the digest when it is ready | Off | Binubuksan ang pahina ng digest sa browser mo sa sandaling magawa ito. |

## Posts

| Setting | Default | Paliwanag |
|---|---|---|
| Track posts | On | Binabantayan ang mga bagong video at photo post. _(per-account)_ |
| Auto-download new posts | On | Sine-save sa PC mo ang bawat bagong post sa sandaling lumitaw ito. _(per-account)_ |
| Download existing posts at first check | Off | Sine-save din ang mga post na nandoon na noong idinagdag mo ang account. _(per-account)_ |
| Track stories | On | Binabantayan ang mga bagong story. _(per-account)_ |
| Auto-download stories | On | Sine-save ang mga story sa PC mo bago sila mawala pagkalipas ng 24 oras. _(per-account)_ |
| Posts examined per check | 30 | Ilan sa pinakabagong post ang titingnan sa bawat check. Sapat na ang 30 maliban kung madalas mag-post ang isang tao. |
| yt-dlp format | bv*+ba/b | Advanced: aling kalidad ng video ang pipiliin ng downloader. Iwanan kung ano ito maliban kung alam mong kailangan mo itong baguhin. |
| gallery-dl fallback for photo posts | On | Gumagamit ng pangalawang download tool para sa mga photo slideshow kapag hindi kaya ng una. |
| Download timeout | 600 s | Susuko sa isang download kung mas matagal ito kaysa rito. |
| Download sub-folder | {handle} | Paano inaayos sa mga folder ang mga download, hal. isang folder bawat account. |
| Latest posts shown for an account | 12 posts | Ilang post ang ipinapakita ng Overview ng isang account sa simula. Ang More ay nagdaragdag ng parehong bilang ulit. Puwedeng magkaroon ng sarili ang bawat account. _(per-account)_ |
| Track post performance | On | Itinatala ang views at likes ng bawat kamakailang post sa paglipas ng panahon, para makita mo kung gaano kabilis itong lumago. _(per-account)_ |
| Sample views and likes every | 3600 s | Gaano kadalas itinatala ang views at likes. Binabasa ang mga ito sa normal na posts check. _(per-account)_ |
| Track each post for | 14 days | Ang mga post na mas luma kaysa rito ay hindi na sinasampolan. |

## Notifications

| Setting | Default | Paliwanag |
|---|---|---|
| Alerts on | On | Off: walang pop-up at walang phone alert. Puwedeng i-off nang mag-isa ang bawat account; naitatala pa rin ang aktibidad nito. _(per-account)_ |
| Windows toasts | On | Nagpapakita ng mga pop-up notification sa PC na ito. |
| Toast sound | On | Nagpapatugtog ng tunog sa bawat pop-up. |
| Which sound | Windows default | Ang tunog na pinapatugtog ng isang alerto. Puwedeng magkaroon ng sarili ang bawat account, para alam mo kung sino ito nang hindi tumitingin. _(per-account)_ |
| My own sound file | auto | Isang .wav file na patutugtugin kapag pinili ang 'My own sound file'. Puwedeng magkaroon ng sarili ang bawat account. _(per-account)_ |
| ntfy push to phone | Off | Nagpapadala ng mga alerto sa phone mo gamit ang libreng ntfy app. I-scan ang QR code sa itaas para i-set up. |
| ntfy server | https://ntfy.sh | Ang ntfy service na gagamitin. Iwanan sa ntfy.sh maliban kung may sarili kang pinapatakbo. |
| ntfy topic | auto | Ang pribadong pangalan ng channel mo para sa mga phone alert. Mababasa ito ng sinumang nakakaalam nito, kaya panatilihing lihim. |
| ntfy access token | auto | Kailangan lang kung nagpapatakbo ka ng sarili mong ntfy server na may password. |
| Attach cover/avatar images | On | Idinaragdag ang profile picture o cover ng video sa mga phone alert. |
| Discord alerts for a team | Off | Ipinapadala ang mga alertong may tsek sa ilalim ng Events sa isang Discord channel. Mababasa ito ng lahat ng nasa channel na iyon. |
| Discord webhook link | auto | I-paste ang webhook link mula sa mga setting ng channel (Integrations, Webhooks). Panatilihing pribado: nagbibigay ito ng kakayahan sa sinuman na mag-post doon. |
| Telegram alerts for a team | Off | Ipinapadala ang mga alertong may tsek sa ilalim ng Events sa isang Telegram chat sa pamamagitan ng sarili mong bot. Mababasa ito ng lahat ng nasa chat na iyon. |
| Telegram bot token | auto | Ang token na ibinigay ng BotFather para sa bot mo. Panatilihing pribado: nagbibigay ito ng kakayahan sa sinuman na magpadala bilang bot. |
| Telegram chat ID | auto | Ang numero ng chat o group kung saan nagpo-post ang bot (ang sa group ay nagsisimula sa -), o isang public na @channelname. |
| Do not disturb | Off | Pinatatahimik ang bawat alerto. Naitatala pa rin ang lahat sa Activity. |
| Quiet hours | Off | In-on ang quiet hours, halimbawa sa magdamag. |
| Quiet from | 23:00 | Kapag nagsisimula ang quiet hours. |
| Quiet until | 07:30 | Kapag nagtatapos ang quiet hours. |
| During quiet hours | Deliver silently | Ang mangyayari sa quiet hours: dumarating nang tahimik ang mga alerto, pinipigil, o mga live lang ang nakakalusot. |
| Toast 'Mute' button duration | 60 min | Gaano katagal pinatatahimik ng Mute button sa isang pop-up ang mga alerto. |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| Setting | Default | Paliwanag |
|---|---|---|
| Phone app | Off | Naghahain ng TT HostKit na kasinlaki ng phone sa mga phone na ipa-pair mo sa pamamagitan ng pag-scan ng code. Sa sarili mo lang na Wi-Fi; naka-off bilang default. |
| Let the phone make changes | On | On: ang naka-pair na phone ay puwedeng mag-pause, mag-check, mag-record at magdagdag ng mga account. Off: makakatingin lang ito. Hindi ito kailanman makakapagbura. |
| Port | 8787 | Ang port kung saan hinahain ang phone app. Puwedeng magtanong nang isang beses ang Windows kung papayagan ito sa mga private network: sumagot ng oo. |
| Pairing key | auto | Ang lihim sa loob ng pairing code. Mabubuksan ng sinumang nasa Wi-Fi mo na may hawak nito ang phone app, kaya panatilihing pribado. |
| Show notes about viewers in the phone app | Off | On: ang mga tala tungkol sa viewer ay makikita sa phone app ng lahat ng naka-pair. Off: nasa PC na ito lang ang mga ito. |
| View-only people may write notes | Off | On: ang mga view-only ay puwede ring sumulat ng mga tala tungkol sa viewer at handover note. Hindi pa rin nila mababago ang iba pa. |

## Capture

| Setting | Default | Paliwanag |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Gumagana sa bawat window ng app. Walang laman = walang shortcut. |
| Copy each screenshot to the clipboard | On | Handa nang i-paste sa chat o sa isang editor. |
| Screenshots folder | auto | Walang laman = <data>/Screenshots. Isang folder bawat account sa loob nito. |
| Record shortcut | Ctrl+Shift+R | Nagsisimula at humihinto ng recording ng window na nasa harap. Walang laman = walang shortcut. |
| Record sound | On | Ang pinapatugtog ng PC (ang live o ang replay habang naririnig mo) ay napupunta sa recording. |
| Recording shape | As the window | Ang nakatakdang hugis ay inilalagay ang window sa loob ng frame na iyon. |
| Save the last | 30 s | Gaano karami ng isang live ang hihiwain ng shortcut na 'Save the last seconds' mula sa recording na tumatakbo. |
| Save the last seconds shortcut | Ctrl+Shift+L | Walang laman = walang shortcut. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Ang hugis ng mga share card at animated card. |
| Show the TikTok safe-zone guide | Off | Minamarkahan kung nasaan ang sariling mga button at caption ng TikTok, sa presentation mode at sa mga preview ng card. Hindi kailanman sa naka-save na file. |
| Presentation mode shortcut | Ctrl+Shift+P | Walang laman = walang shortcut. Laging lumalabas sa presentation mode ang Esc. |
| Text size in presentation mode | 125 % | Mas madaling basahin sa phone ang mas malaking teksto. Ang 100 % ang normal na laki. |
| Stamp captures with the brand | On | Nagdaragdag ng manipis na strip na may larawan ng host, handle at credit mo sa ilalim ng mga screenshot, larawan ng panel at recording ng host na iyon. _(per-account)_ |
| Brand colour | #7C6CFF | Isang kulay bilang #RRGGBB. Ginagamit sa mga card at sa stamp. _(per-account)_ |
| Second brand colour | #22D3EE | Isang kulay bilang #RRGGBB. _(per-account)_ |
| Editor's credit | auto | Halimbawa: Edit by @yourname. Ipinapakita nang maliit sa mga card at sa stamp. _(per-account)_ |
| Hashtags for captions | #tiktoklive #live | Idinaragdag sa bawat caption na binubuo. _(per-account)_ |

## TikTok account

| Setting | Default | Paliwanag |
|---|---|---|
| Use my sign-in for checks | Off | Hinahayaan ang mga check at download na makita ang nakikita ng account mo. Ang Off ang pinakaligtas: puwedeng limitahan ng TikTok ang mga account na ginagamit ng mga tool. |

## Network

| Setting | Default | Paliwanag |
|---|---|---|
| Proxy | auto | Iwanang walang laman kung sakop ng VPN mo ang buong PC. Punan lang ito kung gumagamit ka ng proxy app. _(restart)_ |
| Browser impersonation | Chrome | Aling browser ang ginagaya ng app kapag nakikipag-usap sa TikTok. Pinakamahusay ang Chrome. |
| Pause checks while offline | On | Kung hindi maabot ang TikTok (halimbawa naka-off ang VPN), i-pause ang mga check sa halip na mag-ipon ng mga error. |
| Offline retry | 20 s | Habang offline, gaano kadalas susubukan kung maaabot na ulit ang TikTok. |

## Storage

| Setting | Default | Paliwanag |
|---|---|---|
| Data folder | auto | Pangunahing folder para sa data ng app. Iwanang walang laman para sa karaniwang lokasyon ng Windows. _(restart)_ |
| Downloads folder | auto | Kung saan napupunta ang mga na-save na post at story. Iwanang walang laman para panatilihin ang mga ito sa data folder. _(restart)_ |
| Recordings folder | auto | Kung saan napupunta ang mga na-record na live. Pumili ng malaking drive kung marami kang nire-record. _(restart)_ |
| Chat logs folder | auto | Kung saan napupunta ang mga na-save na live chat. _(restart)_ |
| Keep logs for | 14 days | Binubura ang mga lumang log file pagkalipas ng ganito karaming araw. |
| Keep cache for | 30 days | Nililinis ang mga pansamantalang file (larawan, preview) pagkalipas ng ganito karaming araw. |
| Keep activity for | 365 days | Inaalis ang mga entry sa Activity na mas luma kaysa rito. |
| Clean up automatically | Off | Kusang ina-apply ang mga patakaran sa ibaba nang ilang beses isang araw. Off: walang aalisin sa ibaba hangga't hindi ka maglilinis nang mano-mano. |
| Keep recordings for | 0 days | Ang mga recording na mas luma kaysa rito ay mapupunta sa Recycle Bin. Ang 0 ay itinatago ang mga ito habambuhay. |
| Most space for recordings | 0 GB | Kapag mas malaki ang kinukuhang espasyo ng mga recording kaysa rito, uunahin ang pinakaluma. Ang 0 ay walang limitasyon. |
| Keep saved posts for | 0 days | Ang mga na-save na post at story na mas luma kaysa rito ay mapupunta sa Recycle Bin. Ang 0 ay itinatago ang mga ito habambuhay. |
| Keep chat and gifts of lives for | 0 days | Ang mga mas lumang live ay mawawalan ng chat at gift, kaya aalis sila sa Replay, Search at Insights. Ang 0 ay itinatago ang mga ito habambuhay. |
| Keep clips for | 0 days | Ang mga clip at highlight reel na mas luma kaysa rito ay mapupunta sa Recycle Bin. Ang 0 ay itinatago ang mga ito habambuhay. |
| Keep exports for | 0 days | Ang mga na-export na file na mas luma kaysa rito ay mapupunta sa Recycle Bin. Ang 0 ay itinatago ang mga ito habambuhay. |
| Keep screenshots and app recordings for | 0 days | Ang mga screenshot, recording ng app at card na mas luma kaysa rito ay mapupunta sa Recycle Bin. Ang 0 ay itinatago ang mga ito habambuhay. |
| Keep follower history for | 0 days | Inaalis ang mga punto sa follower chart na mas luma kaysa rito. Ang 0 ay itinatago ang buong kasaysayan. |
| Keep post view samples for | 0 days | Inaalis ang mga reading ng views ng post na mas luma kaysa rito. Ang 0 ay itinatago ang lahat. |
| Keep "no longer listed" followers for | 0 days | Ang mga taong umalis sa listahan ng follower ay kakalimutan pagkalipas ng ganito katagal. Ang 0 ay itinatago ang mga ito habambuhay. |
| Keep remembered viewers for | 0 days | Ang mga viewer na hindi nakita sa isang live nang ganito katagal ay kakalimutan. Ang 0 ay itinatago ang mga ito habambuhay. |

## Updates

| Setting | Default | Paliwanag |
|---|---|---|
| Check GitHub for app updates | On | Sinusuri ang mas bagong bersyon ng TT HostKit isang beses kada araw. |
| Install app updates automatically | Off | Kusang ini-install ang mga bagong bersyon. Off: tatanungin ka muna. Hindi ito kailanman nag-a-update sa gitna ng recording. |
| Include pre-releases | Off | Nag-aalok din ng mga test version bago sila matapos. Iwanang off para sa katatagan. |
| Auto-update tools | On | Pinananatiling napapanahon ang mga download tool. Madalas magbago ang TikTok, kaya pinapanatili nitong gumagana ang mga bagay. |
| Check every | 24 h | Gaano kadalas susuriin ang mga update. |
| Update yt-dlp | On | Panatilihing napapanahon ang video downloader. |
| Update gallery-dl | On | Panatilihing napapanahon ang photo downloader. |
| Update TikTokLive | Within 7.x only | Panatilihing napapanahon ang live-chat tool. Iniiwasan ng 'Within 7.x' ang malalaking pagbabagong puwedeng makasira ng mga feature. |
