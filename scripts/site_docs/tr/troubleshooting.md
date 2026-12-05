# Sorun giderme

## Buradan başlayın: sorunların çoğunu çözen üç kontrol

1. **Logs'a bakın.** About → **Open logs** (ya da Ctrl+Shift+G) neyin neden başarısız olduğunu sade sözlerle söyler. Dosyalar `<data folder>\Logs` içindedir.
2. **Kenar çubuğunun altına bakın.** Uygulamanın izlediğini, duraklatıldığını, çevrimdışı olduğunu ya da TikTok tarafından sınırlandığını söyler.
3. **Sürümü kontrol edin.** **About** onu gösterir ve güncelleme düğmesi oradadır. Birçok arıza en yeni sürümde zaten düzeltilmiştir.

Sorununuzu aşağıda nerede olduğuna göre bulun. Her satır ne gördüğünüzü, nedenini ve ne yapmanız gerektiğini söyler.

- [Kurulum ve başlatma](#installing-and-starting)
- [Dil](#language)
- [TikTok'a bağlanma](#connecting-to-tiktok)
- [Bilgisayardaki uyarılar](#alerts-on-the-pc)
- [Telefonunuzdaki uyarılar](#alerts-on-your-phone)
- [Telefon uygulaması](#the-phone-app)
- [Kayıt](#recording)
- [İzleme ve tekrar izleme](#watching-and-replay)
- [Kişiler, listeler ve sayılar](#people-lists-and-numbers)
- [Depolama](#storage)
- [Güncelleme](#updating)
- [Mac'te](#on-a-mac)
- [Ayarları sıfırlama](#reset-the-settings)
- [Sorun bildirme](#report-a-problem)

## Kurulum ve başlatma

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Mavi bir kutu: **Windows protected your PC** | Yükleyici ücretli bir sertifikayla imzalanmamış, bu yüzden Windows onu küçük bir geliştiricinin her yeni programı gibi uyarıyor | **More info**, sonra **Run anyway** düğmesine tıklayın. Dosyayı önce kontrol edebilirsiniz: [indirme sayfasındaki](https://tthostkit.github.io/download.html) "Check your download" bölümüne bakın. |
| PowerShell satırı her şeyi indirdi, sonra hiçbir şey kurulmadı | Kurulum satırının eski bir kopyası, Windows'un varsayılan betik ilkesine sahip bir bilgisayarda kurulumunu çalıştıramadı | Aynı satırı yeniden çalıştırın: artık kurulumu bu ilkenin izin verdiği biçimde başlatır ve bir adım başarısız olursa bunu açıkça söyler. |
| Kurulum dakikalardır takılmış gibi | İlk kurulum, uygulamanın üzerinde çalıştığı parçaları indirir | Bekleyin. İnternet gerekir ve genellikle birkaç dakika sürer. |
| Uygulama başlamıyor | Dosyaları ya da paketleri bozulmuş | Yükleyiciyi yeniden çalıştırın; uygulamayı onarır ve verilerinizi ve ayarlarınızı korur. Sonra `Logs\tthostkit.log` dosyasına bakın. |
| Masaüstü simgesi hiçbir şey yapmıyor ya da iki tane var | Masaüstünüz OneDrive ile bilgisayarlar arasında paylaşılıyor ve simge başka bir bilgisayarda yapılmış | **TT HostKit (this PC's name)** adlı simgeyi ya da Start menüsü girişini kullanın. 2.0.6 sürümünden itibaren yükleyici her bilgisayara kendi simgesini verir. |
| Uygulama açılıyor ama hesap ya da veri göstermiyor | Farklı bir veri klasörünü okuyor | Settings → Storage → **Data folder**: boş, varsayılan demektir. Verilerinizi tutan klasöre geri yönlendirin ve yeniden başlatın. |
| Kullandığım bir sayfa menüden kayboldu | **Show these areas** ile gizlendi | Settings → Essentials → **Show these areas**: yeniden açın. Hiçbir şey silinmedi. |
| Logs menüde yok | About içine taşındı | About → **Open logs** ya da Ctrl+Shift+G. |
| Ctrl+sayı eskisinden farklı bir sayfa açıyor | Sayılar menüyü izler ve menüye Recordings eklendi | Ctrl+1 ile Ctrl+9 sırasıyla Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 About'tur. |
| Pencere kapanıyor ama uygulama hâlâ çalışıyor | Bu, **Close button hides to tray** ayarıdır | Tepsi simgesine sağ tıklayın → **Quit**, ya da Settings → General içinde ayarı kapatın. |

## Dil

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Uygulama okuyamadığım bir dilde | Yanlışlıkla bir dil seçildi ya da uygulama bilgisayarın dilini aldı | Tepsi simgesine sağ tıklayın → küre simgeli ve "· Language" ile biten girdi → listenin başındaki **English**. Ya da Settings → General sayfasını açın: ilk ayarın yanındaki **English** düğmesi her zaman İngilizce yazılır. Uygulama hemen değişir. |
| Harfler boş kutular olarak görünüyor | Bilgisayarda o yazı sistemi için yazı tipi yok. Windows 11'de uygulamanın her dili için bir tane vardır; eski bir Windows'ta olmayabilir | Yukarıdaki satırdaki gibi İngilizceye dönün. Dili Windows Settings → Time & language içinden eklemek yazı tiplerini kurabilir; sonra yeniden seçin. Lütfen dili ve Windows sürümünüzü belirterek [bildirin](#report-a-problem). |
| Bazı metinler hâlâ İngilizce | Sohbet, adlar ve hediye adları TikTok'un gönderdiği gibi gösterilir; birkaç sistem düğmesi (Yes, No, Cancel) ve yazılan anahtar sözcükler İngilizce kalır; yardım ve web sitesi yalnızca İngilizcedir | Beklenen durum. Uygulamanın İngilizce kalan tam bir cümlesi eksik bir çeviridir: [bildirin](#report-a-problem). [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) sorusuna bakın. |
| Bir çeviri yanlış ya da tuhaf okunuyor | Çeviriler makineyle yapıldı ve henüz anadili konuşanlarca okunmadı | [Bildirin](#report-a-problem) ya da kendiniz düzeltin: [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) sorusuna bakın. |
| Dili değiştirdikten sonra bir pencere eski dilde kaldı | Kendi başına açık olan bir pencere (bir tekrar izleme, co-pilot, canlı izleyici) metnini korur | O pencereyi kapatıp yeniden açın. |
| Activity'deki eski bir uyarı başka bir dilde | Uyarılar yapıldıkları dilde saklanır | Beklenen durum. Yeni uyarılar yeni dili kullanır. |
| Telefon uygulaması bilgisayardan farklı bir dilde | O telefonda bir dil seçildi | Telefonda: More → Language → **Same as the PC**. |
| Bir ayar yazdığım sözcüğü yok sayıyor | Bir ayar yazılacak anahtar sözcükleri listeliyorsa yalnızca gösterilen İngilizce sözcükleri anlar | Ayarın tek satırlık yardımında gösterilen İngilizce sözcüğü yazın. |

## TikTok'a bağlanma

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Kenar çubuğu **Offline - TikTok unreachable** diyor | VPN kapalı ya da TikTok ağınızda engellenmiş | VPN'i bağlayın ya da Settings → Network içinde bir proxy ayarlayın. Kontroller kendiliğinden sürer. |
| Bir hesap **Issue** gösteriyor | Yanlış kullanıcı adı, hesap silinmiş ya da yasaklanmış, ya da geçici bir engel | Son sorunu okumak için hesabı açın, sonra **Check now** düğmesine basın. Kullanıcı adı değiştiyse hesabı yeni adıyla yeniden ekleyin. |
| Her hesap profil ya da gönderi kontrolünde başarısız oluyor | TikTok web sitesini değiştirdi | About → **Update download tools**, sonra yeniden başlatın. Sürerse [bildirin](#report-a-problem). |
| Kenar çubuğu ya da bir hesap **TikTok is limiting checks** diyor | TikTok şimdilik veri vermeden yanıt veriyor, genellikle bağlantınızdan çok sayıda istek gelmesinden sonra | Yapılacak bir şey yok: o kontroller 15 dakika, sonra daha uzun dinlenir ve kendiliğinden sürer. Dinlenme, uygulamayı yeniden başlatırsanız hatırlanır, bu yüzden yeniden başlatmak onu kısaltmaz. Canlı yayınlar, sohbet ve kayıt genellikle çalışmaya devam eder. Sürekli oluyorsa Settings → Monitoring içinde aralıkları artırın. |
| Çok fazla istek ya da bot kontrol sayfaları | Aralıklar hesap sayısı için çok kısa | Settings → Monitoring içinde aralıkları artırın. |
| **Add account** "Not a username" diyor | Yalnızca @kullanıcıadları ve tiktok.com/@ad bağlantıları kabul edilir | Kullanıcı adını (harfler, rakamlar, _ ve ., 2 ile 24 karakter) ya da profil bağlantısını yapıştırın. Tek bir videonun bağlantısı ya da bir paylaşım bağlantısı olmaz. |
| Bir hesap **is private now** diyor | Sahibi onu gizli yaptı | Gizliyken hiçbir şey okunamaz. Uygulama sessizce kontrol etmeyi sürdürür ve yeniden herkese açık olursa devam eder. |

## Bilgisayardaki uyarılar

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Hiç açılır pencere yok | Windows Do Not Disturb ya da Focus açık, ya da bu uygulama için açılır pencereler kapalı | Windows Settings → System → Notifications → **TT HostKit**: On. Uygulamada Settings → Notifications'ı ve kenar çubuğunun altındaki **Quiet** düğmesinin açık olmadığını kontrol edin. |
| Bir hesap için açılır pencere yok | O hesabın uyarıları kapalı | Hesabı açın → ayarları → **Alerts on**. |
| Açılır pencereler geliyor ama ses çıkmıyor | **Toast sound** kapalı ya da ses hiçbiri olarak ayarlanmış | Settings → Notifications → **Toast sound** ve **Which sound**. |
| Kendi ses dosyam çalmıyor | Dosya taşınmış ya da .wav değil | Settings → Notifications → **My own sound file** içinde yeniden seçin. Eksik bir dosya Windows sesine döner. |
| Geceleri hiçbir şey gelmiyor | Quiet hours | Settings → Notifications → **Quiet**. |
| Sesli uyarılar bir şey söylemiyor | Co-pilot kapalı, sesli uyarılar kapalı ya da susturulmuş ya da bilgisayarda yüklü ses yok | Sesli uyarılar yalnızca co-pilot o canlı yayın için açıkken çalışır. Co-pilot'taki hoparlör düğmesine tıklayın. Yüklü ses yoksa sesleri seçin ya da Windows'un konuşma ayarlarından bir ses ekleyin. |
| Discord ya da Telegram'a hiçbir şey gelmiyor | Kanal kapalı, bağlantı ya da token yanlış ya da o uyarı işaretli değil | Settings → Notifications → **Alerts for a team** → **Send a test message**. Sonra Advanced altında, Events tablosunun Discord ya da Telegram sütununda uyarıyı işaretleyin. Do not disturb, quiet hours ve bir hesabın "Alerts on" ayarı bunları da tutar. |

## Telefonunuzdaki uyarılar

Kurulumuyla birlikte tam kılavuz [Telefonunuzda TT HostKit](phone.md#part-1-phone-alerts) sayfasındadır.

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Test hiç gelmiyor | Telefon bu kanala abone değil | Settings → Notifications: kodu ntfy uygulamasında yeniden tarayın, **ntfy push to phone** ayarını açın, **Send test to phone** düğmesine basın. |
| Test geliyor, gerçek uyarılar gelmiyor | O olayın telefon anahtarı kapalı | Settings → Notifications: istediğiniz olaylar için telefon sütununu açın. |
| Android'de uyarılar geç geliyor | Telefon pil tasarrufu için ntfy'yi uykuya alıyor | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| **New topic** sonrası uyarılar durdu | Telefon hâlâ eski kanalı dinliyor | Yeni kodu tarayın. |

## Telefon uygulaması

Eşleştirmeyle birlikte tam kılavuz [Telefonunuzda TT HostKit](phone.md#part-2-the-phone-app) sayfasındadır.

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Sayfa telefonda hiç yüklenmiyor | Farklı ağlar, güvenlik duvarı ya da bir VPN | Bilgisayarla aynı Wi-Fi (mobil veri değil, misafir ağı değil). Windows Firewall'da **Python**'a **Private** ağlarda izin verin. Bilgisayar bir VPN kullanıyorsa onun "allow local network access" ayarını açın. |
| **Pair this phone** çıkıyor | Bu telefonda anahtar yok ya da anahtar değiştirildi | Settings → Phone app içindeki kodu tarayın. |
| Dün çalışıyordu, bugün çalışmıyor | Bilgisayar uykuda, uygulama kapalı ya da bilgisayarın adresi değişti | Bilgisayarı uyandırın, uygulamayı açın, kodu yeniden tarayın. |
| Settings **could not start on this port** diyor | Başka bir program portu kullanıyor | Settings → Phone app → **Port**: 8788 deneyin. |
| Bir yardımcı **View only** görüyor ve düğme yok | Yalnızca izleme erişimiyle eklendi | Settings → Phone app → People who can connect → adının yanında **Full access**. |
| İzleyici notları telefonda görünmüyor | Siz paylaşana kadar bilgisayarda kalırlar | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Eşleşmiş herkes bundan sonra onları okuyabilir. |
| **Send to phone** "Not ready to send" diyor | Telefon uygulaması kapalı ya da çalışmıyor | Settings → Phone app: açın ve telefonu bir kez eşleştirin. |
| Bir kayıt telefonda oynamıyor | MP4 değil ya da telefon onu çözemiyor | Gelecekteki kayıtlar için Settings → Live → **Recording format** → MP4. Bunu bilgisayarda oynatın. |

## Kayıt

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Kayıt başlamıyor | ffmpeg eksik | PowerShell'de `winget install Gyan.FFmpeg` çalıştırın ya da yolunu Settings → Live içinde ayarlayın. Mac'te: `brew install ffmpeg`. |
| Kayıt Microsoft Store kopyasında başlamıyor | Store kopyası ffmpeg'i kendisi hiç kurmaz | PowerShell'de bir kez `winget install Gyan.FFmpeg` çalıştırın, sonra uygulamayı yeniden başlatın. |
| Canlı yayınlar kendiliğinden kaydedilmiyor | Auto-record kapalı | Settings → Live → **Auto-record lives**, ya da o hesabın ayarlarında tek bir hesap için açın. Recordings → **Status and missed lives**, hangi hesapların kaydedildiğini ve diğerlerinin neden kaydedilmediğini söyler. |
| Bir canlı yayının kaydedilip kaydedilmediğini bilmiyorum | Uygulama bir liste tutar | Recordings → **Status and missed lives**, kaydedilmeyen ya da yalnızca kısmen kaydedilen her canlı yayını nedeniyle birlikte ve uygulamanın bakamadığı zamanları listeler. |
| "May have been missed" listeleniyor ama kimse canlı değildi | Uygulama yalnızca yirmi dakika ya da daha uzun süre bakamadığını bilir | Yapılacak bir şey yok. Size uygulamanın ne zaman izlemediğini söyler, bir canlı yayının olduğunu değil. |
| Bir kayıt birkaç saat sonra duruyor | En uzun kayıt süresine ulaşıldı | Settings → Live → **Maximum recording length**. Hesap başına ayarlanabilir. |
| Eski kayıtlar kayboluyor | **Recordings to keep per account** ayarlanmış ya da bir temizlik kuralı onları kaldırıyor | Settings → Live: 0 hepsini tutar. About → Manage data temizlik kurallarını gösterir. Recordings sayfasında bir kaydı **Keep for ever** olarak işaretleyin, hiçbir şey onu kaldırmaz. |
| **Clip with captions…** yok ya da ffmpeg yapamıyor diyor | Canlı yayının kaydı yok ya da bu ffmpeg'de altyazı süzgeci yok | Klipler o bölümün kaydını gerektirir. Tam ffmpeg'i kurun: `winget install Gyan.FFmpeg`. |
| Kayıtlar çok büyük | TikTok'un gönderdiği haliyle tutuluyorlar | Settings → Live → **Make recordings smaller**. Uygulama her birini canlı yayından sonra küçültür. |
| Bir canlı yayın kaydedilmedi ve Logs eski bir sürümden bir hata gösteriyor | Kurulu kopya güncel değil | About → güncelleyin ya da en yeni yükleyiciyi çalıştırın. |

## İzleme ve tekrar izleme

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| İzleyici **Can't play this stream** gösteriyor | Yayın adresinin süresi doldu ya da canlı yayın bitti | İzleyiciyi kapatıp yeniden açın. |
| Tekrar izlemede sohbet var ama video yok | O canlı yayın ya da bir bölümü kaydedilmedi | Videoyu ileride saklamak için auto-record'u açın. Sohbet, hediyeler ve sayılar uygulamanın katıldığı her canlı yayın için kaydedilir (Settings → Live → **Auto-connect to live chat**). |
| Bir konuk **Guest #123456** olarak gösteriliyor | TikTok konukları yalnızca sayı olarak verir | Ad, konuk sohbet ettiğinde, beğendiğinde ya da sıralamaya girdiğinde dolar ve o andan sonra her canlı yayında görünür. |
| Savaş çubuğu ad yerine **Host 1234** gösteriyor | Uygulama savaşın ortasında katıldı; TikTok yayıncıların adlarını bir savaş başladığında verir | Adlar bir sonraki savaş başladığında görünür ve o canlı yayın için hatırlanır. |
| Eski bir canlı yayının tekrar izlemesinde savaş ya da oyun puanı yok | Puanlar 1.4.0 (savaşlar) ve 1.5.0 (çok konuklu puanlar) sürümlerinden önce kaydedilmiyordu | O zamandan beri kaydedilen canlı yayınlarda vardır. |
| Browse ilk açıldığında pencere titriyor | Eski bir sürüm | Güncelleyin: bu 2.0.3'te düzeltildi. |

## Kişiler, listeler ve sayılar

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Takipçi listesi profildeki sayıdan kısa | TikTok büyük bir listenin yalnızca bir kısmını verir, yaklaşık 10.000 kişi | Beklenen durum. Uygulama kendisine verilen herkesi tutar ve listenin neredeyse tamamı gelmedikçe kimseyi gitmiş olarak işaretlemez. |
| Bir liste 100 satırda duruyor | Uzun listeler 100'er 100'er yüklenir | Listenin altındaki **Show more** düğmesine basın. |
| Para rakamları yanlış görünüyor | Bir elmasın değeri sizin ayarlayabileceğiniz bir tahmindir | Settings → Insights & clips → **Value of one diamond** ve **Currency symbol**. Her hesabın kendi değeri olabilir. |
| Bir analiz görünümü gösterecek bir şey yok diyor | Seçilen dönemde canlı yayın yok | Analytics'in üstünde daha uzun bir dönem seçin. |
| Analytics düğmeleri ya da sekmeleri yok | Pencere dar | Her satırın sonundaki **More**, **More views** ya da **More lenses** altındadırlar. |
| Bir TikTok Studio dosyası yanlış sayıları içe aktarıyor | Uygulama bir sütunu yanlış tahmin etti; TikTok'un sütun adları değişir | **Remove imported numbers…**, yeniden içe aktarın ve önizlemede her sütunu kendiniz ayarlayın. |
| Bir panel ince bir çizgiye sıkışmış | Eski bir kaydedilmiş ayırıcı | Paneller arasındaki boşluğu sürükleyin. 2.2.0'dan itibaren sıkışmış bir panel artık hatırlanmaz. |

## Depolama

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Disk doluyor | Kayıtlar birikir | About → **Manage data**: belirli bir günden eski kayıtları kaldırın ya da toplam boyutlarına bir üst sınır koyun. Ayrıca **Make recordings smaller** ve **Recordings to keep per account** ayarlarına bakın. |
| Bir hesabı kaldırdım ama dosyaları duruyor | Hesap kaldırılırken **Also remove its library** kutusu işaretsiz bırakıldı | Dosyalar veri klasöründe Recordings, Downloads ve ChatLogs altında, hesabın adını taşıyan bir klasördedir. O klasörleri silin ya da hesabı yeniden ekleyin ve kutu işaretliyken kaldırın. |
| Bir ileti **database was restored from a backup** diyor | Listeleri (hesaplar, canlı yayınlar, etkinlik) tutan dosya, örneğin bir elektrik kesintisi ya da dolu bir disk yüzünden bozuldu | Yapılacak bir şey yok. En yeni günlük kopya yerine konuldu ve bozulan dosya yanında saklandı. Kayıtlar ve sohbet dosyaları ayrıdır ve etkilenmez; o günün kopyasından sonra listelenen her şey listelerde eksiktir. |
| Veritabanının daha eski bir kopyasını istiyorum | Uygulama bir hafta boyunca günde bir kopya tutar | Uygulamayı kapatın. Veri klasöründe `Backups`, her gün için adında tarih olan bir dosya tutar (`tthostkit-<date>.sqlite3`; 2.2'den önce yapılmış bir kopya eski bir adla başlar ve aynı şekilde çalışır). İstediğinizi veri klasöründeki `tthostkit.sqlite3` üzerine kopyalayın, sonra uygulamayı başlatın. |
| `Backups` içinde benim yapmadığım, `-wal` ve `-shm` ile biten bir çift dosya var | Boş bir veri klasörü görürken başlatılan uygulamanın başka bir kopyası, yan dosyalarını veritabanınızın yanında bıraktı | Yapılacak bir şey yok. 2.2.1 sürümünden itibaren uygulama bu tür yan dosyaları `Backups` içine taşır ve veritabanınızı onlarsız açar, çünkü ikisini birlikte açmak veritabanını boşaltabilirdi. Hiçbir şey silinmez ve veritabanınızın kendi yan dosyalarına dokunulmaz. |
| Veritabanı eski adlar yerine `tthostkit.sqlite3`, günlük `tthostkit.log` diye adlandırılmış | 2.2 sürümü onları yeniden adlandırdı | Uygulama eski dosyaları güncellemeden sonraki ilk başlangıcında yeniden adlandırır. O sırada bir dosya kullanımdaysa bir sonraki başlangıçta yeniden dener; bu arada hiçbir şey kaybolmaz. |
| Her şeyin başka bir sürücüde olmasını istiyorum | Veri klasörü taşınabilir | Uygulamayı kapatın, klasörü taşıyın, sonra Settings → Storage → **Data folder** ayarını yeni yerine getirin. |
| Her şeyin başka bir bilgisayarda olmasını istiyorum | Bunun için bir araç var | Settings → Storage → **Move to another PC**. Bir kez kopyalar ve diğer bilgisayardaki listelerin yerine geçer; birleştirmez. |
| Başka bir bilgisayardan dosya içe aktardıktan sonra eski listeler gitti | İçe aktarma hesapların, canlı yayınların, gönderilerin, etkinliğin ve kişilerin yerine geçer | Önceki veritabanı, veri klasörünün `Backups` içinde, adında "replaced" yazarak durur. Geri dönmek için uygulamayı kapatın ve onu `tthostkit.sqlite3` üzerine kopyalayın. Kayıtlara ve sohbet dosyalarına dokunulmadı. |

## Güncelleme

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Güncelleme düğmesi başarısız oluyor | İndirme kesildi ya da sağlama toplamıyla eşleşmedi, ya da bir paket kurulamadı | Hiçbir şey kaybolmaz: başarısız bir güncelleme eski sürümü geri koyar. Yeniden deneyin ya da en yeni yükleyiciyi çalıştırın. |
| "This release is not signed with the project's key; nothing was installed" | Uygulama her güncellemenin imzasını kontrol eder ve bunda imza yok ya da yanlış bir imza var | Hiçbir şey kurulmadı ve hiçbir şey kaybolmadı. Daha sonra yeniden deneyin. Sürerse o sürümü elle kurmayın: [bildirin](#report-a-problem). |
| Uygulama güncellemeden sonra eski sürüme döndü | Yeni sürüm bu bilgisayarda başlayamadı, bu yüzden uygulama güncellemeyi geri aldı | O sürümü bir hafta boyunca kendiliğinden yeniden kurmaz. Nedeni için Logs'a bakın ve [bildirin](#report-a-problem); About sayfasındaki **Install and restart** siz seçtiğinizde yeniden dener. |
| Uygulama hâlâ eski sürümü gösteriyor | Yeniden başlatılmadı | Tepsi simgesine sağ tıklayın → **Quit**, sonra uygulamayı yeniden açın. |

## Mac'te

Mac sürümü henüz gerçek bir Mac'te denenmemiş bir betadır. [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac) sorusuna bakın.

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| "No Mac download for this chip yet" | O sürümde Mac dosyaları yok | En yeni sürümü kullanın; Mac dosyaları 2.0.6'dan itibaren dahildir. |
| Uygulama bir Apple-silicon Mac'te açılmıyor | Derleme Intel içindir ve Rosetta gerektirir | Terminal'de: `softwareupdate --install-rosetta` |
| Kayıt başlamıyor | ffmpeg kurulu değil | Terminal'de: `brew install ffmpeg` (Homebrew brew.sh adresindedir). |
| Uygulamanın kaydı başarısız oluyor ya da görüntü siyah | Mac'in ekranı kaydetmesine izin verilmemiş | System Settings → Privacy & Security → Screen Recording → TT HostKit'e izin verin, sonra yeniden başlatın. |
| İndirilen bir .dmg engelleniyor | İmzalı değil | Bunun yerine Terminal satırıyla kurun. |
| Uygulama sunum modundan çıkarken kendiliğinden kapandı | 2.2.3'te düzeltildi | En yeni sürüme güncelleyin. Bu yalnızca otomatik Mac denetimlerinde görüldü. |

## Ayarları sıfırlama

Uygulamayı kapatın, `%APPDATA%\TTHostKit\settings.json` dosyasını yeniden adlandırın (Mac'te: `~/Library/Application Support/TTHostKit/settings.json`) ve uygulamayı yeniden başlatın. Hesaplarınız, kayıtlarınız ve geçmişiniz o dosyada değildir ve etkilenmez.

## Sorun bildirme

[Bir sorun açın](https://github.com/tthostkit/tthostkit/issues/new/choose) ve şunları ekleyin:

1. **About** içinden uygulama sürümü;
2. Windows ya da Mac ve sürümü;
3. ne yaptığınız, ne beklediğiniz ve bunun yerine ne olduğu;
4. `Logs\tthostkit.log` dosyasının son 50 satırı. Herkese açık olmasını istemediğiniz kullanıcı adlarını çıkarın.
