# Ayarlar başvurusu

Her ayar **Settings** sayfasındadır ve siz değiştirdikçe kaydedilir. Bu sayfa `tthostkit/settings_schema.py` dosyasından üretilmiştir.

**Hesap başına** ayarlar, **Accounts → Overrides** altında tek bir hesap için geçersiz kılınabilir. **Yeniden başlatma**, değişikliğin uygulamayı yeniden başlattıktan sonra geçerli olduğu anlamına gelir.

## General

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Language | auto | Uygulamanın dili. Yanındaki English düğmesi her zaman İngilizceye döndürür. |
| Theme | Dark | Koyu ya da açık renkler. 'Follow Windows' Windows ayarınıza uyar. |
| Sidebar | Pinned open | Pinned menüyü açık tutar. Auto-hide menüyü simgelere küçültür ve üzerine geldiğinizde açar. |
| Sidebar side | Follow the language | Menüyü sola ya da sağa koyar. 'Follow the language' menüyü Arapça ve Urduca için sağa, diğer dillerde sola koyar. |
| Back and Forward bar | On | Nereden geldiğinizi, sağ üstte Back ve Forward ile gösterir. Alt+Left, Alt+Right ve fare yan düğmeleri de çalışır. |
| Start with Windows | On | Windows'ta oturum açtığınızda TT HostKit'i kendiliğinden açar, böylece hiçbir canlı yayını kaçırmazsınız. |
| Start minimised to tray | On | Windows ile başladığında pencere açmaz, sessizce tepside bekler. |
| Close button hides to tray | Off | On: X pencereyi tepsi simgesine gizler ve izlemeye devam eder. Off: X uygulamayı tamamen kapatır. |
| Ask before quitting | Off | Çıkmadan önce 'Emin misiniz?' diye sorar, böylece izlemeyi yanlışlıkla durdurmazsınız. |
| Log level | Info | Logs sayfasına ne kadar ayrıntı yazılacağı. Bir sorun bildirmiyorsanız Info'da bırakın. |
| Browse | On | Menüde Browse'u gösterir. Uygulamanın içinde TikTok'a hiç bakmıyorsanız kapatın; hiçbir şey silinmez. |
| Analytics | On | Menüde Analytics'i gösterir. Yalnızca canlı yayın kaydediyorsanız kapatın; hiçbir şey silinmez. |
| Search | On | Menüde Search'ü gösterir. Sohbetlerde ve kişilerde hiç arama yapmıyorsanız kapatın; hiçbir şey silinmez. |
| Activity | On | Menüde Activity'yi gösterir. Olay listesini okumuyorsanız kapatın; olaylar yine de saklanır. |
| Recordings | On | Menüde Recordings'i gösterir. Canlı yayın kaydetmiyorsanız kapatın; kaydedilmiş dosyalar kalır. |
| Live co-pilot | On | Analytics'te ve canlı izleyicide Co-pilot düğmelerini gösterir. Kendiniz hiç canlı yayın yapmıyorsanız kapatın; hiçbir şey silinmez. |

## Monitoring

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Profile check interval | 900 s | Yeni takipçiler, ad, biyografi ve fotoğraf değişiklikleri için her kişinin profilinin ne sıklıkla kontrol edileceği. _(hesap başına)_ |
| Posts check interval | 1200 s | Yeni videoların ve fotoğraf gönderilerinin ne sıklıkla aranacağı. _(hesap başına)_ |
| Stories check interval | 1800 s | Yeni hikayelerin ne sıklıkla aranacağı. Hikayeler 24 saat sonra kaybolur, bu yüzden 30 dakikada bir yeterlidir. _(hesap başına)_ |
| Follower / following list interval | 86400 s | Takipçi ve takip edilen listelerinin ne sıklıkla yeniden okunacağı. Bunlar büyüktür, bu yüzden günde bir makuldür. _(hesap başına)_ |
| Live check interval | 60 s | Birinin canlı yayına çıkıp çıkmadığının ne sıklıkla kontrol edileceği. Daha kısa süre daha hızlı uyarı ama daha fazla trafik demektir. _(hesap başına)_ |
| Check more often near usual live times | On | Bir hesabın genelde canlı yayına çıktığı saatlerde kontroller iki kat sık yapılır (30 saniyenin altına hiç inmez). _(hesap başına)_ |
| Jitter | 20 % | Uygulama daha az robot gibi davransın diye her kontrol zamanına biraz rastgelelik ekler. |
| Stagger between accounts | 8 s | Uygulama başlarken herkesi bir anda kontrol etmek yerine ilk kontrolleri yayar. |
| Concurrent requests | 3 | Aynı anda kaç kontrol çalışabileceği. Düşük değer bağlantınıza daha nazik davranır. |
| Request timeout | 30 s | O kontrolden vazgeçmeden önce TikTok'un yanıtı için ne kadar bekleneceği. |
| Backoff base | 60 s | Başarısız bir kontrolden sonra yeniden denemeden önce bu kadar bekler. Bekleme her başarısızlıkta ikiye katlanır. |
| Backoff ceiling | 600 s | Bir şey sürekli başarısız olurken denemeler arasında uygulamanın bekleyeceği en uzun süre. |
| Alert after consecutive failures | 5 | Bir hesap üst üste bu kadar kontrolde başarısız olduğunda sizi uyarır. |
| Follower milestone step | 1000 | Takipçi sayısı yuvarlak bir sayıyı geçtiğinde, örneğin her 1.000'de, uyarır. Kapatmak için 0 yapın. _(hesap başına)_ |
| Minimum gap between history points | 600 s | Hiçbir şey değişmediğinde takipçi grafiğine ne sıklıkla bir nokta kaydedileceği. Değişiklikler her zaman kaydedilir. |

## Live

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Auto-connect to live chat | On | Biri canlı yayına çıktığında yorumları, hediyeleri ve konukları kaydetmek için sohbete sessizce (girişsiz) katılır. _(hesap başına)_ |
| Auto-open live viewer | Off | Biri canlı yayına çıktığı anda canlı izleyici penceresini kendiliğinden açar. _(hesap başına)_ |
| Auto-record lives | Off | Her canlı yayını bilgisayarınızda bir video dosyasına kendiliğinden kaydeder. _(hesap başına)_ |
| Viewer starts muted | On | Canlı izleyici sesi kapalı açılır. Sesi açmak için hoparlöre tıklayın. |
| Viewer volume | 60 % | Canlı izleyicinin başlangıç ses düzeyi. |
| Stream quality | Best available | İzleme ve kayıt için video kalitesi. Düşük kalite daha az internet ve disk alanı kullanır. |
| Save chat logs | On | Her canlı yayının sohbetinin, hediyelerinin ve konuklarının bir kopyasını saklar, böylece sonra okuyabilirsiniz. _(hesap başına)_ |
| Log viewer joins | Off | Canlı yayına giren herkesi de kaydeder. İnsanları fark etmek için yararlıdır ama kayıtları çok büyütür. |
| Chat lines kept in viewer | 2000 | İzleyicinin ekranda kaç sohbet mesajı tutacağı. Eskileri kayar gider. |
| Reconnect attempts | 5 | Kişi hâlâ canlıyken canlı yayın bağlantısı kopsa, bu kadar kez yeniden bağlanmayı dener. |
| End-of-live grace | 90 s | Bağlantı koptuktan sonra canlı yayının gerçekten bittiğine karar vermeden önce bu kadar bekler. |
| Chat keywords to alert on | auto | Canlı sohbetlerde dinlenecek sözcükler ya da adlar, virgülle ayrılmış. Biri söylendiğinde uyarı alırsınız. _(hesap başına)_ |
| Keyword alert cooldown | 120 s | Bir anahtar sözcük uyarısından sonra, aynı canlı yayında aynı sözcük için bu kadar süre sessiz kalır. |
| ffmpeg | auto | Canlı yayınları kaydeden ücretsiz araç. Boş bırakırsanız uygulama onu sizin için bulur. |
| Recordings to keep per account | 0 recordings | Her hesabın yalnızca en yeni kayıtları tutulur; eskileri Geri Dönüşüm Kutusu'na gider. 0 hepsini tutar. _(hesap başına)_ |
| Make recordings smaller | Off: keep as recorded | Canlı yayın bittikten sonra kaydı daha az yer kaplasın diye yeniden kodlar. Bir süre bilgisayarın işlemcisini kullanır. _(hesap başına)_ |
| Custom: quality number | 29 | Custom için. 18 kaydedilene neredeyse eşittir, 40 çok küçük ve yumuşaktır. 26 ile 32 çoğu canlı yayına uyar. _(hesap başına)_ |
| Custom: picture size | Keep the size | Custom için. Görüntünün kendisini küçültür, en çok yer kazandıran budur. _(hesap başına)_ |
| Encode with | H.265: smallest | H.265 en küçük dosyayı verir. H.264 daha büyüktür ama eski telefonlar ve düzenleyiciler dahil her yerde oynar. |
| Recording format | MP4 (remux after) | Kayıtların dosya türü. MP4 her yerde oynar. TS ham dosyadır ve bilgisayar çökerse en güvenlisidir. |
| Maximum recording length | 6.0 h | Unutulmuş bir canlı yayın diskinizi doldurmasın diye, kaydı bu süre sonra durdurur. _(hesap başına)_ |
| Stop recording below free space | 5.0 GB | Diskiniz bu kadar dolmaya yaklaşırsa kaydı durdurur. |
| Warn when free space is below | 10.0 GB | Kayıtların bulunduğu sürücüde boş alan bundan azsa, kayıt durmak zorunda kalmadan önce kayıt durumu uyarır. |

## Guests & audience

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Detect guests in watched rooms | On | Çok konuklu canlı yayınlarda ekranda kimin yayıncıya katıldığını gösterir. _(hesap başına)_ |
| Alert on every guest | Off | Her konuk için uyarı verir. Off: yalnızca izlediğiniz biri konuk olarak katıldığında uyarır. |
| Resolve guest names | On | Konukları sohbette ya da önceki canlı yayınlarda görülen kişilerle eşleştirerek ad verir. |
| Audience spotting | On | Önem verdiğiniz kişiler için canlı sohbetleri izler ve ortaya çıktıklarında size söyler. |
| Spot watched accounts in audiences | On | Accounts listenizdeki hesapları, başkasının canlı yayınında göründüklerinde de fark eder. |
| Extra people to spot | auto | Canlı yayınlarda aranacak başka @kullanıcı adları, virgülle ayrılmış. Onları izlemenize gerek yok. |
| Spot alert cooldown per person/room | 1800 s | Birini fark ettikten sonra, aynı canlı yayında onun için yeniden uyarmadan önce bu kadar bekler. |

## Followers & following

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Cache follower and following lists | On | Her hesabı kimin takip ettiğinin ve hesabın kimleri takip ettiğinin bir kopyasını tutar, böylece arama yapabilir ve değişiklikleri görebilirsiniz. _(hesap başına)_ |
| Cache followers | On | Onları takip edenlerin listesini de içerir. _(hesap başına)_ |
| Cache following | On | Onların takip ettiği kişilerin listesini de içerir. _(hesap başına)_ |
| Most people kept per list | 20000 | Bir liste bu kadar kişiye ulaşınca okumayı bırakır. Çok büyük listeler uzun sürer ve çok istek gerektirir. _(hesap başına)_ |
| Pause between pages | 1.5 s | Bir listenin her sayfası arasında kısa bir ara verir, böylece TikTok'a çok hızlı yüklenilmez. |

## Insights & clips

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Value of one diamond | 0.005 | Bir hediye elmasının yaklaşık kazancı; kazanç tahmini için kullanılır. Gerçek ödemeler değişir. _(hesap başına)_ |
| Currency symbol | $ | Kazanç tahminlerinin yanında gösterilen para simgesi. _(hesap başına)_ |
| Clip lead-in | 15 s | Klip yaparken öne çıkan anın öncesinden ne kadar video tutulacağı. |
| Clip lead-out | 20 s | Klip yaparken öne çıkan anın sonrasından ne kadar video tutulacağı. |
| Clip export | Instant, lossless | Instant hızlıdır ve tam kaliteyi korur ama bir saniye erken başlayabilir. Frame-accurate tam isabetlidir ama daha yavaştır. |
| Chat subtitle display time | 4.0 s | Dışa aktarılan sohbet altyazılarında her sohbet mesajının ekranda ne kadar kalacağı. |
| Gone quiet after | 3 lives | Bir üst destekçi, canlı yayınlarınızdan üst üste bu kadarını kaçırırsa 'gone quiet' olarak işaretlenir. |
| Follower attribution window | 172800 s | Yeni ya da kaybedilen bir takipçi, ondan önceki bu süre içindeki son canlı yayına ya da gönderiye yazılır. |
| Highlight reel length | 60 s | Otomatik öne çıkanlar videosunun yaklaşık ne kadar uzun olacağı. |
| Captions on reel moments | On | Videodaki her ana, örneğin 'Gift burst' gibi kısa bir yazı koyar. |
| Vertical reel (9:16) | On | Videoyu TikTok, Reels ve Shorts için dikey (9:16) yapar. Off kaydın şeklini korur. |

## Goals & reports

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Monthly diamond goal | 0 | Analytics, temponuzu buna göre gösterir. 0 = hedef yok. Her hesabın kendi hedefi olabilir. _(hesap başına)_ |
| Monthly follower goal | 0 | Bir ayda kazanılacak yeni takipçi sayısı. 0 = hedef yok. Her hesabın kendi hedefi olabilir. _(hesap başına)_ |
| Make a monthly report | On | Her ayın başında, canlı yayına çıkan her yayıncı için önceki ayın tek sayfalık raporu kaydedilir. |
| Tell me about unusual lives | On | Bir canlı yayından sonra: bir rekor, bir aradan sonra geri dönen üst hediye gönderen ya da olağan düzeyinizin çok altında bir canlı yayın. |
| Raise the live goal when it is reached | Off | Co-pilot'un hedefi, her ulaştığınızda aşağıdaki adım kadar yükselir. _(hesap başına)_ |
| Raise it by | 25 % | Bir sonraki hedefin ne kadar yüksek olacağı. _(hesap başına)_ |
| Never raise it past | 0 | 0 = sınır yok. _(hesap başına)_ |
| Show take-home money | Off | Tahmini değerin yanında, platformun payı ve ajansınızın ücreti düşüldükten sonra elinizde kalanı ekler. _(hesap başına)_ |
| Platform's share | 0.0 % | Bir elmasın değerinden platformun aldığı kısım. Elmas değeriniz zaten eline geçen tutarsa 0 yapın. _(hesap başına)_ |
| Agency's fee | 0.0 % | Platformun payından sonra kalan tutardan alınır. _(hesap başına)_ |
| Show the forecast | On | Analytics → Overview üzerinde, planladığınız saatler için bir elmas tahmini. |
| Hours I plan to go live | 10.0 h | Tahmin bu kadar saat içindir. _(hesap başına)_ |
| Base it on my last | 12 lives | Tahminin kaç son canlı yayını kullanacağı. |
| Ideal length: lives needed | 2 lives | Bir canlı yayın bölümü, en az bu kadar canlı yayın o kadar sürdüğünde değerlendirilir. |
| Ideal length: tailing off means | 40 % | Hız, en iyi bölümünüzün bu payının altında kaldığında düşmüş sayılır. |
| Hosts side by side: measures | auto | Hepsi için boş bırakın. Şunlardan seçin: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | Bu uygulamanın izlediği başka bir yayıncının @kullanıcı adı. Boş = en çok izleyiciyi paylaştığınız izlenen yayıncı. _(hesap başına)_ |
| Posts: a live counts as following if within | 24 h | Bir gönderi ile sonraki canlı yayının başlangıcı arasındaki saat. |
| Posts: compare with my last | 10 lives | Olağan düzeyiniz, öncesindeki bu kadar canlı yayının orta hızıdır. |
| Posts: a gap needs at least | 2 posts | Gönderi ile canlı yayına çıkış arasındaki bir aralık, ancak bu kadar gönderiyle en iyi diye adlandırılır. |
| Posts: your usual needs at least | 5 posts | Bir gönderi, ancak aynı yaşta en az bu kadar başka gönderinin ölçümü olduğunda olağan düzeyinizin üstünde ya da altında diye adlandırılır. |
| Posts: a best day or hour needs at least | 3 posts | Bir gün ya da saat, ancak en az bu kadar gönderisi olduğunda paylaşım için en iyi zaman diye adlandırılır. |
| Posts: taking off means | 3.0 times usual | Yeni bir gönderinin görüntülenmesi, hesabın aynı yaştaki olağan düzeyinin bu kadar katına ulaştığında gönderi yükselişte sayılır. Düşük değer daha sık uyarır. _(hesap başına)_ |
| Best times: diamonds per viewer hour | On | Bu ölçüyü Best times ısı haritasına ekler. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Kendiniz göndermeniz için panoya kopyalanır. {name}, {username}, {host} ve {days} kullanabilirsiniz. _(hesap başına)_ |

## Live helpers

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Warn when the room is emptying | On | İzleyici ya da sohbet hızla düşerse co-pilot uyarır. |
| Warn at a fall of | 30 % | İzleyicideki ya da sohbetteki ne kadarlık bir düşüşün düşüş sayılacağı. |
| Measured over | 120 s | Düşüşün hangi süre boyunca ölçüleceği. |
| Then stay quiet for | 300 s | Böylece tek bir düşüş tekrar tekrar uyarmaz. |
| Watch | Viewers and chat | İzleyici sayısının, sohbet hızının ya da ikisinin izlenip izlenmeyeceği. |
| Tell me when a top supporter arrives | On | Aşağıdaki kesimlerden biri canlı yayınınıza katıldığında co-pilot'ta gösterilir. |
| Which supporters | Whale, Regular | Analytics → Gifters içindeki kesimler: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Bir üst destekçi geldiğinde bu bilgisayarda çalınan ses. |
| Show the battle gap | On | Savaş çubuğunun altında: aradaki fark, her tarafın ne hızla puan aldığı ve berabere kalmak için neye ihtiyacınız olduğu. |
| Highlight the last | 30 s | Bir savaşın son saniyeleri vurgulanır. |
| Scoring rate measured over | 30 s | Savaş çubuğunun altındaki puan hızları bu süre boyunca ortalanır. |
| Hide repeated messages | On | Çok sık tekrarlanan bir mesaj co-pilot'un listelerinin dışında tutulur. |
| Repeated at least | 3 times | Aynı mesajın gizlenmeden önce kaç kez görünmesi gerektiği. |
| Within | 60 s | Tekrarların bu süre içinde olması gerekir. |
| My warn words | auto | Kendi listeniz. Co-pilot, bunlardan birini içeren bir yorumu işaretler. TikTok'un kuralları hakkında bir şey söylemez. |
| Moderator view | Off | Odada yardım eden biri için para rakamları olmayan co-pilot. |
| Panels to show | alerts, questions, returning, first, goal | Şunlardan herhangi biri: alerts, questions, returning, first, goal. |
| Digest after every live | On | Canlı yayın bittiğinde kaydedilen en iyi anlar, en büyük düşüşler, yeni üst hediye gönderenler ve birkaç öneri. |
| Top moments to list | 5 | Özetin, canlı yayının en iyi anlarından kaçını listeleyeceği. |
| Drop-offs to list | 3 | Özetin, izleyicideki en büyük düşüşlerden kaçını listeleyeceği. |
| A drop-off is a fall of | 20 % | İzleyicilerin bir dakikadan sonrakine bu oranda düşmesi. |
| Top gifters to check for new faces | 5 | Özet, bu kadar üst hediye gönderen arasında yeni olan herkesi adıyla belirtir. |
| Overlays for OBS | Off | Yalnızca bu bilgisayarda beş tarayıcı kaynağı sayfası sunar: hedef çubuğu, hediye gönderen sıralaması, son hediyeler, anket sonuçları ve çekiliş kazananı. _(yeniden başlatma)_ |
| Port | 8765 | Sayfalar bu bilgisayarda http://127.0.0.1:<port>/ adresindedir. _(yeniden başlatma)_ |
| Leaderboard rows | 5 | Sıralama overlay'inin kaç hediye göndereni göstereceği. |
| Recent gifts shown | 6 | Son hediyeler overlay'inin en son hediyelerden kaçını göstereceği. |
| Gift-tier triggers | Off | Bir hediye bir kademeye ulaştığında, başka araçlar için Triggers/events.jsonl dosyasına ve overlay sunucusuna bir satır yazar. |
| Tiers (diamonds) | 100, 1000, 5000 | Bir hediye, ulaştığı en yüksek kademeyi tetikler. |
| Remind me before a planned live | 15 min | Haftalık planınızdaki bir aralıktan (co-pilot → Before you go live) bu kadar önce bir uyarı. 0 = hatırlatma yok. |
| Speak alerts during a live | Off | Co-pilot bir canlı yayın için açıkken bilgisayar aşağıda seçilen olayları sesli söyler. Canlı yayının kendisine hiçbir şey gönderilmez. |
| Mute voice alerts for now | Off | Seçimlerinizi değiştirmeden konuşmayı ve sesleri susturur. Co-pilot'taki hoparlör düğmesi aynı işi yapar. |
| A gift arrives | Say it | Aşağıdaki boyutta ya da daha büyük bir hediye geldiğinde ne olacağı: göndereni ve adı söylenir ya da kısa bir ses çalınır. |
| Only gifts worth at least | 100 diamonds | Daha küçük hediyeler sessiz kalır, böylece bir gül yağmuru sizin sesinizin üstüne konuşmaz. |
| A top supporter arrives | Say it | Seçtiğiniz kesimlerden biri (yukarıdaki Supporter arrives) katıldığında: 'Maya is here' ya da kısa bir ses. |
| A new follower | Nothing | Canlı yayın sırasında biri takip ettiğinde. Varsayılan olarak kapalıdır: yoğun bir canlı yayında çok fazla konuşma olur. |
| A question in chat | Nothing | Bir yorum soru işaretiyle bittiğinde sesli okunur. Varsayılan olarak kapalıdır. |
| Voice volume | 80 % | Sesin ne kadar yüksek olacağı. Sesler sisteminizin ses düzeyini kullanır. |
| Voice speed | 0 | 0 sesin normal hızıdır. Düşük değer daha yavaş, yüksek değer daha hızlıdır. |
| Voice | auto | Yüklü bir sesin adı. Boş = sisteminizin varsayılanı. Co-pilot'un Voice alerts bölümündeki listeden seçin. |
| Pause between lines | 1.5 s | Her sesli satırdan sonra bırakılan sessizlik, böylece uyarılar birbirine karışmaz. |
| Lines that may wait | 5 | Bundan fazla satır beklerse en eskisi atılır, böylece bir hediye yağmuru dakikalarca konuşmaz. |

## Live co-pilot

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Goal | Diamonds | Co-pilot penceresindeki ilerleme çubuğunun bir canlı yayın sırasında neyi saydığı. |
| Goal target | 1000 | Tek bir canlı yayında ulaşmak istediğiniz sayı. 0 hedef çubuğunu gizler. |
| Question stays open for | 180 s | Yanıtlanmamış bir sorunun düşmeden önce co-pilot'ta ne kadar kalacağı. |
| Window opacity | 92 % | Co-pilot penceresinin ne kadar saydam olacağı, böylece diğer uygulamaların üstünde tutabilirsiniz. |
| Text size | 13 px | Co-pilot penceresindeki yazının boyutu. |
| Open when my account goes live | Off | Aşağıdaki hesap canlı yayına çıktığında co-pilot'u kendiliğinden açar. |
| My account | auto | Kendi @kullanıcı adınız. Co-pilot bu hesabı yayıncı olarak kabul eder. |

## Weekly digest

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Make a weekly digest | On | Haftada bir, büyüme, en iyi canlı yayın, üst destekçiler ve en iyi zaman hakkında tek sayfalık bir özet hazırlar. |
| Day | Monday | Haftalık özetin hangi gün hazırlanacağı. |
| Time | 09:00 | Haftalık özetin günün hangi saatinde hazırlanacağı. |
| Send headline to phone | On | Telefon uyarıları açıksa, ana rakamları telefonunuza da gönderir. |
| Open the digest when it is ready | Off | Özet hazırlanır hazırlanmaz özet sayfasını tarayıcınızda açar. |

## Posts

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Track posts | On | Yeni videoları ve fotoğraf gönderilerini izler. _(hesap başına)_ |
| Auto-download new posts | On | Her yeni gönderiyi göründüğü anda bilgisayarınıza kaydeder. _(hesap başına)_ |
| Download existing posts at first check | Off | Hesabı eklediğinizde zaten orada olan gönderileri de kaydeder. _(hesap başına)_ |
| Track stories | On | Yeni hikayeleri izler. _(hesap başına)_ |
| Auto-download stories | On | Hikayeleri 24 saat sonra kaybolmadan önce bilgisayarınıza kaydeder. _(hesap başına)_ |
| Posts examined per check | 30 | Her kontrolde en yeni kaç gönderiye bakılacağı. Biri çok paylaşım yapmıyorsa 30 yeterlidir. |
| yt-dlp format | bv*+ba/b | Gelişmiş: indiricinin hangi video kalitesini seçeceği. Değiştirmeniz gerektiğini bilmiyorsanız olduğu gibi bırakın. |
| gallery-dl fallback for photo posts | On | İlk araç yapamadığında fotoğraf slayt gösterileri için ikinci bir indirme aracı kullanır. |
| Download timeout | 600 s | Tek bir indirme bundan uzun sürerse vazgeçer. |
| Download sub-folder | {handle} | İndirmelerin klasörlere nasıl ayrılacağı, örneğin her hesap için bir klasör. |
| Latest posts shown for an account | 12 posts | Bir hesabın Overview sayfasının başlangıçta kaç gönderi göstereceği. More aynı sayıyı yeniden ekler. Her hesabın kendi değeri olabilir. _(hesap başına)_ |
| Track post performance | On | Her yeni gönderinin görüntülenme ve beğenilerini zaman içinde kaydeder, böylece ne kadar hızlı büyüdüğünü görebilirsiniz. _(hesap başına)_ |
| Sample views and likes every | 3600 s | Görüntülenme ve beğenilerin ne sıklıkla not edileceği. Bunlar olağan gönderi kontrolü sırasında okunur. _(hesap başına)_ |
| Track each post for | 14 days | Bundan eski gönderilerden artık örnek alınmaz. |

## Notifications

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Alerts on | On | Off: açılır pencere ve telefon uyarısı yok. Her hesap ayrı ayrı kapatılabilir; etkinliği yine de kaydedilir. _(hesap başına)_ |
| Windows toasts | On | Bu bilgisayarda açılır bildirimleri gösterir. |
| Toast sound | On | Her açılır pencerede bir ses çalar. |
| Which sound | Windows default | Bir uyarının çaldığı ses. Her hesabın kendi sesi olabilir, böylece bakmadan kim olduğunu bilirsiniz. _(hesap başına)_ |
| My own sound file | auto | 'My own sound file' seçildiğinde çalınacak bir .wav dosyası. Her hesabın kendi dosyası olabilir. _(hesap başına)_ |
| ntfy push to phone | Off | Ücretsiz ntfy uygulamasıyla uyarıları telefonunuza gönderir. Kurmak için yukarıdaki QR kodunu tarayın. |
| ntfy server | https://ntfy.sh | Kullanılacak ntfy hizmeti. Kendi sunucunuzu çalıştırmıyorsanız ntfy.sh olarak bırakın. |
| ntfy topic | auto | Telefon uyarıları için özel kanal adınız. Bilen herkes onları okuyabilir, bu yüzden gizli tutun. |
| ntfy access token | auto | Yalnızca parola korumalı kendi ntfy sunucunuzu çalıştırıyorsanız gerekir. |
| Attach cover/avatar images | On | Telefon uyarılarına profil fotoğrafını ya da video kapağını ekler. |
| Discord alerts for a team | Off | Events altında işaretlenen uyarıları bir Discord kanalına gönderir. O kanaldaki herkes onları okuyabilir. |
| Discord webhook link | auto | Kanalın ayarlarından (Integrations, Webhooks) webhook bağlantısını yapıştırın. Gizli tutun: oraya herkesin yazı göndermesine izin verir. |
| Telegram alerts for a team | Off | Events altında işaretlenen uyarıları kendi botunuz aracılığıyla bir Telegram sohbetine gönderir. O sohbetteki herkes onları okuyabilir. |
| Telegram bot token | auto | BotFather'ın botunuz için verdiği token. Gizli tutun: botun adına herkesin mesaj göndermesine izin verir. |
| Telegram chat ID | auto | Botun yazdığı sohbetin ya da grubun numarası (bir grubunki - ile başlar) ya da herkese açık bir @kanaladı. |
| Do not disturb | Off | Her uyarıyı susturur. Her şey yine de Activity'ye kaydedilir. |
| Quiet hours | Off | Sessiz saatleri açar, örneğin geceleri. |
| Quiet from | 23:00 | Sessiz saatlerin başladığı zaman. |
| Quiet until | 07:30 | Sessiz saatlerin bittiği zaman. |
| During quiet hours | Deliver silently | Sessiz saatlerde ne olacağı: uyarılar sessizce gelir, tutulur ya da yalnızca canlı yayınlar geçer. |
| Toast 'Mute' button duration | 60 min | Açılır penceredeki Mute düğmesinin uyarıları ne kadar susturacağı. |

### Olay başına bildirimler

| Olay | Windows toast | Telefon (ntfy) | ntfy önceliği |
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

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Phone app | Off | Bir kodu tarayarak eşleştirdiğiniz telefonlara telefon boyutunda bir TT HostKit sunar. Yalnızca kendi Wi-Fi ağınızda; varsayılan olarak kapalıdır. |
| Let the phone make changes | On | On: eşleştirilmiş bir telefon duraklatabilir, kontrol edebilir, kayıt yapabilir ve hesap ekleyebilir. Off: yalnızca bakabilir. Hiçbir zaman silemez. |
| Port | 8787 | Telefon uygulamasının sunulduğu port. Windows, özel ağlarda buna izin vermeniz için bir kez sorabilir: evet deyin. |
| Pairing key | auto | Eşleştirme kodunun içindeki gizli anahtar. Wi-Fi ağınızdaki ona sahip herkes telefon uygulamasını açabilir, bu yüzden gizli tutun. |
| Show notes about viewers in the phone app | Off | On: izleyicilerle ilgili notlar, eşleştirilmiş herkese telefon uygulamasında gösterilir. Off: yalnızca bu bilgisayarda kalır. |
| View-only people may write notes | Off | On: yalnızca izleyebilenler izleyici notları ve devir notları da yazabilir. Başka hiçbir şeyi yine de değiştiremezler. |

## Capture

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Uygulamanın her penceresinde çalışır. Boş = kısayol yok. |
| Copy each screenshot to the clipboard | On | Bir sohbete ya da düzenleyiciye yapıştırmaya hazır. |
| Screenshots folder | auto | Boş = <data>/Screenshots. İçinde her hesap için bir klasör. |
| Record shortcut | Ctrl+Shift+R | Öndeki pencerenin kaydını başlatır ve durdurur. Boş = kısayol yok. |
| Record sound | On | Bilgisayarın çaldığı ses (canlı yayın ya da tekrar izleme, duyduğunuz haliyle) kayda girer. |
| Recording shape | As the window | Sabit bir şekil, pencereyi o çerçevenin içine sığdırır. |
| Save the last | 30 s | 'Save the last seconds' kısayolunun, çalışan kayıttan canlı yayının ne kadarını keseceği. |
| Save the last seconds shortcut | Ctrl+Shift+L | Boş = kısayol yok. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Paylaşım kartlarının ve hareketli kartların şekli. |
| Show the TikTok safe-zone guide | Off | Sunum modunda ve kart önizlemelerinde TikTok'un kendi düğmelerinin ve açıklamasının nerede durduğunu işaretler. Kaydedilmiş dosyada asla görünmez. |
| Presentation mode shortcut | Ctrl+Shift+P | Boş = kısayol yok. Esc her zaman sunum modundan çıkar. |
| Text size in presentation mode | 125 % | Büyük yazı telefonda daha iyi okunur. 100 % normal boyuttur. |
| Stamp captures with the brand | On | O yayıncının ekran görüntülerinin, panel resimlerinin ve kayıtlarının altına yayıncının fotoğrafı, kullanıcı adı ve sizin adınızla ince bir şerit ekler. _(hesap başına)_ |
| Brand colour | #7C6CFF | #RRGGBB biçiminde bir renk. Kartlarda ve damgada kullanılır. _(hesap başına)_ |
| Second brand colour | #22D3EE | #RRGGBB biçiminde bir renk. _(hesap başına)_ |
| Editor's credit | auto | Örneğin: Edit by @yourname. Kartlarda ve damgada küçük gösterilir. _(hesap başına)_ |
| Hashtags for captions | #tiktoklive #live | Hazırlanan her açıklamaya eklenir. _(hesap başına)_ |

## TikTok account

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Use my sign-in for checks | Off | Kontrollerin ve indirmelerin hesabınızın görebildiğini görmesini sağlar. Off en güvenlisidir: TikTok araçlarla kullanılan hesapları sınırlayabilir. |

## Network

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Proxy | auto | VPN'iniz tüm bilgisayarı kapsıyorsa boş bırakın. Yalnızca bir proxy uygulaması kullanıyorsanız doldurun. _(yeniden başlatma)_ |
| Browser impersonation | Chrome | Uygulamanın TikTok ile konuşurken hangi tarayıcıymış gibi davranacağı. En iyisi Chrome'dur. |
| Pause checks while offline | On | TikTok'a ulaşılamazsa (örneğin VPN kapalıysa) hataları biriktirmek yerine kontrolleri duraklatır. |
| Offline retry | 20 s | Çevrimdışıyken TikTok'a yeniden ulaşılıp ulaşılamadığının ne sıklıkla sınanacağı. |

## Storage

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Data folder | auto | Uygulamanın verileri için ana klasör. Standart Windows konumu için boş bırakın. _(yeniden başlatma)_ |
| Downloads folder | auto | Kaydedilen gönderilerin ve hikayelerin gittiği yer. Veri klasöründe kalmaları için boş bırakın. _(yeniden başlatma)_ |
| Recordings folder | auto | Kaydedilen canlı yayınların gittiği yer. Çok kayıt yapıyorsanız büyük bir sürücü seçin. _(yeniden başlatma)_ |
| Chat logs folder | auto | Kaydedilen canlı sohbetlerin gittiği yer. _(yeniden başlatma)_ |
| Keep logs for | 14 days | Eski kayıt dosyaları bu kadar gün sonra silinir. |
| Keep cache for | 30 days | Geçici dosyalar (resimler, önizlemeler) bu kadar gün sonra temizlenir. |
| Keep activity for | 365 days | Activity içindeki bundan eski girdiler kaldırılır. |
| Clean up automatically | Off | Aşağıdaki kuralları günde birkaç kez kendiliğinden uygular. Off: elle temizlik yapana kadar aşağıdakilerin hiçbiri kaldırılmaz. |
| Keep recordings for | 0 days | Bundan eski kayıtlar Geri Dönüşüm Kutusu'na gider. 0 onları sonsuza kadar tutar. |
| Most space for recordings | 0 GB | Kayıtlar bundan fazla yer kapladığında önce en eskiler gider. 0 sınır yok demektir. |
| Keep saved posts for | 0 days | Bundan eski kaydedilmiş gönderiler ve hikayeler Geri Dönüşüm Kutusu'na gider. 0 onları sonsuza kadar tutar. |
| Keep chat and gifts of lives for | 0 days | Daha eski canlı yayınlar sohbetlerini ve hediyelerini kaybeder, böylece Replay, Search ve Insights'tan çıkarlar. 0 onları sonsuza kadar tutar. |
| Keep clips for | 0 days | Bundan eski klipler ve öne çıkanlar videoları Geri Dönüşüm Kutusu'na gider. 0 onları sonsuza kadar tutar. |
| Keep exports for | 0 days | Bundan eski dışa aktarılmış dosyalar Geri Dönüşüm Kutusu'na gider. 0 onları sonsuza kadar tutar. |
| Keep screenshots and app recordings for | 0 days | Bundan eski ekran görüntüleri, uygulama kayıtları ve kartlar Geri Dönüşüm Kutusu'na gider. 0 onları sonsuza kadar tutar. |
| Keep follower history for | 0 days | Bundan eski takipçi grafiği noktaları kaldırılır. 0 tüm geçmişi tutar. |
| Keep post view samples for | 0 days | Bundan eski gönderi görüntülenme ölçümleri kaldırılır. 0 hepsini tutar. |
| Keep "no longer listed" followers for | 0 days | Bir takipçi listesinden çıkan kişiler bu kadar süre sonra unutulur. 0 onları sonsuza kadar tutar. |
| Keep remembered viewers for | 0 days | Bu kadar süredir bir canlı yayında görülmeyen izleyiciler unutulur. 0 onları sonsuza kadar tutar. |

## Updates

| Ayar | Varsayılan | Notlar |
|---|---|---|
| Check GitHub for app updates | On | TT HostKit'in daha yeni bir sürümünü günde bir kez kontrol eder. |
| Install app updates automatically | Off | Yeni sürümleri kendiliğinden kurar. Off: önce size sorulur. Bir kayıt sürerken asla güncellemez. |
| Include pre-releases | Off | Bitmemiş test sürümlerini de sunar. Kararlılık için kapalı bırakın. |
| Auto-update tools | On | İndirme araçlarını güncel tutar. TikTok sık değişir, bu yüzden bu, her şeyin çalışmasını sağlar. |
| Check every | 24 h | Güncellemelerin ne sıklıkla kontrol edileceği. |
| Update yt-dlp | On | Video indiriciyi güncel tutar. |
| Update gallery-dl | On | Fotoğraf indiriciyi güncel tutar. |
| Update TikTokLive | Within 7.x only | Canlı sohbet aracını güncel tutar. 'Within 7.x' özellikleri bozabilecek büyük değişikliklerden kaçınır. |
