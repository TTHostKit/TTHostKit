# Kullanım kılavuzu

TT HostKit'in her sayfası, menünün en üstünden en altına. "Nasıl yaparım…?" türü görev odaklı yanıtlar için [SSS](faq.md) bölümüne bakın.

## İçindekiler

1. [Uygulamada gezinme](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [Canlı yardımcı pilot ve canlı yayın araçları](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Yakalama ve paylaşma](#capture-and-share)
12. [Settings](#settings)
13. [Telefon uygulaması](#the-phone-app)
14. [Ekiple çalışma](#working-with-a-team)
15. [About ve Logs](#about-and-logs)
16. [Veri yönetimi](#data-management)
17. [Tepsi simgesi](#tray-icon)
18. [Klavye kısayolları](#keyboard-shortcuts)
19. [TikTok'ta oturum açma (isteğe bağlı)](#signing-in-to-tiktok-optional)
20. [Sayıların neleri kapsayıp neleri kapsamadığı](#what-the-numbers-do-and-do-not-cover)
21. [Başkalarının verileri](#other-peoples-data)

## Uygulamada gezinme

### Menü

Soldaki menünün iki grubu vardır. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings ve About. Üstünde, **Jump to…** yazarak her şeyi bulur.

Kenar çubuğunun altındaki bir kart uygulamanın ne yaptığını (Watching, Someone is live, Recording, Paused, Offline ya da Do not disturb) ve kaç hesabın canlı olduğunu ve kaydedildiğini söyler. Altında dört düğme vardır:

| Düğme | Ne yapar |
|---|---|
| **Pause** / **Resume** | Tüm kontrolleri durdurur ve yeniden başlatır |
| **Capture** | Capture menüsünü açar: ekran görüntüsü, kayıt, sunum modu |
| **Quiet** | Rahatsız etmeyin: kontroller sürer, uyarılar durur |
| **Light** / **Dark** | Temayı değiştirir |

Kenar çubuğunun üstündeki iğne, onu açık tutar ya da simgelere küçülmesine izin verir; küçülmüşken üzerine geldiğinizde kayarak açılır.

Hiç kullanmadığınız bölümleri menüden çıkarabilirsiniz: bkz. [Show these areas](#show-these-areas).

**Menü solda ya da sağda.** Menünün üstünde iğnenin yanındaki düğme, menüyü diğer tarafa taşır. Aynı seçim Settings → General → **Sidebar side** altındadır: Left, Right ya da Follow the language (Arapça ve Urduca için sağ, diğer tüm diller için sol). Yeniden başlatmadan, hemen taşınır.

### Back and Forward

*2.3.1'de değişti (5 Aralık 2026): önceki sayfaların satırı kaldırıldı; son sayfalar için **Back**'e sağ tıklayın. Bir hesap seçiliyken çubuğun başı bunu belirtir ("Showing @… only") ve **Show all accounts** sunar. Back ve Forward çubuğu ayarı artık yalnızca Back ve Forward'ı gizler: hesap anahtarı her zaman kalır.*

Her sayfanın üstündeki bir çubuk nereden geldiğinizi gösterir: son birkaç sayfa, ardından açık olan sayfa kalın yazıyla. Önceki bir sayfaya tıklayarak doğrudan oraya dönersiniz. **Back** ve ileri oku sağ üsttedir. Her sayfa bıraktığınız gibi geri gelir: aynı hesap, aynı sekme ve sayfada aynı yer. **Alt+Left** ve **Alt+Right** ile farenin geri ve ileri yan düğmeleri aynı işi yapar (Browse içinde bu düğmeler web sayfasında geri ve ileri gider). Settings → General → **Back and Forward bar** çubuğu gizler; tuşlar ve fare düğmeleri yine çalışır.

### Tek hesap ya da hepsi

*5 Aralık 2026'da, 2.3.0'dan sonra değişti: Activity, Recordings, Search ve Analytics'in artık kendi hesap kutusu yok; tek seçim üstteki anahtardır. Anahtar All accounts dediği sürece Analytics, gösterdiği hesabın adını başlığının yanında verir.*

Her sayfanın üstünde, Back'in yanındaki **account switch**, uygulamanın kimin sayılarını gösterdiğini belirler: **All accounts** ya da tek bir hesap. Birini seçin, her sayfa onu izler: Dashboard'un kartları ve sayaçları, Activity, Recordings, Search, Live sayfasındaki liste ve Analytics. Bir hesap seçiliyken anahtar vurgulanır ve yanındaki **✕** tüm hesaplara döner. Activity, Recordings, Search ya da Analytics'teki hesap kutusundan bir hesap seçmek de anahtarı ayarlar. Accounts sayfası tüm listesini korur ve seçili hesabı gösterir. Uyarılar yine her hesap için gelir. Seçim, uygulama kapanırken hatırlanır.

### Her yerde işe yarayan dört alışkanlık

1. **Ok ve üç nokta.** Bir tabloda her satırın sonunda onu açan bir ok ve menüsünü açan üç nokta vardır. Çift tıklama ve Enter de açar. Tek tıklama yalnızca satırı seçer.
2. **Sağ tık.** Her hesabın, kişinin, geçmiş canlı yayının ve etkinlik kaydının, ona giden tüm yolları içeren bir menüsü vardır. Üç noktanın açtığı menüyle aynıdır.
3. **Ctrl+K.** "Jump to…" yazdıkça her hesabı, izleyiciyi, takipçiyi, sayfayı ya da eylemi bulur.
4. **Üzerine gelme.** Her düğmenin ve ayarın tek satırlık bir ipucu vardır.

![Her şeye atla](images/dark_jump.png)

### Listeler ve tablolar

Uzun listeler bir seferde 100 satır gösterir, altında **Show more** bulunur. Sayfalar küçük bir pencereye uyacak şekilde yeniden düzenlenir: düğme sıraları alt satıra geçer ve yan yana paneller üst üste dizilir.

**Kişilerin resmi** her tabloda adlarının yanındadır, kayıtlı resim yoksa baş harfleri görünür. Bir satırı bir türe ayıran sözcükler, örneğin "regular", "rising", "finished" ya da "above", küçük renkli etiketler olarak çizilir. Çizgi (–), uygulamanın elinde sayı olmadığı anlamına gelir, sıfır demek değildir.

**Her listeyi dışa aktarın.** Herhangi bir listeye ya da tabloya sağ tıklayın ve **Export this list (CSV)** ya da **Copy this list** seçin. Yalnızca görünen satırlar değil, listenin tamamı `Exports` klasörüne kaydedilir. Birçok listede ayrıca bir **Export** düğmesi vardır.

**Renk, bir sayının durumunu söyler.** Bir hükmü taşıyan rakam kendi renginde çizilir ve sözcük her zaman yanında kalır: olağan düzeyinizin üstü, artış ("+12%") ya da fırlayan bir gönderi için yeşil; olağan düzeyinizin altı ya da düşüş ("−8%") için kırmızı. Dashboard'daki ve Analytics'teki sayı kartlarının da renkli bir kenarı ve sayısı vardır: Dashboard'da bir hesap canlıyken ya da bir hesap kontrol edilemiyorken kırmızı, başka bir şey dikkatinizi gerektiriyorsa sarı, her şey yolundaysa ve kayıt yapıldıysa yeşil; Analytics'te önceki döneme göre değişime bağlı olarak yeşil ya da kırmızı.

**Yalnızca tam satırlar.** Bir tablonun ya da listenin üst veya alt kenarında bütün olarak sığmayan satır, sığana kadar çizilmez ve fare tekerleği bir satırın kenarında durur. Panelinden geniş bir tablo yana kayar ve metni kesilmiş bir hücrenin üzerine gelince metnin tamamı görünür.

**Sıralama ve boyut.** Tüm listeyi sıralamak için bir sütun başlığına tıklayın (tersine çevirmek için yeniden, geri almak için üçüncü kez). Bir sütunu boyutlandırmak için başlığın kenarını, iki paneli yeniden boyutlandırmak için aralarındaki boşluğu sürükleyin. Uygulama ayırıcıyı bıraktığınız yeri hatırlar.

**Details.** Bir satıra sağ tıklayın → **Details**, sayıların arkasında ne olduğunu gösterir: bir kişinin hediyeleri ve yorumları, bir hediyeyi kimin gönderdiği, bir öne çıkanda ne olduğu, bir savaşın nasıl geçtiği.

![Details: bir canlı yayında bir kişinin hediyeleri](images/dark_details.png)

### Sabitlenmiş hesaplar

Bir hesabı açıp **Pin** düğmesine basın ya da onu herhangi bir yerde sağ tıklayın → **Pin to the top of every list**. Sabitlenmiş hesap, uygulamadaki her hesap listesinde adının yanında küçük bir iğneyle en başta gelir. İstediğiniz kadar sabitleyin; aynı yerlerden **Unpin** yapın.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Ana ekranınız. Sizi karşılar ve sağ üstte **Customise**, **Add account** ve **Check all** bulunur.

*2.3.1'de değişti (5 Aralık 2026): **Needs attention**, ilgi gerektiren bir şey yokken **All good** der; **Live right now**, **Recorded** veya **New posts** öğesine tıklamak Live, Recordings veya Activity'yi açar. **Check all** artık sıradan bir düğmedir.*

**Dört sayaç** başta gelir: şu anda canlı olanlar, 7 günde kaydedilenler, 7 günde yeni gönderiler ve dikkatinizi gerektiren şeylerin sayısı. Bunların ne olduğunu okumak için **Needs attention** üzerine gelin.

Altında sayfa bir bölüm kümesidir. Bir bölüm yalnızca gösterecek bir şeyi olduğunda bulunur.

| Bölüm | Ne gösterir |
|---|---|
| **Live now** | Canlı olan herkes, her biri bir **Watch** düğmesiyle. Hesap menüsü için bir satıra sağ tıklayın. |
| **Recorded and missed** | Süre ve boyutlarıyla en yeni kayıtlar; sohbetiyle oynatmak için birine tıklayın. Altında, son 7 günde kaydedilmemiş her canlı yayın, nedeniyle birlikte. |
| **Last live against usual** | Her hesap için, en yeni biten canlı yayınının elmasları, zirve izleyicisi ve süresi; üstünde, altında ya da olağan olarak işaretli. O canlı yayını açmak için bir satıra tıklayın. |
| **This week** | Son 7 günde hediye alan hesaplar için elmaslar ve açtıysanız eline geçen para. |
| **Supporters to thank** | En yeni canlı yayınların en çok hediye verenleri. **Copy thank-you list** adları düz metin olarak kopyalar. |
| **Space left** | Verilerinizi tutan diskteki boş alan, kayıt durmadan önce bir uyarı ve bir **Manage data** düğmesi. |
| **Follower trend** | Bir hesap için 24 saat, 7 gün, 30 gün ya da tüm zamanlar üzerinden bir grafik. |
| **Recent activity** | Son olaylar. Anı yeniden oynatmak ya da hesabı açmak için birine sağ tıklayın; **View all** Activity'yi açar. |

"Olağan", o hesabın önceki on canlı yayınının ortanca değeridir. Bir canlı yayın, bunun %40 üstünde ya da altında olduğunda üstünde ya da altında sayılır; üçten az önceki canlı yayın varsa bölüm henüz yeterli veri olmadığını söyler.

**Customise** bölümleri gizler ve sıralarını değiştirir: gizlemek için birinin işaretini kaldırın, sürükleyin ya da **Move up** ve **Move down** kullanın. O penceredeki **Reset** her şeyi geri getirir. Telefon uygulamasının Home sayfası aynı bölümleri aynı sırada gösterir.

## Live
![Live](images/dark_live.png)

Tek sayfada iki iş: şu anda kimin yayında olduğunu izlemek ve geçmiş canlı yayınları yeniden oynatmak.

### Soldaki liste
İzlediğiniz her hesap. **Live now** önce gelir; ne kadar süredir yayında olduklarını, kaç kişinin izlediğini ve kayıt sırasında bir REC işaretini gösterir. **Offline** onu izler; her birinin en son ne zaman canlı olduğunu ve kaç canlı yayınının kayıtlı olduğunu gösterir. Sabitlenmiş hesaplar her grubun başında yer alır. Arama sağ üsttedir; menüsü için bir hesaba sağ tıklayın.

### Canlı yayın izleme
Canlı bir hesap seçin. Video solda oynar, sekmeler sağda durur. Dar bir pencerede sekmeler videonun altına geçer. Sekmelerin yeri azken adları kısalır, sonra yalnızca simgeleri görünür; adı için bir simgenin üzerine gelin.

| Sekme | Ne gösterir |
|---|---|
| Chat | Yorumlar, hediyeler, takipler ve katılımlar oldukları anda. Kişinin menüsü için bir ada tıklayın. |
| Gifts | Her hediye, en yenisi önce. |
| Top gifters | Uygulama bağlandığından beri hediye veren herkes: elmaslar, hediyeler ve pay. |
| Ranking | Odanın TikTok'un kendi sıralaması. TikTok güncel ilk birkaçını gönderir; uygulama sıraladığı herkesi tutar. |
| People | Odada görülen herkes ve her birinin ne yaptığı. Role göre süzün ya da ada göre arayın. |
| Guests | Ekranda yayıncıyla birlikte kim var. Adlar, TikTok ya da sohbet ortaya çıkardığında görünür. |
| Stats | Şu an izleyenler, zirve, toplam izleyici, canlı kalınan süre, yorumlar, hediyeler, elmaslar, hediye verenler, takipler ve beğeniler. |

![Battle bar: takım savaşı, bire bir, dört taraf ve biten bir savaş](images/battle_bars.png)

Videonun üstünde:

1. **Battle bar.** Bir savaşta: iki skor, dağılım, kalan süre ve her tarafın en çok destekçileri, ardından sonuç. Bir takım savaşında her takım bir taraftır, yayıncılarıyla adlandırılır ve altında her yayıncının kendi puanları görünür. Üç ya da daha fazla taraf, sıralı bir liste olarak görünür.
2. **Game board.** Çok konuklu bir canlı yayında: ekrandaki herkesin puanları, en iyisi önde, yayıncı işaretli.

Görüntüleyici başlığındaki denetimler: ses kapatma ve ses düzeyi, **Record**, bir anı işaretlemek için **Mark** (Ctrl+M), yardımcı pilot, Browse'da aç ve kapat.

Bir hesabın Live sayfasındaki **Before you go live**, kontrol listenizi ve haftalık planınızı açar. Bkz. [Before you go live](#before-you-go-live).

### Past lives
![Bir hesabın geçmiş canlı yayınları](images/dark_live_past.png)

Herhangi bir hesabı seçin ve **Past lives** seçeneğini belirleyin (çevrimdışı bir hesap için tek görünüm budur). Her kayıtlı canlı yayın; tarihi, süresi, zirve izleyicisi, elmasları, hediye verenleri, yorumları ve kaydın olup olmadığıyla bir satırdır. Sıralamak için bir başlığa tıklayın ve bir canlı yayını bulmak için kutuyu kullanın. Canlı yayını açmak için satırın sonundaki oka basın (ya da çift tıklayın ya da Enter), menüsü için üç noktaya basın.

![Bir geçmiş canlı yayının Stats sekmesi](images/dark_pastlive_stats.png)

Bir geçmiş canlı yayının dört sekmesi vardır:

1. **Replay.** Kayıt, geri kalan her şey onunla adım adım ilerleyerek. Aşağıya bakın.
2. **Stats.** Altı temel sayı, dakika dakika bir grafik, o canlı yayının savaşları ve oyunları ve öne çıkanlar.
3. **Gifts.** Tüm canlı yayın için en çok hediye verenler, en büyük hediyeler ve hediye türleri.
4. **People.** Görülen herkes, en aktif sohbet edenler, konuklar ve yeni takipçiler.

Replay'i o ana atlatmak için bu sekmelerde bir hediyeyi, konuğu, savaşı ya da öne çıkanı açın (ok ya da çift tıklama). **Report**, bu canlı yayın hakkında yayıncıya gönderilecek bir sayfa hazırlar: bkz. [A report of a live to send](#a-report-of-a-live-to-send).

### Replay
![Sohbetin adım adım ilerlediği Replay](images/dark_replay.png)

Replay, canlı yayın görüntüleyicisi gibi düzenlenmiştir; aynı yedi sekme aynı sıradadır. Her sekme canlı yayını oynatılan andaki haliyle gösterir; yani Top gifters, Ranking, Guests ve Stats kayıt oynarken değişir ve savaş çubuğu ile oyun panosu, açık olduklarında videonun üstünde görünür.

1. **Timeline.** Mor, kaydedilmiş bölümleri gösterir. Sarı işaretler en büyük hediyeler, mavi olanlar katılan konuklar, kırmızı bir savaşın başlamasını ya da bitmesini gösterir. Çubuğun altındaki bir anahtar her rengi sayısıyla adlandırır. Bir işaretin yakınına gelin; çubuğun üstünde bir başlık zamanı ve ne olduğunu söyler; oraya atlamak için tıklayın. Bir işarete tıklama, ondan üç saniye önce başlar, böylece olanı görürsünüz. O noktaya atlamak için başka bir yere tıklayın ya da sürükleyin.
2. **Chat tab.** Her şey, sohbet, hediyeler ya da takipler, konuklar ve savaşlar olarak süzün. Sözcüğe ya da kişiye göre arayın. Oraya atlamak için bir satıra tıklayın. **Follow the video**, listeyi şu anki anda tutar.
3. **Controls.** Oynat, 10 saniye geri ve ileri, 0.5× ile 4× arası hız, ses ve dosyayı aç.
4. **Several recordings** aynı canlı yayının kayıtları tek bir zaman çizelgesinde birleştirilir. Kayıt olmayan yerde sohbet ve hediyeler videosuz devam eder.
5. **Hiç kayıt yok mu?** Replay, sohbet ve hediyeleri kendi saatinde adım adım oynatır.

![Replay zaman çizelgesi: bir işaretin üstünde başlık ve çubuğun altında renk anahtarı](images/dark_replay_timeline.png)

![Oynatılan anda en çok hediye verenler](images/dark_replay_gifters.png)

**Whole live.** Son sekme, videoyla birlikte hareket etmeyen sekmedir. Canlı yayını baştan sona kapsar:

1. On sayı: canlı kalınan süre, zirve ve toplam izleyici, elmaslar ve tahmini değerleri, hediyeler, hediye verenler, yorumlar, yeni takipler ve beğeniler.
2. **What stands out**: en çok hediye veren ve payı, elmasların yarısını kaç az kişinin verdiği, en büyük hediye, en yoğun dakika ve savaşlar sırasında ne kadar verildiği.
3. **Top gifters, whole live**: hediye veren herkes, sıralı, payı, hediyeleri, en büyük hediyesi ve ilk hediyesiyle.
4. **How gifting was spread**: en iyi 1, 5 ve 10 hediye verenin payı, boyuta göre hediyeler ve ilk ve son on dakikada verilen pay.
5. **Biggest gifts**, **Gift types**, dakika dakika grafik, **Battles**, **Games on screen**, **Most active in chat** ve **Highlights**.

O anı oynatmak için bir satırı açın. Top gifters sekmesinde **Up to this moment** ile **Whole live** arasında geçiş yapın.

![Tüm canlı yayın, baştan sona](images/dark_replay_whole.png)

Replay çok yoğun canlı yayınlarda da hızlı kalır: 100.000'den fazla kayıtlı anı olan bir canlı yayın bir saniyenin altında açılır.

### A clip with captions
Bir replay'de **Clip with captions…**, kaydın bir bölümünü, en çok on dakika, dikey bir video (1080×1920) olarak keser; o bölümün sohbeti videoya gömülür ve hediyeler vurgulu satırlar olarak görünür. Konumu (üst, orta ya da alt; TikTok'un kendi düğmelerinden uzak tutulur), boyutu, her satırın arkasındaki koyu kutuyu ve aynı anda kaç satır görüneceğini seçin.

Yapmadıkları: altyazılar sohbettir, söylenenler değil. Uygulama konuşmayı metne çevirmez. Düğme yalnızca canlı yayın kaydedilmişse bulunur ve ffmpeg gerekir. Kaydın kendisi değişmez ve bir klip eski bir klibin yerini asla almaz. Klipler veri klasörünün altında `Clips/<account>` içine kaydedilir.

![Altyazılı klip yapın: bölüm, konum ve boyut](images/dark_clip_captions.png)

### A report of a live to send

Geçmiş bir canlı yayını açıp **Report** düğmesine basın; Analytics'te bu Host → Broadcasts → **Export** → **Report to send to the host…** yoludur. O canlı yayın hakkında tek bir sayfa alırsınız: ne zaman olduğu ve ne kadar sürdüğü, zirve ve ortalama izleyici, elmaslar ve tahmini değerleri (açıksa eline geçen para), yeni takipçiler ve yorumlar; kime teşekkür edileceği (en çok hediye verenler, ilk kez hediye verenler, geri dönen destekçiler); en büyük hediyeler, konuklar ve savaş sonuçları; neyin tekrarlanacağı; ve canlı yayının hesabın olağan düzeyiyle nasıl kıyaslandığı.

**Save HTML**, onu herhangi bir tarayıcıda, telefonda da açılan tek bir dosya olarak kaydeder. PDF yapmak için bir tarayıcıda açıp yazdırın. **Copy text**, aynı raporu bir sohbet uygulaması için düz metin olarak panoya koyar. **Summary card** özet resmini yapar. **Digest after every live** açıkken (Settings → Live helpers, varsayılan olarak açık), uygulamanın izlediği her canlı yayından sonra rapor Exports klasörüne kendiliğinden de kaydedilir ve "After the live" uyarısında onu açan bir **Report** düğmesi bulunur.

Rapor izleyicilerin adlarını ve ne verdiklerini içerir. Yalnızca bunu görmesi gereken kişilere gönderin. Uygulama onu kimseye göndermez: siz gönderirsiniz. Uygulamanın bağlıyken gördüklerinden yapılır; karşılaştırılacak veri çok azsa "not enough yet" der.

![Yayıncıya göndermeye hazır, tek bir canlı yayının raporu](images/dark_live_report.png)

## Browse
Chromium üzerine kurulu, uygulamanın içinde tam bir TikTok tarayıcısı. İzlenen hesaplarınız solda; profilini açmak için birine tıklayın, sonra profil, videolar ve canlı yayın arasında geçiş yapın. Sağdaki panelde oynatmak için bir videoya tıklayın; orada kaydedebilirsiniz de. Adres çubuğu her TikTok bağlantısını kabul eder.

## Accounts
![Accounts](images/dark_accounts.png)

Soldaki liste her hesabı takipçi eğilimi ve Live, Issue, Pending ya da Disabled etiketiyle gösterir. Sabitlenmiş hesaplar önce gelir. Menüsü için bir hesaba sağ tıklayın.

**Add account**, @kullanıcı adlarını ve TikTok profil bağlantılarını, bir ya da birçok tane, başka hiçbir şeyi almaz. Yapıştırdıkça kutu hangi hesapları ekleyeceğini ve hangi parçaların kullanıcı adı olmadığını söyler. Yalnızca herkese açık hesaplar izlenebilir ve hiçbir giriş kullanılmaz.

Seçili hesap için:

1. **Header:** ad, @kullanıcı adı, biyografi, takipçiler, takip edilenler, beğeniler ve gönderiler ve **Pin**.
*2.3.1'de değişti (5 Aralık 2026): düğmeler **Watch live** (yayın sürerken), **Check now**, **More** ve **Monitoring** anahtarıdır. **More**, **Browse their TikTok**, **Overrides…** ve **Stop watching and remove…** öğelerini içerir; anahtarın yanındaki çöp kutusu kaldırıldı.*

2. **Buttons:** **Check now**, **Watch live** (canlıyken), **Browse**, **Overrides**, **Monitoring** anahtarı ve çöp kutusu.
3. **Overview:** devir notu, takipçi geçmişi ve son gönderiler.
4. **Posts & stories:** kaydedilen her şey. Sağ tıklayınca Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab ve Copy link.
5. **Recordings:** bu hesabın kaydedilmiş canlı yayınları. Sohbeti ve hediyeleriyle yeniden oynatmak için birini açın. Tüm hesapların kayıtları birlikte [Recordings](#recordings) sayfasındadır.
6. **Chat logs:** bağlanılan her canlı yayının kaydedilmiş sohbeti. Silmek için seçip Delete tuşuna basın; Geri Dönüşüm Kutusu'na gider. Kaydı Keep for ever olarak işaretlenmiş bir canlı yayının sohbetine, aksini söylemedikçe dokunulmaz.
7. **Followers** ve **Following:** kayıtlı listeler, 100'er 100'er, arama, **Current** ve **No longer listed**, **Sync** ve **Export CSV** ile. Liste kendini pencereye göre boyutlandırır.

**Overrides**, bir hesaba kendi kontrol saatlerini, kaydını, indirmelerini ve uyarılarını verir.

**Devir notu**, "sırada kim varsa onun için" kısa bir nottur: ne planlandığı, nelere dikkat edileceği. Telefon uygulamasıyla eşleşmiş herkes okuyabilir. Bkz. [Working with a team](#working-with-a-team).

*2.3.1'de değişti (5 Aralık 2026): bir hesabı **More** → **Stop watching and remove…** ile kaldırın; gerisi aşağıdaki gibidir.*

**Bir hesabı kaldırmak** (çöp kutusu) önce sorar. Kutu hemen açılır ve hesabın dosyalarını arka planda sayar; sonra dosya sayısı ve boyutuyla **Also remove its library** seçeneğini sunar. İşaretlerseniz gönderileri, hikâyeleri, kayıtları, sohbet kayıtları, klipleri ve dışa aktarımları Geri Dönüşüm Kutusu'na gider. Keep for ever olarak işaretlenmiş kayıtları tutan bir klasör ve başka bir hesabın paylaştığı klasörler olduğu yerde kalır.

## Recordings

![Recordings: her hesabın her kaydı tek listede](images/dark_recordings.png)

Her hesabın her kaydı tek listede, en yenisi önce. Hesap adına ya da tarihe göre arayın (haftanın günü de olur) ya da üstten bir hesap seçin. Sütunlar hesap, tarih, süre, boyut, durum ve dosyadır.

| Şunu yapmak için | Nasıl |
|---|---|
| Sohbeti ve hediyeleriyle oynatmak | **Play**, ok, çift tıklama ya da Enter |
| Kendi video oynatıcınızda açmak | Üç nokta → **Open in your video player** |
| Dosyayı bulmak | **Show in folder** |
| Her temizlikten korumak | **Keep for ever** |
| Bir telefonda oynatmak ya da kaydetmek | Üç nokta → **Send to phone…** |
| Silmek | **Delete** ya da Del tuşu. Bir soru sorulduktan sonra Geri Dönüşüm Kutusu'na gider |

**Keep for ever.** Hiçbir temizlik, elle ya da otomatik, korunan bir kaydı, canlı yayınının sohbetini ve hediyelerini ya da ondan yapılmış bir resmi kaldırmaz. "Recordings to keep per account" da onu atlar. Korunan bir kaydı elle silmek önce adıyla sorar.

**Send to phone…** bir kod gösterir. Telefon uygulamasıyla eşleşmiş ve aynı Wi-Fi'deki bir telefonla tarayın: kayıt orada oynar ve telefonun tarayıcısı onu kaydedebilir. Kod hiçbir anahtar içermez, bu yüzden eşleşmemiş bir telefondan önce eşleşmesi istenir. Telefon uygulamasının açık olması gerekir (Settings → Phone app).

### Status and missed lives

Sayfanın ikinci sekmesi ve sekmelerin yanındaki şerit "kayıt çalışıyor mu?" sorusunu yanıtlar.

**Recording status**, tek cümleyle **Recording**, **Armed** (canlı yayınlar kendiliğinden kaydedilecek) ya da **Not armed** der ve kayıt sürücüsündeki boş alanı gösterir. **Accounts**, her hesabı kendiliğinden kaydedilen ya da kaydedilmeyen olarak, nedeniyle listeler. ffmpeg eksikliği ya da dolu bir disk gibi bir sorun, onu çözen bir düğmeyle gösterilir.

**Missed lives** üç türü listeler:

| Tür | Anlamı | Uyarı? |
|---|---|---|
| **Not recorded** | Bir canlı yayın oldu ve kayıt yapılmadı; örneğin disk doluydu, ffmpeg bulunamadı ya da uygulama katılamadı | Evet |
| **Recorded in part** | Kayıt geç başladı, yarıda kesildi ya da en uzun süresine ulaştı. Kayıt ne kadarının eksik olduğunu söyler | Evet |
| **May have been missed** | Uygulama yirmi dakika ya da daha uzun süre bakamadı: kapalıydı, bilgisayar uykudaydı, kontrol duraklatılmıştı ya da TikTok'a ulaşılamadı veya kontrolleri sınırlıyordu | Hayır, yalnızca listelenir |

Yapamadıkları: uygulama, çalışmadığı sırada birinin canlıya çıkıp çıkmadığını bilemez. "May have been missed", ne zaman bakmadığını söyler; bir canlı yayın olduğunu değil. Kaydı kapalı olan bir hesap, uyarısız, "Recording was off for this account" olarak listelenir.

![Kayıt durumu ve kaçırılan canlı yayınların listesi](images/dark_recordings_status.png)

## Activity
Uygulamanın fark ettiği her şeyin zaman çizelgesi. Türe (Live, Posts, Profile, Guests & audience, System), hesaba, döneme ya da metne göre süzün. Bir kaydı okuyla ya da çift tıklayarak açın. Üç nokta ya da sağ tık **Replay this moment of the live**, canlı yayının hediyelerini ve kişilerini, gönderiyi ya da dosyayı ve ilgili kişi ile hesap için alt menüleri verir.

## Analytics

Yayıncılar ve editörler için. Buradaki her şey uygulamanın bağlandığı canlı yayınlardan hesaplanır; bu yüzden kendi sayılarınızı almak için kendi hesabınızı izleyin. Sağ üstten hesabı seçin.

Sayfada her görünümün uyduğu tek bir çubuk vardır: **period**, **compare with the period before** olup olmayacağı, **a diamond is worth** değeri ve hesabın aylık **Goal** hedefi. Altında altı mercek vardır.

| Mercek | Görünümler |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (tek sayfalık rapor, PDF, yıl özeti), Hosts side by side, Rival, Income by month |
| **Explore** | Kayıtlı canlı yayınları istediğiniz gibi dilimleyin (bkz. [Explore](#explore-slice-and-dice)) |

Her görünüm tek bir soruyu yanıtlar ve aynı biçime sahiptir: bir iki cümlelik yanıt, ana sayılar, bir grafik, sonra tablolar. Tablolar diğerleri gibi sıralanır, dışa aktarılır ve Details açar.

![Analytics genel bakış](images/dark_analytics_overview.png)

**Summary.** Her mercek, sırasının ilk sekmesi olan **Summary** ile açılır: o merceğin iki üç ana yanıtı ve ana sayıları, bir grafik ve merceğin her görünümünün ne söylediğini gösteren bir liste. Bir yanıtın altındaki **See more** ya da bir görünümün yanındaki **Open**, o görünümü tam olarak gösterir. Özet arka planda hesaplanır; böylece sayfa hemen açılır ve çalışırken bunu söyler.

![Bir mercek özeti: ana yanıtlar, bir grafik ve merceğin her görünümü](images/dark_analytics_summary.png)

**Dar bir pencerede** çubuk ve sekmeler birer satırda kalır. Sığmayan bir denetim çubuğun sonundaki **More** içine taşınır; sığmayan sekmeler **More views** altında, mercekler **More lenses** altında bekler. Hiçbir şey kaldırılmaz.

**Period** tüm zamanlar, son 7, 30 ya da 90 gün, bu ay, geçen ay, bu yıl ya da herhangi iki tarih için **Custom dates…** olabilir.

**Host → Broadcasts**, canlı yayınlar listesidir: her kayıtlı canlı yayın için tarihi, süresi, zirve izleyicisi, elmasları, hediye verenleri, yorumları ve kaydın olup olmadığıyla bir satır. Altında raporunu görmek için bir satıra tıklayın; canlı yayını replay'iyle açmak için satırın sonundaki oka basın (ya da çift tıklayın ya da Enter), menüsü için üç noktaya basın. Uygulamanın geçmiş canlı yayınları listelediği her yerde aynı liste kullanılır.

**Gifters → Over time**, dönem boyunca hediye vermedir; günlere, haftalara ya da aylara bölünür (sizin için seçilir ya da **Steps** ile siz seçin): her adımın elmasları, değeri, hediyeleri, hediye verenleri ve en çok hediye vereni, sonra dönem boyunca kimin verdiği. Her hesabı toplamak için **This account** seçeneğini **All accounts together** olarak değiştirin. Aşağıda, eklediğiniz her hesap yan yana, adım adım ve toplamda, her biri kendi elmas değerinde gösterilir.

![Zaman içinde hediye verme](images/dark_analytics_giving.png)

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

Görünümlerden bazıları ve her birinin yanıtladığı soru:

| Görünüm | Neyi yanıtlar |
|---|---|
| Host → Broadcasts | Tek bir canlı yayın nasıl geçti? Rapor, öne çıkanlar, klipler, Replay, öne çıkanlar videosu ve dışa aktarımlar. |
| Host → Scorecard | Canlı yayınlarım genel olarak nasıl gidiyor? Çıkarımlar, değişimiyle sekiz ana sayı, canlı yayın canlı yayın bir grafik, tablodaki her canlı yayın, izleyici sadakati ve savaş sicili. |
| Host → Best times | Canlı yayınlarım ne zaman en iyi gidiyor? Hafta-saat ısı haritası. |
| Gifters → Gifters | Kim veriyor ve bu nasıl değişiyor? Her hediye veren, segmenti ve eğilimiyle; yükselenler, uzaklaşanlar, yeni hediye verenler ve geri gelenler. |
| Gifters → Gifts | Ne alıyorum? Toplamlar ve değer, hediye türleri, boyutlar, zamanlama, seriler ve segmentler. |
| Gifters → Supporters | Kim geliyor? Hediye veren ya da sohbet eden herkes, notlar ve **Gone quiet** ile. |
| Audience → Followers | Hangi canlı yayın ya da gönderi takipçi getirdi ve hangisinin ardından kayıp geldi? |
| Audience → Guests | Her konuk ekrandayken ne oldu? Hangi yayıncılar bir izleyici kitlesini paylaşıyor? |
| Reports → Rival | İzlediğim bir başka yayıncıyla nasıl kıyaslanıyorum? |

![Scorecard](images/dark_scorecard.png)

![Hediye verenler panosu](images/dark_gifters.png)

### Posts: scoreboard, growth and best time

**Posts** merceği, gönderi kontrollerinin zaten kaydettiği verilerden yapılır: her yeni gönderinin herkese açık görüntülenme ve beğeni sayıları, ilk 14 günü boyunca yaklaşık saatte bir not edilir (Settings → Posts → Performance). Fazladan hiçbir şey çekilmez ve hikâyeler sayılmaz.

| Görünüm | Ne gösterir |
|---|---|
| **Scoreboard** | Her gönderi, görüntülenmeleri, beğenileri ve beğeni oranıyla, ve 1 saat, 24 saat ve 7 gün sonraki görüntülenmeleri. Üçünün her biri **above**, **below** ya da **usual** olarak işaretlenir. |
| **Growth** | Her gönderinin **still growing** mi yoksa **finished** mi olduğu, biten bir gönderinin ne zaman düzleştiği, yeni bir gönderinin şu anda olağan düzeyinize göre nasıl gittiği ve en yeni gönderiler için paylaşımdan beri görüntülenme eğrisi. |
| **Best time to post** | Paylaşımın haftanın günü ve saati, 24 saatteki görüntülenmelere karşı. |

**Yorumlar, paylaşımlar ve etkileşim.** Aynı okumalar artık her gönderinin yorumlarını ve paylaşımlarını da not eder; bunlar gönderi kontrolünün zaten çektiği listeden alınır. Scoreboard bunları tablonun sonundaki üç sütunda gösterir: **Comments**, **Shares** ve **Engagement** (beğeniler, yorumlar ve paylaşımların toplamı görüntülenmeye bölünür, 100 görüntülenmeden itibaren); üstünde her biri için bir kart bulunur. Yalnızca bu sürümden önce okunmuş bir gönderi için hiçbir zaman 0 değil, – görünür.

![Posts scoreboard: her gönderi hesabın olağan düzeyine karşı](images/dark_analytics_scoreboard.png)

Nasıl okunur:

1. **Your usual**, hesabın en yeni 20 diğer gönderisinin aynı yaştaki ortanca değeridir. Bir gönderi yalnızca o yaşta okuması olan en az 5 başka gönderi varsa above ya da below olarak adlandırılır; o zamana kadar yalnızca sayıyı gösterir. Above, olağanın en az 1,25 katı; below, en çok 0,8 katıdır.
2. **Çizgi (–) bilinmiyor demektir.** Okumalar yaklaşık bir saat arayla yapılır; bu yüzden "24 saat sonraki görüntülenmeler" iki taraftaki okumalar arasında hesaplanır. Yakın bir okuma olmadığında, hesabı eklediğinizde zaten eski olan bir gönderi ya da uygulama kapalıyken paylaşılan bir gönderi için olduğu gibi, uygulama – gösterir ve tahmin etmez.
3. **Finished**, son 24 saatlik okumaların gönderinin görüntülenmelerine %2'den azını eklediği anlamına gelir. 24 saatten az okumayla bir gönderi **too new to say** olur.
4. **Best day and best hour** yalnızca en az iki gün (ya da saat) 3'er gönderiye sahipse adlandırılır; aksi halde görünüm "not enough posts yet" der. Gün ve saat bilgisayarınızın saatidir. Gönderilerinizin ne zaman iyi gittiğini gösterir, nedenini değil.
5. **Like rate**, beğenilerin görüntülenmelere bölümüdür, 100 görüntülenmeden itibaren gösterilir.

Üç sayı (olağan için 5 gönderi, bir gün ya da saat için 3 gönderi ve aşağıdaki katsayı) Settings → Goals & reports → Analytics içindedir.

**Bir gönderi fırlıyor.** 1 saat ile 3 gün arasındaki bir gönderi en az 100 görüntülenmeye ve gönderilerinizin aynı yaşta olağan olarak aldığı görüntülenmenin en az 3 katına ulaştığında, uygulama size o gönderi için bir kez, bilgisayarda ve telefonda söyler ve Activity'ye ekler. Açılır pencere ve telefon anahtarları Settings → Notifications → **A post is taking off** altındadır. Katsayı hesap başına ayarlanabilir. Uyarı yeni bir okuma gerektirir; bu yüzden yalnızca uygulama çalışırken gelir.

Aynı üç görünüm telefon uygulamasında **Insights** altındadır: Posts, Post growth ve Best time to post.

### Explore: slice and dice

![Explore: haftanın gününe ve günün saatine göre elmaslar, ısı haritası olarak](images/dark_insights_explore.png)

**Explore**, hiçbir sabit görünümün sormadığı soruları yanıtlar. Neyin sayılacağını (hediyeler, yorumlar, takipler, paylaşımlar ya da canlı yayınlar), nasıl toplanacağını (sayı, elmaslar, değer, farklı kişiler, canlı yayın başına ya da toplamın payı), her satırın ne olduğunu ve isterseniz her sütunun ne olduğunu seçin. Hesap ve dönem, diğer her görünümde olduğu gibi çubuktakilerdir.

| Satırlar ve sütunlar şunlar olabilir | |
|---|---|
| Zaman | Haftanın günü, günün saati (dört saatlik bantlar), saat, gün, hafta, ay, canlı yayın, canlı yayının kaçıncı dakikası (on'luk adımlarla) |
| Kişiler ve hediyeler | Kişi, hediye veren segmenti (whale, regular, new…), hediye, hediye boyutu |
| O sırada ne oluyordu | Savaş sırasında (evet ya da hayır), ekranda konuk (evet ya da hayır) |

1. **İki boyut ısı haritası olarak görünür**: hücre ne kadar koyuysa sayı o kadar büyüktür; her satırın ve sütunun sonunda toplamlar bulunur. Tek boyut çubuk olarak görünür. **Show as** istediğiniz zaman düz tabloya geçirir.
2. **Bir hücreye, çubuğa, satıra ya da sütuna tıklayın**; **Behind the numbers** onu oluşturan hediyeleri, yorumları ya da takipleri listeler. O anı Replay'de oynatmak için birine çift tıklayın; kişinin menüsü için bir kişiye sağ tıklayın.
3. **Filters**: savaşlar sırasında ya da dışında, konukla ya da konuksuz, en az şu kadar elmaslık hediyeler, tek bir kişi, tek bir hediye. **Clear filters** her şeyi yeniden gösterir.
4. **Compared with the period before**: çubuk karşılaştırıyorsa özet toplamın nasıl değiştiğini söyler ve tarih olmayan tek bir boyutla yapılan dilim **Period before** ve **Change** sütunlarını alır.
5. **Views**: altı başlangıç görünümü (elmasların geldiği zaman, bir canlı yayın boyunca hediyeler, savaşlarda kimin verdiği, aya göre hediye türleri, günün saatine göre sohbet, segmentler ve konuklar) ve **Save view** ile kaydettiğiniz görünümler. Yeniden adlandırmak, değiştirmek ya da silmek için sizin birinize sağ tıklayın. Gösterilen dilim, uygulama kapanırken hatırlanır.
6. **Export**, dilimin tablosunu CSV dosyası olarak kaydeder.

"Stands out", en büyük hücre ortadaki hücrenin en az bir buçuk katı olduğunda onu adlandırır; nereye bakılacağını söyler, nedenini değil. Bir boyut için hiçbir şeyi olmayan bir olgu (bir yorumun hediyesi yoktur) – altında listelenir. Yalnızca kayıtlı canlı yayınlar sayılır.

### Thank-you list

**Gifters → Thank-you list**, her canlı yayından sonra, çubuktaki dönemin en yeni canlı yayını için yapılır. En çok hediye verenleri ve ne gönderdiklerini, ilk kez hediye verenleri, üç ya da daha fazla canlı yayını kaçırdıktan sonra geri dönen destekçileri, üst üste üç ya da daha fazla canlı yayında hediye verenleri, yeni takipçileri ve konukları listeler. Üç **Copy** düğmesi hazır metni panoya koyar: bir açıklama için kısa olanı, sabitlenmiş bir yorum için daha uzun olanı ve yalnızca @kullanıcı adlarını.

Adlar her izleyicinin yazdığı gibidir. "First time" ve "back", uygulamanın kaydettiği canlı yayınlara göre belirlenir, kaydetmediği canlı yayınlara göre değil. Uygulama hiçbir şey paylaşmaz: metni istediğiniz yere siz yapıştırırsınız.

### Income by month

**Reports → Income by month**, bir yılın her ayını toplar: canlı yayınlar, canlı kalınan saatler, elmaslar, elmas değerinize göre tahmini değerleri ve **Show take-home money** açıkken (Settings → Goals & reports → Take-home), platformun payı, ajansın ücreti ve kalan. Çubuktaki dönemin bittiği yılı gösterir. **Save as a spreadsheet (CSV)** ve **Save a page to print**, tabloyu elmas değeri, paylar, para birimi, tarih ve hesaplar en üstte belirtilerek Exports klasörüne yazar.

Bunlar uygulamanın kayıtlı canlı yayınlarda gördüğü hediyelerden yapılan tahminlerdir. TikTok'un ödeme rakamları değildir. Uygulamanın kaydetmediği bir canlı yayın eksiktir ve yalnızca kısmen gördüğü bir canlı yayın kısmidir: son sütun, bir ayda uygulamanın bağlantıyı kaybettiği, beş dakika ya da daha uzun süre hiçbir şey duymadığı ya da bitişten önce durduğu canlı yayınları sayar. Uygulama, bir canlı yayına başladıktan sonra ne zaman katıldığını söyleyemez.

![Income by month: uygulamanın gördüğü hediyelerden bir tahmin](images/dark_analytics_income.png)

### Numbers from TikTok Studio

**Audience → From TikTok Studio**, hesabın sahibinin TikTok'tan indirdiği sayıları, uygulamanın kendi ölçtüğünün yanında gösterir. Uygulama bunun için TikTok'ta oturum açmaz; indirilen dosyayı siz seçersiniz.

1. TikTok Studio'da (web'de, hesabın sahibi olarak oturum açmış), analiz sayfalarını açın. Her birinde verilerini bir tarih aralığı için CSV ya da XLSX dosyası olarak indirmenin bir yolu vardır. TikTok bu düğmeleri zaman zaman taşır; bu yüzden tarih aralığının yakınında **Download data** ya da **Export** arayın.
2. TT HostKit'te Analytics → Audience → From TikTok Studio sayfasını açın ve **Import from TikTok Studio…** düğmesine basın, sonra dosyayı seçin.
3. Önizlemeyi kontrol edin. Dosyadaki her sütunu örnekleriyle listeler ve hangilerini adıyla tanıdığını söyler. Bilinmeyen bir sütunun ne olduğunu belirleyin, kendi adıyla tutun ya da dışarıda bırakın. Tarihler iki şekilde okunabiliyorsa (03/04, 3 Nisan ya da 4 Mart), hangisi olduğunu seçin.
4. **Import** düğmesine basın. Bundan önce hiçbir şey saklanmaz. Aynı dosyayı yeniden içe aktarmak hiçbir şeyi değiştirmez; daha yeni bir dosya, kapsadığı günlerin sayılarını değiştirir.

Önizlemeyi dikkatle okuyun. Uygulama TikTok'un kendi dosyalarından bir örnek olmadan yazıldı; bu yüzden bildiği sütun adları en iyi tahminlerdir ve TikTok bunları sizin dilinizde farklı adlandırabilir ya da değiştirebilir. Her sütunu görmeden hiçbir şeyin saklanmamasının nedeni budur.

Günde bir satırlı dosyalar en iyi çalışır. Uygulama dosyayı bilgisayarınızda okur ve hiçbir yere göndermez, içindeki formülleri hiçbir zaman hesaplamaz ve çok büyük ya da düz bir elektronik tablo olmayan dosyaları reddeder. İçe aktarılan sayılar her zaman TikTok'tan içe aktardığınız sayılar olarak işaretlenir: uygulama bunları ölçmedi ve doğrulayamaz. **Remove imported numbers…**, onları o hesap için geri çıkarır ve başka hiçbir şeye dokunmaz.

Thank-you list, Income by month ve Studio sayıları telefon uygulamasında da **Insights** altındadır (dosya içe aktarmak bilgisayarda yapılır).

### Gifter profile
![Gifter profile](images/dark_gifter_profile.png)

Herhangi bir hediye verene sağ tıklayın ve **Gifter profile** seçin. Tek bir pencere bir izleyicinin bir yayıncıya hediye vermesini gösterir: segment, eğilim, elmaslar, değer, sıra ve pay, hediye verdiği canlı yayınlar, en büyük hediye, bir canlı yayının hangi anında genellikle verdiği, savaşlar sırasında ya da ekranda konukla verdiği hediyeler, favori hediyeler ve canlı yayın canlı yayın bir tablo. **All time**, 90, 30 ya da 7 gün ile **One live** arasında geçiş yapın; tek bir canlı yayının içinde, o ana atlamayla birlikte her hediyeyi görürsünüz.

### On a broadcast
Host → Broadcasts altında bir canlı yayın seçin:

1. **Replay**, kaydı sohbet ve hediyelerle oynatır.
2. **Highlight reel**, en iyi anları dikey tek bir videoda keser. Canlı yayının kaydedilmiş olması gerekir.
3. **Clip**, her öne çıkanın yanında, o anı ffmpeg ile keser.
4. **Export**, yayıncıya gönderilecek raporu, yayın raporunu (HTML), bölüm listesini, işaret CSV'sini, DaVinci Resolve EDL'sini, sohbet altyazılarını (SRT) ve sohbet CSV'sini ve paylaşım kartlarını verir.

### Buttons at the top of Analytics
1. **Weekly digest**, bu haftanın tek sayfalık özetini hemen yapar. Settings → Weekly digest içindeki gün ve saatte de yapılır.
2. **Co-pilot**, sıradaki bölümde anlatılan yardımcı pilotu açar.

## Canlı yardımcı pilot ve canlı yayın araçları

Yardımcı pilot, kendi canlı yayınınız için küçük, her zaman üstte duran bir penceredir: yanıtlanmamış sorular, geri dönen destekçiler, sohbete yeni gelenler, uyarılar ve hedefiniz. Analytics'teki **Co-pilot** ile ya da canlı yayın görüntüleyicisindeki göz düğmesiyle açın. Kendi hesabınız canlıya çıktığında kendiliğinden açılabilir (Settings → Live co-pilot).

Buradaki her şey için tek bir şey geçerlidir: **uygulama bir canlı yayını yalnızca okur. Sohbete yazamaz.** Kuralları ve sonuçları kendiniz sesli söylersiniz.

Üstteki menü düğmesi hangi panellerin görüneceğini seçer; boş bir panel içinde ne görüneceğini söyler. Pencerenin üç sekmesi vardır: **Chat**, **Giveaway** ve **Poll**.

![Giveaway ve Poll sekmeleri ve hoparlör düğmesiyle yardımcı pilot](images/copilot_tools.png)

### Before you go live

Bir hesabın Live sayfasındaki **Before you go live** ile ya da yardımcı pilotun menüsünden açın.

1. **Checklist.** Başlamadan önce işaretleyeceğiniz kendi listeniz. İşaretler canlı yayın bitince temizlenir.
2. **Weekly plan.** Haftalık canlı yayın aralıklarınız. Her aralıktan önce, **Remind me**'yi değiştirmedikçe 15 dakika önce, bilgisayarda açılır pencere olarak ve telefon uyarıları açıksa telefonunuzda bir uyarı alırsınız. Plan, son aralığın gerçekleşip gerçekleşmediğini söyler.
3. **Suggested time.** Üç canlı yayın kaydedildikten sonra, Best times verilerinizden bir zaman önerilir.

Yapmadıkları: bir canlı yayın başlatmaz ve hiçbir şey paylaşmaz ve hatırlatma yalnızca uygulama çalışırken gelir. "No live was seen", uygulamanın bir tane fark etmediği anlamına gelir; görmediği bir canlı yayın sayılmaz.

### Voice and sound alerts

Yardımcı pilottaki **speaker** düğmesine tıklayın. Yardımcı pilot bir canlı yayın için açıkken bilgisayar, seçtiğiniz boyutta ya da üstündeki bir hediyeyi ("Maya sent a Lion"), gelen bir en iyi destekçiyi ve açarsanız yeni takipçileri ve soruları sesli söyleyebilir. Her olay bunun yerine kısa bir ses olabilir. Ayarlar ayrıca Settings → Live helpers → Voice alerts altındadır.

1. Satırlar asla üst üste binmez. Hediye fırtınasında bekleyen en eski satırlar atılır ve çok uzun süre bekleyen bir satır atlanır.
2. Hoparlör düğmesi hemen sessize alır.
3. Adlar izleyicinin yazdığı gibi, emoji olmadan okunur. Sildiğiniz kişiler asla adlandırılmaz.

Yapmadıkları: yalnızca yardımcı pilot o canlı yayın için açıkken çalışır ve yalnızca bilgisayarınızda duyulur; canlı yayına hiçbir şey gönderilmez. Yayınınız bilgisayarın sesini yakalıyorsa izleyicileriniz de duyar. Hiç ses yüklü olmayan bir bilgisayar bunun yerine kısa sesleri çalar.

### Giveaway

**Giveaway** sekmesinde kimlerin katılacağını belirleyin: bir anahtar sözcük yazanlar, bir hediye gönderenler (herhangi bir boyutta ya da belli bir elmas sayısından itibaren) ya da canlı yayın sırasında takip edenler. Kişi başına bir katılım ya da eylem başına bir katılım, kaç kazanan ve önceki kazananların dışarıda bırakılıp bırakılmayacağını seçin. Sekme kaç kişinin katıldığını gösterir. **Draw**, bilgisayarın güvenli rastgele kaynağıyla seçer.

Her çekiliş ve her yeniden çekiliş, kuralı ve katılımcı sayısıyla bu bilgisayardaki **draw log** içinde tutulur; yeniden çekiliş öyle işaretlenir. **Copy proof**, izleyicilerinizin görebileceği bir yere yapıştırmanız için zamanı, kuralı, kaç kişinin katıldığını ve kazananı verir.

Yapmadıkları: kazananı duyurmaz ya da onunla iletişime geçmez ve yalnızca bağlıyken sohbette gördüklerini sayar.

### Poll

**Poll** sekmesinde iki ila sekiz seçenek yazın, ne kadar süreceğini ayarlayın, **Start poll** düğmesine basın ve gösterilen satırı sesli okuyun. İzleyiciler bir seçeneğin numarasını ya da sözcüğünü yazarak oy verir. Kişi başına bir oy sayılır; ilk ya da son, seçiminize göre. İki seçeneği adlandıran bir satır yok sayılır.

Yapmadıkları: uygulama anketi sohbette paylaşamaz ve yalnızca yardımcı pilot anket çalışırken açıkken gelen yorumları sayar.

### Poll and winner on your stream

Katmanlar açıkken (Settings → Live helpers → **Overlays for OBS**), `/poll` ve `/winner`, hedef çubuğu, sıralama tablosu ve son hediyelerin yanında, çalışan anket ve kazananın adı için tarayıcı kaynağı sayfalarıdır. Yalnızca **Show on overlay** düğmesine bastıktan sonra görünürler. Katmanlar yalnızca bu bilgisayardan sunulur.

## Search
![Search](images/dark_search.png)

Herhangi bir kayıtlı canlı yayındaki her yorumu, hediyeyi, takibi, konuğu ya da savaşı bulun.

1. Sözcükleri yazın: her sözcük mesajda, hediye adında ya da kişinin adında geçmelidir.
2. Türe, hesaba, döneme, kişiye (**From**) ve hediye boyutuna göre daraltın.
3. Özet satırı sonuçları, kişileri, canlı yayınları ve elmasları sayar.
4. O anı tam olarak yeniden oynatmak için bir sonucu açın (ok ya da çift tıklama). Üç nokta, kişinin menüsünü ya da **Only this person** seçeneğini verir.
5. **Export CSV** sonuçları kaydeder.

## Yakalama ve paylaşma

Kenar çubuğunun altındaki **Capture**, Capture menüsünü açar. Kısayolları uygulamanın her penceresinde çalışır.

| Şunu yapmak için | Nasıl | Sonuç |
|---|---|---|
| Ekran görüntüsü | **Ctrl+Shift+S** | Öndeki pencerenin PNG'si, panoya kopyalanır |
| Kayıt | Başlatmak ve durdurmak için **Ctrl+Shift+R** | Bilgisayarın sesiyle MP4 |
| Son 30 saniyeyi kaydetme | **Ctrl+Shift+L** | Çalışan canlı kayıttan kesilmiş bir klip |
| Sunum modu | **Ctrl+Shift+P**, çıkmak için **Esc** | Kenar çubuğu yok, daha büyük metin, 9:16 bir pencere |
| Tek bir panel | Bir panoya sağ tık → **Save as image** ya da **Record this** | Yalnızca o pano |

Yakalamalar veri klasörünün altında `Screenshots/<account>` içine kaydedilir; klipler `Clips/<account>` içine.

![Sunum modu](images/dark_presentation.png)

**Share cards.** Analytics → Host → Broadcasts → **Export** → **Share card**, canlı yayının sayılarından bir resim yapar: profil resimleriyle en çok hediye verenler, bir savaş sonucu, bir dönüm noktası ya da canlı yayın özeti. **Animated card**, sıralama yarışının, elmas sayımının ya da savaş skorunun kısa bir videosunu yapar. **End-of-live pack**, özet kartını, en çok hediye verenler kartını, altyazıları ve öne çıkanlar videosunu tek bir klasöre koyar. Her kart bir önizlemede açılır ve hazırlanmış bir açıklamayla panoya kopyalanır.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: iki marka rengi, künyeniz ve hashtag'leriniz; uygulama genelinde ya da hesap başına. Boyutlar 9:16, 1:1 ve 16:9'dur.

**Safe-zone guide.** TikTok'un düğmelerinin ve açıklamanın nerede durduğunu gösterir. Yalnızca önizlemelerde ve sunum modunda çizilir, kaydedilmiş bir dosyada asla.

## Settings
![Settings](images/dark_settings_notifications.png)

Her zamanlayıcı ve anahtar, değiştirdikçe kaydedilir. Her birinin tek satırlık bir açıklaması vardır ve üstteki arama kutusu bir ayarı adıyla bulur. Bölümler Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage ve Updates'tir. Bkz. [ayarlar başvurusu](settings.md).

### Essentials and Advanced

İlk girdi **Essentials**, çoğu insanın ihtiyaç duyduğu yaklaşık yirmi dört ayarı tek sayfada gösterir. Diğer her bölümde bunlar önce gelir ve geri kalanı **Advanced: N more settings** altında durur; bir tıklamayla açılır ve bıraktığınız gibi kalır. Arama kutusunun yanındaki **Show all advanced** hepsini her yerde açar. Arama her zaman tüm ayarlara bakar, kaç tane bulduğunu söyler ve eşleşen her şeyi açar.

![Settings: Essentials sayfası](images/dark_settings_essentials.png)

### Show these areas

Essentials'ta ve General'da. Kullanmadığınız uygulama bölümlerini gizler: Browse, Analytics, Search, Activity, Recordings ve canlı yardımcı pilot. Gizlenen bir sayfa menüden çıkar ve Ctrl+sayısı hiçbir şey yapmaz. Hiçbir şey silinmez; istediğiniz zaman yeniden açın. Settings ve About her zaman gösterilir.

### First-run setup

Uygulama hiç hesap yokken ilk kez başladığında, dört kısa adım bir hesap eklemeyi, neyin kaydedileceğini seçmeyi, uyarıları ve sessiz saatleri ayarlamayı ve telefon uygulamasını açmayı önerir. İlk adımın en üstünde Language listesi bulunur. Her adım atlanabilir ve her seçim sıradan bir ayardır. Essentials'ın altındaki **Run setup again** onu istediğiniz zaman açar.

### Language

Uygulama 26 dilde: İngilizce, Gujarati ve Nepali, sonra Arapça, Bengalce, Çince (Basitleştirilmiş), Çince (Geleneksel), Felemenkçe, Filipince, Fransızca, Almanca, Hintçe, Endonezce, İtalyanca, Japonca, Korece, Malayca, Lehçe, Portekizce, Rusça, İspanyolca, Tayca, Türkçe, Ukraynaca, Urduca ve Vietnamca. Siz seçene kadar, bilgisayarınızın dili varsa onu, yoksa İngilizceyi kullanır.

![Settings, General: yanında English düğmesi olan Language listesi](images/dark_settings_language.png)

![Gujarati dilinde dashboard](images/dark_dashboard_gujarati.png)

![Sağdan sola düzenlenmiş, Arapça dashboard](images/dark_dashboard_arabic.png)

Bu iki resimde etkinlik satırları hâlâ İngilizcedir: dil değiştirilmeden önce kaydedildiler ve kayıtlı satırlar yazıldıkları dili korur.

Seçim için üç yer vardır:

1. **Settings → General → Language**, o sayfadaki ilk ayar. Essentials'ta da vardır.
2. İlk çalıştırma kurulumunun ilk ekranı.
3. Tepsi simgesinin menüsü → **Language**. Başka bir dilde girdi kendi sözcüğünü ve "Language" sözcüğünü birlikte gösterir ve İngilizce, bir dünya simgesiyle listenin başındadır.

Her dil kendi yazısıyla ve İngilizce adıyla listelenir. Uygulama hemen, yeniden başlatmadan değişir: menü, her sayfa, tepsi ve uyarılar. Kendi başına zaten açık olan bir pencere (bir replay, yardımcı pilot, canlı yayın görüntüleyicisi) onu yeniden açana kadar metnini korur.

**English düğmesi.** Listenin yanında **English** yazan bir düğme vardır. Uygulama hangi dilde olursa olsun İngilizce yazılır; böylece ekranı okuyamayan biri de onu bulabilir. Bir tıklama uygulamayı İngilizceye geri döndürür.

Dili izleyenler:

- **Right to left.** Arapça ve Urduca'da tüm pencere sağdan sola düzenlenir. Grafikler, replay zaman çizelgesi ve video yönlerini korur, çünkü zaman iki durumda da aynı yöne akar.
- **Dates, numbers and plurals.** Ay ve gün adları, tarih sırası, rakamların nasıl gruplandığı ve "1 gift" ile "5 gifts" gibi biçimler. Rakamlar her zaman 0 ile 9'dur.
- **The phone app.** Bilgisayarı izler. Bir telefonda **More → Language** yalnızca o telefon için başka bir dil seçer.
- **What you send.** Bir rapor, bir paylaşım kartı, dışa aktarılmış bir liste ve Discord ya da Telegram'a giden bir uyarı, uygulamanın o anda bulunduğu dilde yazılır. Dosya adları ve bir CSV dosyasındaki tarihler her dilde tek bir biçimi korur; böylece her yerde sıralanır ve açılır.
- **Lists you type.** Add accounts'ta, sohbet anahtar sözcüklerinde ve yardımcı pilotun ile Analytics'in liste ayarlarında, Japonca, Çince, Arapça ya da Urduca klavyenin virgülü, öğeleri sıradan virgül gibi ayırır.

Yapmadıkları:

- **The translations were made by machine.** Henüz hiçbir anadili konuşan bunları baştan sona okumadı; bu yüzden bazı ifadeler hantal ya da yanlış olacaktır. Birini düzeltmek için bkz. [The app in other languages](translating.md#8-translating-a-language) ya da [bir issue açın](https://github.com/tthostkit/tthostkit/issues).
- **The website and this help are in English only**, yükleyici ve kurulum satırları da öyle.
- **Chat, names, gift names and live titles are shown as TikTok sends them.** Uygulama insanların yazdıklarını çevirmez ve kendi notlarınız yazdığınız gibi kalır.
- **A few of the system's own buttons** (Yes, No, Cancel) İngilizce kalır.
- **Typed keywords stay English.** Bir ayar, gösterdiği bir listeden anahtar sözcük yazmanızı istediğinde, gösterilen İngilizce sözcüğü yazın.
- **Old entries keep their language.** Activity'deki bir uyarı, bir çekilişin draw log kaydı ve bir planın kontrol listesi, yapıldıkları dilde kalır.

### Moving to another PC

**Settings → Storage → Move to another PC.** Verilerinizi bir kez kopyalar; sonrasında iki bilgisayarı eşzamanlı tutmaz.

1. Eski bilgisayarda **Make a file to take to another PC** düğmesine basın. Veritabanı, ayarlarınız ve izlenen hesapların resimleri her zaman dahil edilir. Başka ne istediğinizi işaretleyin: canlı yayınların sohbeti ve hediyeleri (geçmiş canlı yayınların Replay, Search ve Analytics'i için gerekir), kayıtlı gönderiler, kayıtlar. Her biri başlamadan önce boyutunu gösterir ve seçtiğiniz sürücüdeki boş alan kontrol edilir.
2. Dosyayı yeni bilgisayara kopyalayın ve orada **Import a file from another PC** düğmesine basın. Herhangi bir şey değişmeden önce dosyanın içindekileri o bilgisayardakilerin yanında görürsünüz.
3. İstendiğinde TT HostKit'i yeniden başlatın. İçe aktarılan listeler o yeniden başlatmada yerini alır.

İçe aktarma, o bilgisayardaki hesapları, canlı yayınları, gönderileri, etkinliği ve kişileri dosyadakilerle **değiştirir**. İki küme birleştirilemez. Önceki veritabanının bir kopyası veri klasörünün Backups klasöründe saklanır. O bilgisayarda zaten bulunan kayıtlar, sohbet dosyaları ve gönderiler asla silinmez ya da üzerine yazılmaz.

Dosyada bulunmayanlar: telefon uygulamasının ayarları, eşleştirme anahtarınız ve bağlanabilecek kişilerin listesi (telefon uygulamasını açıp yeniden eşleştirin; içe aktarma, çalıştığı bilgisayarın eşleştirmelerini ve listesini korur), eski bilgisayarın klasörleri, proxy'si ve ffmpeg yolu ve **Include my alert keys** işaretlemediğiniz sürece ntfy konunuz ve belirteciniz, Discord webhook bağlantınız ve Telegram bot belirteci ile sohbet kimliği.

Dosyayı gizli tutun. Parolasız sıradan bir zip dosyasıdır. Canlı yayınlarınızdan başkalarının sohbetini, adlarını ve hediyelerini ve izleyiciler hakkındaki notlarınızı içerir. Taşıma bittiğinde silin.

## Telefon uygulaması

**Settings → Phone app**, kendi bilgisayarınızın ev ağınızdaki telefonlara sunduğu, telefon boyutunda bir TT HostKit'i açar. Eşleştirmek için o sayfadaki kodu bir telefonun kamerasıyla tarayın. Telefon, Dashboard ile aynı ana bölümleri, kimin canlı olduğunu, kaydı ve sohbetiyle her kayıtlı canlı yayını, hediye verenleri ve analizleri gösterir ve (**Let the phone make changes** açıksa) duraklatabilir, hemen kontrol edebilir, kaydedebilir, bir anı işaretleyebilir ve bir hesap ekleyebilir. Hiçbir şeyi silemez. Telefon uygulaması bilgisayarın dilindedir; bir telefonda **More → Language** yalnızca o telefon için başka bir dil seçer. **New key** yalnızca kendi kodunuzu değiştirir: onunla eşleşmiş telefonlar yeni kodu tarar ve eklediğiniz kişiler kendi bağlantılarını korur.

Canlı yayınlarınıza başkaları yardım ediyorsa, **People who can connect** altında her birine tam erişimli ya da yalnızca görüntüleme erişimli kendi bağlantısını verin. Eşleştirme, erişim, notlar, güvenlik ve çözümler [Telefonunuzda TT HostKit](phone.md) içindedir.

## Ekiple çalışma

Dört şey, başkalarının bilgisayarınızın başında oturmadan canlı yayınlarınızı izlemesini sağlar. Her biri siz açana kadar kapalıdır.

| Ne | Nerede | Kim neyi görür |
|---|---|---|
| Her yardımcı için bir telefon uygulaması bağlantısı | Settings → Phone app → **People who can connect** | Eşleşmiş herkes uygulamanın kaydettiklerini görür: canlı yayınlar, sohbet, hediyeler, destekçiler, kayıtlar, analizler. **View only**, bir kişinin neyi değiştirebileceğini sınırlar, neyi görebileceğini değil. Yalnızca ev ağı. |
| Paylaşılan notlar | Bir hesabın Overview'u (devir notu); bir destekçinin sayfası (bir izleyici hakkında not) | Devir notları: eşleşmiş herkes. İzleyiciler hakkındaki notlar: **Show notes about viewers in the phone app** seçeneğini açana kadar telefondaki hiç kimse. |
| Discord ya da Telegram'a uyarılar | Settings → Notifications → **Alerts for a team** | O kanaldaki ya da sohbetteki herkes seçtiğiniz uyarıların metnini okur. |
| Bir canlı yayının raporu | Geçmiş bir canlı yayında **Report** | Dosyayı ya da metni gönderdiğiniz kişiler. |

Kimin neyi görebildiğinin tam açıklaması ve bir ekip için iyi uygulamalar [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it) içindedir.

### Alerts to a team's Discord or Telegram

**Settings → Notifications → Alerts for a team**, seçtiğiniz uyarıları bir Discord kanalına ya da bir Telegram sohbetine gönderir; böylece bir destek ekibi bu bilgisayarın başında oturmadan onları görür. Kendi Discord webhook'unuza ya da kendi Telegram botunuza ihtiyacınız var; uygulama ikisiyle de gelmez.

- **Discord:** kanalın ayarlarında Integrations → Webhooks → New Webhook → Copy Webhook URL yolunu açın ve bağlantıyı yapıştırın.
- **Telegram:** @BotFather ile bir bot yapın, botu grubunuza ekleyin ve botun belirtecini ve grubun sohbet kimliğini yapıştırın.

Kanalı açın ve **Send a test message** düğmesine basın. Hangi uyarıların oraya gideceği, **Events** tablosunda (aynı sayfada Advanced altında), Discord ve Telegram sütunlarında uyarı başına seçilir. Başlangıçta şunlar işaretlidir: canlıya çıktı, canlı yayın bitti, bir gönderi fırlıyor, kayıt bitti, tekrarlanan hatalar ve canlı yayından sonraki özet. Do not disturb, sessiz saatler ve bir hesabın "Alerts on" anahtarı bunlar için de geçerlidir.

Ne gönderilir ve kime: işaretlediğiniz her uyarının metni (hesap, ne olduğu ve bazı uyarılar için bir izleyicinin adı ya da sohbetten sözler) ve uyarının varsa bir bağlantısı. Resim yok, dosya yok. Discord'a ya da Telegram'a gider ve o kanaldaki ya da sohbetteki herkes okuyabilir. Bir kanalı açana kadar hiçbir şey gönderilmez.

Webhook bağlantısı ve bot belirteci parola gibi çalışır. Bu bilgisayardaki ayarlar dosyasında tutulurlar, gizli yazılırlar ve günlüğe asla yazılmazlar. Biri sızarsa Discord'da webhook'u silin ya da belirteci @BotFather ile iptal edin ve yenisini yapıştırın.

## About ve Logs
**About**; sürümü, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, araç sürümlerini ve her dosya konumunu içerir.

**Logs**'a About'tan ulaşılır: **Open logs** uygulamanın ne yaptığını bir düzey süzgeciyle gösterir ve **Open log folder** dosyaları açar. **Ctrl+Shift+G** Logs'u her yerden açar.

Güncellemeler yüklenmeden önce kontrol edilir: sürümün sağlama toplamları listesi projenin anahtarıyla imzalanmış olmalıdır ve indirme listeyle eşleşmelidir. Bkz. [Updating](updating.md).

Microsoft Store kopyasında About, güncelleme düğmeleri yerine **Updates come from the Microsoft Store** der: Store uygulamayı ve indirme araçlarını günceller. Bkz. [SSS](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Veri yönetimi
![Manage data](images/dark_manage_data.png)

About → **Manage data**. On iki tür veri için nelerin saklandığını gösterir: kayıtlar, kayıtlı gönderiler, canlı yayınların sohbeti ve hediyeleri, klipler, dışa aktarımlar, etkinlik kayıtları, takipçi geçmişi, gönderi örnekleri, artık listelenmeyen takipçiler, hatırlanan izleyiciler, geçici dosyalar ve günlükler.

1. Bir tür işaretleyin ve ne kadar eskiyebileceğini söyleyin. Kayıtlar için bir boyut sınırı mevcuttur.
2. **Would be removed**, kuralların tam olarak neyi seçtiğini, tüm hesaplar ya da bir hesap için önizler.
3. **Clean up now** bunları çalıştırır. Dosyalar Geri Dönüşüm Kutusu'na gider; geçici dosyalar, günlükler ve veritabanı girdileri kalıcı olarak silinir.
4. **Automatic clean-up**, kayıtlı kurallarınızı günde birkaç kez çalıştırır. Siz açana kadar kapalıdır.

Yazılmakta olan dosyalara asla dokunulmaz.

**Keep for ever.** Recordings sayfasında bir kaydı **Keep for ever** olarak işaretleyin. Hiçbir temizlik onu, canlı yayınının sohbetini ve hediyelerini ya da ondan yapılmış bir resmi kaldırmaz; önizleme kaçının tutulduğunu söyler. Korunan kayıtlar boyut sınırına da sayılmaz; bu yüzden birini tutmak bir diğerini asla dışarı itmez. Korunan kayıtların listesi okunamıyorsa ya da bir klasör sonuna kadar okunamıyorsa, temizlik o seferde ondan hiçbir şey kaldırmaz.

**Erasing one person.** Bir izleyici uygulamanın kendisi hakkında kaydettiklerinin kaldırılmasını istediğinde, ona sağ tıklayın → **Erase this person's data…**. Kutu tutulanları sayar, sonra veritabanından, günlük kopyalarından, başka bir bilgisayardan yapılan içe aktarmanın Backups içinde bıraktığı kopyalardan ve sohbet kayıtlarından kalıcı olarak siler ve başkalarının satırlarını olduğu gibi bırakır. Neyi silemeyeceği ve do-not-store listesinin nasıl çalıştığı [SSS](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that) içindedir.

## Tepsi simgesi
Simge duruma göre değişir:

| Durum | Rozet |
|---|---|
| Biri canlı | kırmızı nokta |
| Kayıt | ortası beyaz kırmızı nokta |
| Paused | sarı |
| Offline (TikTok'a ulaşılamıyor) | gri |
| Do not disturb | mor |

Sağ tıklayınca **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** ve **Quit** çıkar. Simgeye bir tıklama pencereyi gösterir ya da gizler.

**Language**, kullanımdaki dilin işaretli ve İngilizcenin başta olduğu dil listesini açar. Uygulama okuyamadığınız bir dildeyse en hızlı geri dönüş yoludur: bkz. [Language](#language).

Varsayılan olarak pencereyi kapatmak uygulamadan çıkar. Tepside çalışmaya devam etmesi için Settings → General → **Close button hides to tray** seçeneğini açın.

## Klavye kısayolları
| Tuşlar | Eylem |
|---|---|
| `Ctrl+K` | Herhangi bir hesaba, izleyiciye, takipçiye, sayfaya ya da eyleme atla |
| `Ctrl+1` … `Ctrl+9` | Menü yukarıdan aşağıya: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Tüm hesapları hemen kontrol et |
| `Ctrl+M` | Bir canlı yayında bu anı işaretle |
| `Enter` | Seçili satırı aç |
| `Del` | Recordings sayfasında: seçili kaydı sil |
| `Space`, `Left`, `Right` | Replay'de: oynat ya da duraklat, 10 saniye geri ya da ileri |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Ekran görüntüsü, kayıt, son 30 saniyeyi kaydet, sunum modu |
| `Ctrl+W` | Pencereyi gizle |
| `Esc` | Bir Replay ya da profil penceresini kapat |

Gizlediğiniz bir sayfanın numarası hiçbir şey yapmaz; diğer numaralar olduğu gibi kalır.

## TikTok'ta oturum açma (isteğe bağlı)

Her şey oturum açmadan çalışır. Browse'un kendi hesabınızın görebildiklerini göstermesini istiyorsanız **Settings → TikTok account** sayfasına gidin ve **Sign in to TikTok** düğmesine basın. TikTok'un kendi sayfasında oturum açarsınız; TT HostKit şifrenizi asla görmez. **Sign out** oturumu unutur. **Use my sign-in for checks**, indirmelerin ve kontrollerin sizin oturumunuzu kullanmasını sağlar; varsayılan olarak kapalıdır.

## Sayıların neleri kapsayıp neleri kapsamadığı

1. **Yalnızca uygulamanın gördükleri.** Her şey uygulamanın bağlandığı canlı yayınlardan gelir. Katılmadan önceki ya da bağlantısı kopukken olan her şey eksiktir.
2. **Kazançlar tahmindir:** elmaslar çarpı sizin belirlediğiniz değer. TikTok'un ödemesi farklıdır. Income by month ve eline geçen para aynı tahminin toplamıdır.
3. **Sessiz izleyiciler** hiçbir araçla listelenemez. Uygulama, TikTok'un bildirdiği kişileri görür: sohbet eden, hediye veren, beğenen, takip eden, paylaşan, katılan ya da sıralamaya giren kişiler.
4. **Büyük hesaplar için takipçi listeleri kısmidir.** TikTok büyük bir listenin yalnızca bir kısmını verir; bu yüzden listenin neredeyse tamamı gelmedikçe hiç kimse "no longer listed" olarak işaretlenmez.
5. **Eski canlı yayınlar daha az veri tutar.** Savaş skorları 1.4.0'dan itibaren; çok konuklu puanlar, TikTok'un sıralaması, paylaşımlar, kişi başına beğeniler ve yalnızca izleyen kişiler 1.5.0'dan itibaren kaydedilir.
6. **Kontroller bir zamanlayıcıyla çalışır,** bu yüzden bir uyarı bir şey olduktan bir iki dakika sonra gelebilir.
7. **TikTok Studio'dan içe aktardığınız sayılar** TikTok'undur, uygulamanın değil. İçe aktarılmış olarak işaretlenirler ve kontrol edilmezler.

## Başkalarının verileri

Uygulama, başkalarının herkese açık canlı yayınlarda yaptıklarını kaydeder: adları, yorumları ve hediyeleri ve göründükleri kayıtlar. Siz bir yere göndermedikçe bilgisayarınızda kalır. Bilmeye değer birkaç şey:

1. **Başkalarının kayıtları sizin sorumluluğunuzdadır.** Başkasının canlı yayınını kaydedip kaydedemeyeceğiniz, saklayıp saklayamayacağınız ya da paylaşıp paylaşamayacağınız, bulunduğunuz yerdeki yasaya ve onların haklarına bağlıdır. Başka bir kişinin canlı yayınını paylaşmadan önce sorun ve istediklerinde bir kaydı silin.
2. **Bir izleyici kaldırılmasını isteyebilir.** **Erase this person's data…**, uygulamanın onlar hakkında kaydettiklerini siler. Onları bir kayıttan, bir klipten, bir ekran görüntüsünden ya da zaten dışa aktardığınız bir dosyadan çıkaramaz; onları gösteriyorsa o dosyaları silin.
3. **Paylaştığınız şey onların adlarını taşır.** Bir canlı yayın raporu, bir teşekkür listesi, bir Discord ya da Telegram uyarısı ve başka bir bilgisayara taşımak için yapılan bir dosya izleyicilerin adlarını, bazıları sözlerini de içerir. Bunları yalnızca bunu görmesi gereken kişilere gönderin.
4. **Yardımcılar sizin gördüğünüzü görür.** Telefon uygulamasıyla eşleştirdiğiniz herkes kayıtlı sohbeti, hediyeleri ve destekçileri okuyabilir. Bkz. [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
