# SSS: nasıl yapılır…?

Kısa yanıtlar, ne yapmaya çalıştığınıza göre gruplanmış. Her biri nereye tıklayacağınızı söyler.

Neredeyse her yerde çalışan ve önce öğrenmeye değer üç şey:

1. **Satır sonundaki ok ve üç nokta**: ok satırı açar, üç nokta menüsünü açar. Sağ tık aynı menüyü açar.
2. **Ctrl+K**, birkaç harf yazarak herhangi bir hesaba, izleyiciye, takipçiye, sayfaya veya eyleme atlar.
3. Herhangi bir düğmenin veya ayarın üzerine **gelince** tek satırlık bir ipucu görünür.

## İçindekiler

1. [Kurulum](#1-getting-set-up)
2. [Hesaplar](#2-accounts)
3. [Uyarılar](#3-alerts)
4. [Canlı yayın izleme](#4-watching-a-live)
5. [Kayıt](#5-recording)
6. [Savaşlar ve oyunlar](#6-battles-and-games)
7. [Geçmiş bir yayını yeniden izleme](#7-replaying-a-past-live)
8. [İnsanlar: hediye gönderenler, izleyiciler ve takipçiler](#8-people-gifters-viewers-and-followers)
9. [Yayıncılar için sayılar](#9-numbers-for-hosts)
10. [Arama](#10-searching)
11. [Gönderiler ve hikâyeler](#11-posts-and-stories)
12. [Klipler, reel'ler ve dışa aktarmalar](#12-clips-reels-and-exports)
13. [Uygulamada gezinme](#13-getting-around)
14. [Depolama, temizlik ve gizlilik](#14-storage-clean-up-and-privacy)
15. [Güncellemeler](#15-updates)
16. [Bir şey ters gittiğinde](#16-when-something-is-wrong)
17. [Uygulama hakkında](#17-about-the-app)
18. [Yakalama ve paylaşma](#18-capturing-and-sharing)
19. [Analizler ve raporlar](#19-analytics-and-reports)
20. [Yayın yardımcıları ve yayıncı araçları](#20-live-helpers-and-host-tools)
21. [Ekiple çalışma](#21-working-with-a-team)

---

## 1. Kurulum

### Nasıl kurarım?
En kolay yol: [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe) dosyasını indirin, açın ve **Install** düğmesine basın. Dosya ücretli bir sertifikayla imzalanmadığı için Windows mavi bir uyarı gösterir: **More info**, ardından **Run anyway** seçeneğine tıklayın.

Ya da şunu PowerShell'e yapıştırıp Enter'a basın:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Uygulamayı kurar, masaüstüne ve Başlat menüsüne bir simge koyar ve başlatır. Bkz. [Başlarken](getting-started.md).

### Mac'te kullanabilir miyim?
Evet, ama **henüz gerçek bir Mac'te denenmemiş bir beta** olarak. Yalnızca GitHub'ın Mac makinelerinde derlenip sınanıyor; bu yüzden bulduklarınızı lütfen bildirin. **Terminal**'i açın, bu satırı yapıştırın ve Return'e basın:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

TT HostKit'i kendi kullanıcınızın Applications klasörüne koyar; Launchpad ve Spotlight onu orada bulur. Parola istemez ve başka hiçbir şey kurmaz. Güncellemek için aynı satırı yeniden çalıştırın. Kaldırmak için satırın sonuna ` -s -- --uninstall` ekleyin; kayıtlarınız, verileriniz ve ayarlarınız korunur.

Mac'te farklı olanlar:

- Bir tepsiye değil, ekranın üstündeki **menü çubuğuna** yerleşir.
- Uyarıların başlığı, metni ve sesi vardır ama düğmesi ya da resmi yoktur; Mac onları "Script Editor" altında listeler. İlk uyarıda bildirimlere izin vermeniz istenebilir.
- Kayıt için **ffmpeg** gerekir ve sizin için kurulmaz. Homebrew ile: `brew install ffmpeg`.
- Uygulamanın kendisinin kayıtları yalnızca yayın, tekrar izleme ve gönderi oynatıcılarının sesini taşır.
- Uygulamayı ilk kez kaydettiğinizde Mac, TT HostKit'in ekranı kaydetmesine izin vermenizi ister: System Settings → Privacy & Security → Screen Recording bölümünden izin verin, sonra kaydı yeniden başlatın.
- Derleme Intel Mac'ler içindir. Apple silikonlu bir Mac, Apple'ın kurmayı önerdiği Rosetta üzerinden çalıştırır.
- **Start with Windows**, orada **Start at login** olarak adlandırılır.

### Masaüstümde iki "TT HostKit" simgesi var ya da simge hiçbir şey yapmıyor. Neden?
Masaüstünüz bilgisayarlarınız arasında OneDrive ile paylaşılıyor. Bir bilgisayarda yapılan simge o bilgisayarın dosyalarını gösterir, bu yüzden diğerinde hiçbir şey yapmaz. 2.0.6 sürümünden beri yükleyici diğer bilgisayarın simgesine dokunmaz ve her bilgisayara kendine ait, **TT HostKit (bilgisayarın adı)** adlı bir simge verir. Bu bilgisayarın adını taşıyanı ya da hiç paylaşılmayan Başlat menüsü girişini kullanın.

### TikTok hesabına ihtiyacım var mı?
Hayır. Her şey giriş yapmadan herkese açık sayfalarda çalışır. Giriş yapmak isteğe bağlıdır; bkz. [TikTok'a nasıl giriş yaparım?](#how-do-i-sign-in-to-tiktok)

### Windows ile birlikte başlamasını nasıl sağlarım?
Settings → General → **Start with Windows**. **Start minimised to tray**, pencerenin açılıp açılmayacağını ya da tepside sessizce başlayıp başlamayacağını belirler. Bu, Microsoft Store kopyasında da çalışır.

### Pencereyi kapattığımda çalışmaya devam etmesini nasıl sağlarım?
Settings → General → **Close button hides to tray**. Bu kapalıyken pencereyi kapatmak uygulamadan çıkar. Tepsiden çıkmak için tepsi simgesine sağ tıklayıp **Quit** seçin.

### Koyu ile açık tema arasında nasıl geçerim?
Kenar çubuğunun altındaki **Light** veya **Dark** düğmesine tıklayın ya da Settings → General → **Theme** seçin.

### Uygulamayı kendi dilimde kullanabilir miyim?
Evet, şu 26 dilden biriyse: İngilizce, Guceratça, Nepalce, Arapça, Bengalce, Çince (Basitleştirilmiş), Çince (Geleneksel), Felemenkçe, Filipince, Fransızca, Almanca, Hintçe, Endonezce, İtalyanca, Japonca, Korece, Malayca, Lehçe, Portekizce, Rusça, İspanyolca, Tayca, Türkçe, Ukraynaca, Urduca ve Vietnamca. Üç yerden birinde seçin:

1. uygulama ilk kez başladığında kurulumun ilk ekranında;
2. Settings → General → **Language**;
3. tepsi simgesine sağ tık → **Language**.

Uygulama yeniden başlatmadan hemen değişir ve telefon uygulaması onu izler. Arapça ve Urduca sağdan sola dizilir. Tarihler, sayılar ve çoğul biçimleri dile uyar. Tekrar izleme ya da yayın yardımcısı gibi kendi başına açık olan bir pencere, yeni dili yeniden açtığınızda gösterir. Kullanım kılavuzunda [Language](user-guide.md#language) bölümüne bakın.

### İngilizceye nasıl dönerim?
Language listesinin yanındaki **English** yazılı düğmeye basın (Settings → General ya da kurulumun ilk ekranı). Her zaman İngilizce yazılır ve üzerinde bir yerküre vardır. Ya da tepsi simgesine sağ tık → **Language** → **English**, ilk giriş.

### Bir çeviri yanlış. Nasıl düzeltirim?
Çeviriler makineyle yapıldı ve henüz her dilin anadili konuşanı tarafından okunmadı; bu yüzden düzeltmeler memnuniyetle karşılanır. İki yol var:

1. Dili, uygulamanın gösterdiği metni, nerede olduğunu ve ne yazması gerektiğini belirterek [bir sorun açın](https://github.com/tthostkit/tthostkit/issues).
2. Kendiniz değiştirin: her dil tek bir dosyadır, `tthostkit/locale/<code>.json`; her İngilizce metnin çevirisi yanında durur. Metni düzeltin ve bir pull request açın. [Uygulamanın diğer dillerde](translating.md#8-translating-a-language) bölümünde adımlar ve kurallar var; örneğin her `{placeholder}` olduğu gibi kalmalıdır.

### Bazı metinler neden hâlâ İngilizce?
Birkaç şey bilerek İngilizce ya da geldiği gibi bırakılır:

1. **Sohbet, adlar, hediye adları ve yayın başlıkları** TikTok'un gönderdiği gibi gösterilir. Uygulama insanların yazdıklarını çevirmez ve kendi notlarınız yazdığınız gibi kalır.
2. **Sistemin kendi düğmelerinden birkaçı**, örneğin Yes, No ve Cancel, İngilizce kalır.
3. **Yazdığınız anahtar sözcükler.** Bir ayar, gösterdiği bir listeden anahtar sözcük yazmanızı istiyorsa, anahtar sözcük gösterilen İngilizce kelimedir: uygulama yalnızca onları anlar.
4. **TT HostKit, TikTok, Discord, Telegram, ntfy ve ffmpeg adları** ile dosya ve klasör adları.
5. **Web sitesi, bu yardım ve yükleyici** yalnızca İngilizcedir.
6. **Eski girişler.** Activity'de zaten duran bir uyarı, yazıldığı dilde kalır.

Uygulamanın kendisinden bütün bir cümle, geri kalanı çevrilmişken İngilizceyse, o çeviri eksiktir ya da hatalı olduğu için reddedilmiştir: lütfen [bildirin](https://github.com/tthostkit/tthostkit/issues).

### Kenar çubuğunu nasıl gizler ya da sabitlerim?
Kenar çubuğunun üstündeki iğneye tıklayın. Sabitlenmemişse simgelere küçülür ve üzerine gelince açılır.

### Çok fazla ayar var. Hangileri önemli?
Settings → **Essentials** sayfasını açın: çoğu insanın ihtiyaç duyduğu yirmi kadar ayar, tek sayfada. Geri kalan her şey **Advanced** altında kendi bölümündedir. Arama kutusu her ayara bakar ve kaç tane bulduğunu söyler.

### Hiç kullanmadığım bölümleri nasıl gizlerim?
Settings → Essentials → **Show these areas**. Browse, Analytics, Search, Activity, Recordings ya da yayın yardımcısını kapatın, menüden çıkar. Hiçbir şey silinmez; istediğiniz an yeniden açın.

### İlk çalıştırma kurulumunu nasıl yeniden görürüm?
Settings → Essentials → sayfanın altındaki **Run setup again**. Ayarlar sayfasıyla aynı ayarları değiştirir.

### TikTok benim için yalnızca VPN ile çalışıyor. Ayarlayacak bir şey var mı?
VPN'i bağlayın, uygulama onu kullanır. Bunun yerine bir proxy kullanıyorsanız, Settings → Network → **Proxy** içine girin. TikTok'a ulaşılamadığında kenar çubuğu **Offline** der ve kontroller başarısız olmak yerine bekler.

### TikTok'a nasıl giriş yaparım?
1. Settings → **TikTok account** bölümüne gidin ve **Sign in to TikTok** düğmesine basın.
2. Uygulamanın içinde açılan TikTok'un kendi sayfasında giriş yapın. Uygulama parolanızı hiç görmez ve saklamaz.
3. İsteğe bağlı: indirmeler ve kontroller oturumunuzu kullansın diye **Use my sign-in for checks** seçeneğini açın.

Çıkış yapmak için aynı yere gidin.

---

## 2. Hesaplar

### Her yerde yalnızca tek bir hesabı nasıl görürüm?
Herhangi bir sayfanın üstünde, Back düğmesinin yanındaki hesap anahtarından seçin. Her sayfa, anahtarın yanındaki **✕** düğmesine basana ya da **All accounts** seçene kadar yalnızca o hesabı gösterir. Uyarılar yine her hesap için gelir. Bkz. [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### İzlemek için nasıl hesap eklerim?
1. **Accounts** sayfasını açın ve **Add account** düğmesine basın.
2. Bir @kullanıcıadı ya da profil bağlantısı yapıştırın. Birkaçını birden yapıştırabilirsiniz.

Yalnızca kullanıcı adları ve TikTok profil bağlantıları kabul edilir. Yapıştırdıkça kutu hangi hesapları ekleyeceğini ve hangi parçaların kullanıcı adı olmadığını söyler. İlk kontrol sessizdir: mevcut gönderiler not edilir, duyurulmaz.

### Bir hesabı her listenin en üstünde nasıl tutarım?
Hesabı açın ve **Pin** düğmesine basın ya da sağ tıklayıp **Pin to the top of every list** seçin. Sabitlenen hesaplar her hesap listesinde ilk sıradadır. **Unpin** aynı yerlerdedir.

### Bir listede gördüğüm birini nasıl eklerim?
Onu herhangi bir yerde (hediye gönderen, takipçi, konuk, sohbet adı) sağ tıklayın ve **Start watching this account** seçin.

### Bir hesabı izlemeyi nasıl bırakırım?
1. Duraklatmak için hesabı açın ve **Monitoring** düğmesini kapatın ya da sağ tıklayıp **Pause monitoring** seçin.
*2.3.1'de değişti (5 Aralık 2026): çöp kutusu artık hesabın **More** → **Stop watching and remove…** öğesinin altında.*

2. Kaldırmak için hesabı açın ve çöp kutusu simgesine basın. Kutu kayıtlı dosyalarını sayar; **Also remove its library** kutusunu işaretlerseniz Geri Dönüşüm Kutusu'na gider. Keep for ever işaretli kayıtlar içeren bir klasör olduğu yerde kalır.

### Bir hesabı hemen nasıl kontrol ederim?
Hesabı açın ve **Check now** düğmesine basın ya da sağ tıklayıp **Check now** seçin. **F5** her hesabı kontrol eder.

### Bir hesaba kendi ayarlarını nasıl veririm?
*2.3.1'de değişti (5 Aralık 2026): **Overrides** artık hesabın **More** menüsünde; burada ve aşağıdaki yanıtlarda da.*

Hesabı açın ve **Overrides** düğmesine basın. Kendi kontrol zamanlarını, kaydını, indirmelerini ve uyarılarını ayarlayabilirsiniz. Settings sayfasında **per account** olarak işaretli ayarlar, geçersiz kılabileceklerinizdir.

### Bir hesabın takipçi geçmişini nasıl görürüm?
Hesabı açın. **Overview** sekmesinde takipçi grafiği var; 24 saat, 7 gün, 30 gün ya da tümünü seçin.

### Bir hesap neden "Issue" gösteriyor?
Hesabı açın ve düğmelerin altındaki satırı okuyun. Olağan nedenler yanlış bir kullanıcı adı, gizli hale gelmiş ya da kaldırılmış bir hesap ya da TikTok'un bir süre kontrolleri sınırlamasıdır. Bkz. [Bir şey ters gittiğinde](#16-when-something-is-wrong).

---

## 3. Uyarılar

### Bir hesap için uyarıları nasıl kapatırım?
Accounts → hesabı seçin → **Overrides** → **Notifications** → **Alerts on** ayarını Custom yapın ve kapatın. Bu hesap yine Activity'de görünür; yalnızca açılır bildirimler ve telefon uyarıları durur.

### Bir hesaba kendi uyarı sesini nasıl veririm?
Accounts → hesabı seçin → **Overrides** → **Notifications**. **Which sound** ayarını Custom yapın ve bir Windows sesi, **My own sound file** (altından seçtiğiniz bir .wav) ya da **No sound** seçin. En üstteki **Hear its alert** onu çalar. Diğer herkes için ses Settings → Notifications içindedir.

### Uyarıları telefonumda nasıl alırım?
1. Play Store veya App Store'dan ücretsiz **ntfy** uygulamasını kurun.
2. Settings → **Notifications** içinde QR kodunu telefonunuzla tarayın ve Subscribe'a dokunun.
3. **ntfy push to phone** seçeneğini açın ve **Send test to phone** düğmesine basın.

Test ulaşmazsa bkz. [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### TT HostKit'i telefonumda kullanabilir miyim?
Evet, ev Wi-Fi'nızda. Settings → **Phone app** → **Phone app** seçeneğini açın, sonra telefonunuzun kamerasını koda tutun ve bağlantıyı açın. Telefonunuzun tarayıcısı kimin canlı olduğunu, kayıtlı her yayını kaydı ve sohbetiyle, hediye gönderenleri ve analizleri gösterir ve bir kayıt başlatabilir. Hiçbir şey kurulmaz ve internete hiçbir şey gitmez. Adım adım kılavuz [TT HostKit on your phone](phone.md#part-2-the-phone-app) bölümündedir.

### Telefon uygulaması ayrı bir uygulama mı? Tablette ya da başka bir bilgisayarda açabilir miyim?
Ayrı bir uygulama değil, bilgisayarınızdaki uygulamanın bir yoldaşıdır: izlemeyi ve kaydı bilgisayar yapar, yoldaş onu gösterir. Bilgisayarınızın sunduğu bir web sayfasıdır, bu yüzden ev ağınızdaki her modern tarayıcı onu açabilir. Tablet, kodu telefon gibi tarar. Başka bir bilgisayarda Settings → Phone app içindeki **Copy link** düğmesine basın, bağlantıyı kendinize gönderin ve orada açın. Bkz. [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Telefonu nasıl eşleştiririm?
1. Settings → **Phone app** → **Phone app** seçeneğini açın. Windows Güvenlik Duvarı sorarsa **Private** ağlarda izin verin.
2. Telefonu bilgisayarla aynı Wi-Fi'ye alın.
3. Telefonun kamerasını o sayfadaki koda tutun ve bağlantıya dokunun.

Ana ekrana koymak için: Chrome'da **⋮** → **Add to Home screen**'e dokunun; Safari'de **Share** → **Add to Home Screen**'e dokunun.

### Telefonum telefon uygulamasını açamıyor. Neden?
Neredeyse her zaman üç şeyden biri: telefon bilgisayarın Wi-Fi'si yerine mobil veride ya da misafir Wi-Fi'sinde; Windows Güvenlik Duvarı engelliyor (**Private** ağlarda **Python**'a izin verin); ya da bilgisayardaki bir VPN onu ev ağınızdan gizliyor (VPN'in "yerel ağ erişimine izin ver" ayarını açın). Her durum ve çözümü [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong) bölümündedir.

### Başkası telefon uygulamamı açabilir mi?
Yalnızca bir eşleştirme anahtarıyla ve yalnızca kendi ağınızdan. Kendi anahtarınız taradığınız kodun içindedir: onun fotoğrafını paylaşmayın. Sızmış olabileceğinden şüpheleniyorsanız Settings → Phone app içindeki **New key** düğmesine basın: bu yalnızca kendi kodunuzu değiştirir, onunla eşleşmiş telefonlar yeni kodu tarar ve eklediğiniz kişiler kendi bağlantılarını korur. Bir yardımcıyı içeri almak için kodunuzu vermeyin: [ona kendine ait bir bağlantı verin](#how-do-i-let-a-helper-use-the-phone-app). Telefon uygulaması hiçbir şeyi silemez ve **Let the phone make changes** kapalıyken yalnızca bakabilir.

### Bir yayını telefonumda nasıl tekrar izlerim?
Telefon uygulamasında **Replays** sayfasını açın, **Recorded** işaretli bir yayına dokunun ve oynatın. Sohbet, hediyeler ve savaşlar videoyla eş zamanlı kayar; herhangi bir satıra, öne çıkana ya da konuğa dokunup oraya atlayın. MP4 olarak kaydedilen kayıtlar telefonda oynar.

### Hangi şeyler için uyarı alacağımı nasıl seçerim?
Settings → Notifications içinde her olay türü için bir satır vardır; Windows açılır bildirimleri için bir anahtar ve telefonunuz için bir anahtar. Olaylar: yayına çıktı, yayın bitti, yeni gönderi, yeni hikâye, konuk katıldı, izlenen bir hesap başka yerde konuk, izlenen biri bir izleyici kitlesinde görüldü, sohbette bir anahtar sözcük söylendi, takma ad, biyografi ya da avatar değişti, takipçi dönüm noktası, kayıt bitti, kaydedilmeyen bir yayın, parlayan bir gönderi, başlamak üzere planlanmış bir yayın, gönderi indirildi, tekrarlanan hatalar, uygulama güncellemesi, haftalık özet. Bazı satırlar o sayfada **Advanced** altındadır.

### Uyarıları bir süreliğine nasıl susturum?
Kenar çubuğunun altındaki **Quiet** düğmesine tıklayın ya da tepsi simgesine sağ tıklayıp **Do not disturb** seçin. Kontroller sürer; yalnızca uyarılar durur.

### Canlı sohbette bir kelime söylendiğinde nasıl uyarı alırım?
Settings → Live → **Chat keywords to alert on**. Kelimeleri virgülle ayırarak girin, örneğin adınızı ya da "collab". Japonca, Çince, Arapça veya Urduca klavyenin virgülü de sıradan virgül kadar işe yarar.

### Belirli biri başkasının yayınında göründüğünde nasıl uyarı alırım?
Settings → **Guests & audience** → **Extra people to spot**. Onların @kullanıcıadlarını girin. Zaten izlediğiniz kişiler kendiliğinden fark edilir. Uygulama sohbet eden, hediye veren, beğenen, takip eden, paylaşan ya da sıralamaya giren kişileri görür; TikTok katıldıklarını bildirmedikçe sessiz izleyicileri adıyla göremez.

### Biri yayına konuk olarak katıldığında nasıl uyarı alırım?
İzlenen yayıncıların konukları kendiliğinden algılanır. Her konuktan haberdar olmak için Settings → Guests & audience → **Alert on every guest** seçeneğini açın.

### Bir şeyleri ne kadar hızlı fark edeceğini nasıl değiştiririm?
*5 Aralık 2026 düzeltmesi: 2.2.1 sürümünden beri yayınlar, bir sonraki satırın dediği gibi 2 dakikada bir değil, varsayılan olarak her dakika kontrol edilir.*

Settings → **Monitoring**. Varsayılan olarak yayınlar 2 dakikada bir, profiller 15'te bir, gönderiler 20'de bir ve hikâyeler 30'da bir kontrol edilir. Çok sayıda hesapta daha kısa süreler, TikTok'un sizi sınırlama riskini doğurur.

Bir hesabın genelde yayına çıktığı saat çevresinde (son dört haftadaki yayınlarına göre yarım saat öncesinden bir saat sonrasına kadar) yayın kontrolleri iki kat sık çalışır, ama hiçbir zaman 30 saniyeden sık değil. Bunu Settings → Monitoring → **Check more often near usual live times** ile kapatın. Bir yayın için tek bir başarısız bakış 15 saniye sonra yeniden denenir; art arda hatalardan sonra en uzun bekleme 10 dakikadır. TikTok'a hiç ulaşılamadığında uygulama bağlantıyı 20 saniyede bir sınar.

**2.2.1'e güncelledikten sonra aralıklarım değişti.** Ayarlarınız hâlâ eski varsayılanlardaysa (yayınlar için 120 saniye, en uzun bekleme için 3600 saniye, bağlantı sınaması için 60 saniye), bir kez yenilerine geçtiler. Kendi seçtiğiniz bir değere dokunulmadı ve eski değerleri Settings → Monitoring içinde geri koyabilirsiniz.

### Windows'ta açılır bildirim almıyorum. Neden?
Windows Settings → System → Notifications → TT HostKit'e bakın ve Rahatsız Etme ya da Odak'ı kapatın. Sonra Settings → Notifications içindeki **Test Windows toast** düğmesine basın.

---

## 4. Canlı yayın izleme

### Bir yayını nasıl izlerim?
1. **Live** sayfasını açın. Canlı olanlar listenin en üstündedir.
2. Birine tıklayın. Video solda, sekmeler sağda oynar.

Biri canlıyken Dashboard'da, uyarıda ve her sağ tık menüsünde bir **Watch** düğmesi de görünür.

### Videonun yanındaki sekmeler nedir?
| Sekme | Ne gösterir |
|---|---|
| Chat | Yorumlar, hediyeler, takipler ve katılımlar olurken |
| Gifts | Her hediye, en yenisi başta |
| Top gifters | Uygulama bağlandığından beri hediye veren herkes; elmaslar, hediyeler ve pay ile |
| Ranking | Odanın TikTok'un kendi liderlik tablosu |
| People | Odada görülen herkes ve her birinin yaptığı |
| Guests | Yayıncıyla birlikte ekranda olanlar |
| Stats | Şu an izleyen, zirve, toplam izleyici, süre, yorumlar, hediyeler, elmaslar, hediye gönderenler, takipler, beğeniler |

### Kaydedilmiş tüm bir yayının en çok hediye gönderenlerini ve tam sayılarını nasıl görürüm?
Tekrar izlemeyi açın ve **Whole live** sekmesini seçin. Orada son sayılar, tam hediye gönderen sıralaması, hediyelerin nasıl dağıldığı, en büyük hediyeler, hediye türleri, savaşlar, oyunlar ve en aktif sohbet edenler var. **Top gifters** sekmesinde, son sıralama için **Up to this moment** yerine **Whole live** seçin.

### Top gifters neden Ranking'den farklı?
Farklı şeyleri ölçerler. **Top gifters**, uygulamanın bağlandıktan sonra gördüğü hediyelerden saydığı kendi elmas sayımıdır. **Ranking**, TikTok'un liderlik tablosudur ve TikTok'un puanlarıyla verilir; uygulama katılmadan önceki vermeleri de içerebilir. TikTok yalnızca o anki ilk birkaç kişiyi gönderir; uygulama sıralamaya girmiş herkesi tutar.

### İzleyen herkesi görebilir miyim?
Hiçbir araç her sessiz izleyiciyi listeleyemez. **People** sekmesi, TikTok'un bildirdiği herkesi listeler: sohbet eden, hediye veren, beğenen, takip eden, paylaşan, katılan ya da sıralamaya giren kişiler. Gifters, Chatters, Followed or shared, Likers veya Only watched ile süzün.

### Sohbetten birini nasıl araştırırım?
Sohbette adına tıklayın ya da sağ tıklayın. Menü profilini, Gifter profile sayfasını, yorumlarını ve hediyelerini ve Start watching seçeneğini sunar.

### Sonra dönmek için bir anı nasıl işaretlerim?
İzleyicide **Mark** düğmesine ya da **Ctrl+M** tuşlarına basın. İşaretler o yayın için öne çıkanlar olarak görünür.

### TikTok sayfalarını nasıl açarım?
**Profile** düğmesine ya da izleyicideki pusula düğmesine basın. Uygulamanın kendi tarayıcısında (**Browse** sayfası) açılır.

### Biri yayına çıktığında izleyicinin kendiliğinden açılmasını nasıl sağlarım?
Settings → Live → **Auto-open live viewer**. Bunu yalnızca bir hesap için yapmak üzere Overrides'ı kullanın.

---

## 5. Kayıt

### Kayıtların daha az yer kaplamasını nasıl sağlarım?
Settings → Live → **Make recordings smaller**. Yayın bittikten sonra uygulama kaydı seçtiğiniz düzeyde yeniden kodlar: Light, Balanced, Strong, Smallest ya da kendi sayılarınızla Custom. Bir süre işlemciyi kullanır ve daha küçük olanı tamamlanana kadar bir kayda hiç dokunmaz. Bunu yalnızca bir hesap için yapmak üzere, o hesabın Overrides → Live & recording bölümünde ayarlayın.

### Bir hesabın yalnızca son birkaç kaydını nasıl tutarım?
Settings → Live → **Recordings to keep per account**. 0 hepsini tutar. 5 olduğunda, her yeni kayıttan sonra en yeni altıncı ve daha eskiler Geri Dönüşüm Kutusu'na gider. Her hesap kendi Overrides ayarında kendi sayısına sahip olabilir.

### Bir yayını nasıl kaydederim?
İzleyicide **Record** düğmesine basın. Kayıt açıkken düğme bunu açıkça gösterir. Durdurmak için yeniden basın.

### Her yayını kendiliğinden nasıl kaydederim?
Settings → Live → **Auto-record lives**. Yalnızca bazı hesapları kaydetmek için bunu kapalı bırakın ve her hesabın **Overrides** ayarında açın.

### Kayıtlar nereye gider?
Veri klasörünüzün içindeki `Recordings\<username>`. Uygulamada: **Recordings** sayfası her hesabın her kaydını listeler ve bir hesabın kendi **Recordings** sekmesi onun kayıtlarını listeler. About → Locations klasörü gösterir.

### Kayıt için ne gerekir?
ffmpeg. Kayıt başlamazsa `winget install Gyan.FFmpeg` komutunu çalıştırın ya da yolu Settings → Live → **ffmpeg** içinde ayarlayın.

Microsoft Store kopyası ffmpeg'i kendisi hiç kurmaz (Store uygulamaları program indiremez), bu yüzden o kopyada bir kez yukarıdaki satırla kurun.

### Kayıtların diskimi doldurmasını nasıl önlerim?
1. Settings → Live → **Maximum recording length** ve **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space), belirli gün sayısından eski kayıtları kaldırabilir ya da kayıtları bir boyutun altında tutabilir.

### Kayıt yaparken uygulamayı yeniden başlatabilir miyim?
Evet. Tepsiden çıkmak ya da güncellemeden sonra yeniden başlatmak, önce kayıt dosyasını bitirir. Uygulama yeniden bağlandığında yeni bir dosya başlar ve Replay ikisini tek bir zaman çizelgesinde birleştirir.

### Her kaydı nerede görürüm?
Menüde **Recordings** sayfasını açın (Ctrl+5): her hesabın her kaydı, en yenisi başta. Ada ya da tarihe göre arayın ya da tek bir hesap seçin. **Play** onu sohbeti ve hediyeleriyle açar.

### Kaydın çalıştığını nasıl anlarım?
Recordings → **Status and missed lives**. Kart tek cümleyle **Recording**, **Armed** ya da **Not armed** der, hangi hesapların kendiliğinden kaydedildiğini ve diğerlerinin neden kaydedilmediğini listeler ve kayıt sürücüsündeki boş alanı gösterir.

### Bir kaydın asla silinmediğinden nasıl emin olurum?
**Recordings** sayfasında onu seçin ve **Keep for ever** düğmesine basın (üç nokta menüsünde ve bir hesabın Recordings sekmesinde de var). Kurallar ne derse desin hiçbir temizlik onu ya da yayınının sohbetini ve hediyelerini kaldırmaz ve "Recordings to keep per account" onu atlar. Elle silmek, önce size adıyla sorar.

### Bir yayının kaydedilmediğini nasıl anlarım?
Nedenini söyleyen bir uyarı alırsınız, örneğin disk doluydu ya da ffmpeg bulunamadı; yayın **Recordings → Status and missed lives** altında ve Dashboard'da listelenir. Yalnızca kısmen kaydedilen bir yayın da neyin eksik olduğuyla birlikte listelenir.

### Uygulama dün gece kapalıydı. Bir yayını kaçırdım mı?
Uygulama bunu bilemez, bunu söyler: kaydettiğiniz hesaplar, Recordings → Status and missed lives altında, uygulamanın kapalı olduğu zamanlarla birlikte bir "may have been missed" notu alır. Yalnızca uygulama yirmi dakika ya da daha uzun süre uzakta olduğunda not edilir ve bunun için uyarı yoktur.

### Bir kaydı telefonuma nasıl alırım?
Recordings sayfasında kaydın üç noktasına → **Send to phone…** basın ve kodu, telefon uygulamasıyla eşleşmiş ve aynı Wi-Fi'deki bir telefonla tarayın. Orada oynar ve telefonun tarayıcısı onu kaydedebilir. O kodda anahtar yoktur, bu yüzden eşleşmemiş bir telefondan önce eşleşmesi istenir. Telefon uygulaması açık olmalıdır.

---

## 6. Savaşlar ve oyunlar

### Bir savaşın skorunu nasıl görürüm?
Yayını açın. Yayıncı bir savaştayken, videonun üstünde iki skoru, kalan süreyi ve her tarafın en iyi destekçilerini gösteren bir skor çubuğu belirir. Savaş bittiğinde sonucu gösterir.

### Takım savaşları ne olacak?
Çubuk her takımı, yayıncılarının adını taşıyan tek bir taraf olarak ele alır; altında takım toplamları ve her yayıncının kendi puanları görünür. Üç ya da daha fazla yayıncı ya da takımla sıralı bir listeye dönüşür. TikTok yayıncıların adlarını bir savaş başlarken bildirir; bu yüzden savaşın ortasında katılırsanız adı bilinmeyen bir yayıncı, bir sonraki savaş başlayana kadar kimliğinin sonuyla birlikte "Host" olarak görünür.

### Çok konuklu bir yayındaki pano nedir?
Ekranda birkaç kişi olduğunda TikTok her birine puan verir. Uygulama onları videonun üstünde sıralı bir pano olarak gösterir: ekrandaki herkes, en iyisi başta, yayıncı işaretli.

### Skorlar kaydediliyor mu?
Evet, sohbetle birlikte, 1.4.0 (savaşlar) ve 1.5.0 (çok konuklu puanlar) sürümlerinden beri. Replay onları oynatılan anda gösterir ve geçmiş bir yayının **Stats** sekmesi savaşlarını ve oyunlarını listeler. Eski sürümlerin kaydettiği yayınların kayıtlı skoru yoktur.

---

## 7. Geçmiş bir yayını yeniden izleme

### Geçmiş bir yayını nasıl tekrar izlerim?
1. **Live** sayfasını açın ve hesabı seçin (çevrimdışı hesaplar canlı olanların altında listelenir).
2. **Past lives** seçin ve yayını açın: satırının sonundaki oka basın ya da çift tıklayın.
3. **Replay** sekmesi kaydı, sohbet ve hediyeler eş zamanlı akarak oynatır.

Bir kaydı **Recordings** sayfasında da açabilir ya da geçmiş herhangi bir yayına sağ tıklayıp **Replay with chat and gifts** seçebilirsiniz.

### Replay'de neler yapabilirim?
1. Videoyu oraya atlatmak için herhangi bir satıra tıklayın.
2. Zaman çizelgesini kullanın: mor kaydedilmiş kısımdır, sarı işaretler en büyük hediyelerdir, mavi katılan konuklardır, kırmızı bir savaşın başlamasını ya da bitmesini işaretler. Ne olduğunu okumak için bir işaretin yakınına gelin; hemen öncesine atlamak için tıklayın. Çubuğun altındaki anahtar renkleri adlandırır.
3. Canlıdakiyle aynı sekmeleri kullanın. Her biri yayını oynatılan andaki haliyle gösterir, bu yüzden kayıt oynadıkça Top gifters ve Ranking dolar.
4. Sohbeti türe göre süzün ya da arayın.
5. Hızı 4×'e kadar değiştirin. **Space** oynatır ve duraklatır; **Left** ve **Right** 10 saniye hareket ettirir.

### Yayın kaydedilmediyse ne olur?
Replay yine de çalışır. Sohbeti ve hediyeleri video olmadan kendi saatlerinde adım adım gösterir.

### Tüm bir yayının en çok hediye gönderenler listesi nerede?
Geçmiş yayını açın ve Replay'in yanındaki **Gifts** sekmesine tıklayın. **Top gifters** ilk tablodur. Replay'in kendisinde **Top gifters** sekmesi, oynatılan ana kadarki sıralamayı gösterir.

### Doğrudan bir hediyeye, konuğa ya da öne çıkana nasıl atlarım?
Geçmiş yayının **Gifts**, **People** ya da **Stats** sekmesinde ona çift tıklayın. Replay o anda açılır.

### Geçmiş bir yayının sayılarını nasıl görürüm?
Geçmiş yayının **Stats** sekmesi: canlı kalma süresi, zirve izleyici, yorumlar, elmaslar, tahmini kazanç, yeni takipçiler, dakika dakika bir grafik, savaşlar, oyunlar ve öne çıkanlar.

---

## 8. İnsanlar: hediye gönderenler, izleyiciler ve takipçiler

### Bir hediye gönderen hakkında her şeyi nasıl öğrenirim?
Onu herhangi bir listede sağ tıklayın ve **Gifter profile** seçin. Şunları gösterir:

1. segmenti (whale, regular, new, lapsed, one-time, occasional) ve hediye vermesinin artıp artmadığı ya da azalıp azalmadığı;
2. elmaslar, tahmini değer, sıralama ve pay, hediye verdiği yayınlar, yayın başına ortalama ve en büyük hediye;
3. bir yayında genelde ne zaman verdiği ve savaşlar sırasında ya da ekranda bir konukla ne kadar verdiği;
4. yayın yayın bir tablo ve en sevdiği hediyeler.

En üstte **All time**, 90, 30 ya da 7 gün ya da **One live** seçin; her sayı buna uyar.

### En büyük destekçilerimin kim olduğunu nasıl görürüm?
Analytics → Gifters → **Gifters**, her hediye göndereni segment ve eğilimle listeler; segmente göre süzün ya da ada göre arayın. Gifters → **Supporters**, hediye veren ya da sohbet eden herkesi listeler.

### Kimin daha çok verdiğini ve kimin uzaklaştığını nasıl görürüm?
Analytics → Gifters → Gifters içinde **Rising**, **Slipping away** ve **New gifters** listeleri ile **Who comes back** var: her yayının ilk kez hediye verenlerinden kaçı yeniden verdi.

### Gelmeyi bırakan destekçileri nasıl bulurum?
Analytics → Gifters → Supporters → **Gone quiet**, son yayınlarınızı kaçıran en iyi destekçileri listeler. Kaç yayın olacağını Settings → Insights & clips → **Gone quiet after** içinde ayarlayın.

### Bir izleyici hakkında özel bir notu nasıl tutarım?
Analytics → Gifters → Supporters → izleyiciyi açın ve not kutusuna yazın. Notlar, Settings → Phone app içindeki **Show notes about viewers in the phone app** seçeneğini açmadıkça bilgisayarınızda kalır; açarsanız telefon uygulamasıyla eşleşmiş herkes onları okuyabilir. Kutu hangisi olduğunu söyler: "Private note (only on this PC)" ya da eşleşmiş kişilerin okuyabileceği bir not.

### Bir hesabın takipçilerini ve takip ettiklerini nasıl görürüm?
Hesabı açın ve **Followers** ya da **Following** seçin. Liste 100'er kişi gösterir ve **Show more** vardır; **Search** listenin tamamına ulaşır. **No longer listed** ayrılanları gösterir.

### Takipçileri bir elektronik tabloya nasıl aktarırım?
Hesabı açın → Followers (ya da Following) → **Export CSV**.

### Takipçi listesi neden profilin söylediğinden daha az kişi içeriyor?
TikTok büyük bir listenin yalnızca bir kısmını verir ve her seferinde farklı bir kısmını. Uygulama kendisine verilen herkesi tutar. Bu nedenle listenin neredeyse tamamı gelmedikçe hiç kimse "no longer listed" olarak işaretlenmez.

### Birinin TikTok profilini nasıl açarım?
Ona sağ tıklayın ve **View profile** (uygulamanın içinde) ya da **Open profile in web browser** seçin. Bir takipçiye ya da sıralamadaki bir izleyiciye çift tıklamak aynısını yapar.

### Bir kişinin söylediği ya da gönderdiği her şeyi nasıl görürüm?
Ona sağ tıklayın ve **Find their comments and gifts** seçin. Search, kaydedilmiş her yayında o kişi üzerinde açılır.

---

## 9. Yayıncılar için sayılar

Buradaki her şey, uygulamanın bağlı olduğu yayınlardan hesaplanır. Kendi sayılarınızı almak için kendi hesabınızı izleyin.

### Yayınlarımın genel olarak nasıl gittiğini nasıl görürüm?
Analytics → Host → **Scorecard**. Çıkarımları sade cümlelerle, son dönemle öncesi arasındaki değişimle birlikte sekiz temel sayıyı, dokuz ölçü arasında geçiş yapabileceğiniz yayın yayın bir grafiği, tek tabloda her yayını, izleyici sadakatini ve savaş sicilinizi verir.

### Bir yayının raporunu nasıl görürüm?
Analytics → Host → **Broadcasts** → yayına tıklayın; raporu altında görünür. Ya da Live → Past lives içinden açın.

### Aldığım hediyeleri nasıl görürüm?
Analytics → Gifters → **Gifts**: toplamlar ve değer, en çok hediye gönderenler, hediye türleri, en büyük hediyeler, hediye boyutları, hediyelerin geliş zamanı, seriler ve hediye gönderen segmentleri.

### Hangi yayının ya da gönderinin takipçi getirdiğini nasıl görürüm?
Analytics → Audience → **Followers**. Her kazanç ya da kayıp, ondan önceki son yayına ya da gönderiye yazılır. Takipçi listesi günde yaklaşık bir kez yeniden okunur; bu yüzden bir değişiklik yalnızca o süre içinde bilinir.

### Bir gönderinin nasıl gittiğini nasıl görürüm?
Analytics → **Posts**. Scoreboard her gönderiyi olağan düzeyinizle karşılaştırır ve **Post by post** tek bir gönderinin eğrisini gösterir. Görüntülemeler ve beğeniler zaman içinde örneklenir, bu yüzden eğriler başladığınız günden itibaren oluşur.

### Hangi konukların işe yaradığını nasıl görürüm?
Analytics → Audience → **Guests**, her konuğun ekranda kalma süresini aynı yayının geri kalanıyla karşılaştırır ve izlediğiniz yayıncılar arasında paylaşılan izleyici kitlesini gösterir.

### Yayına çıkmak için en iyi zamanımı nasıl bulurum?
Analytics → Host → **Best times**: haftalık-saatlik bir ısı haritası. Bir saatin sayılması için en az 10 dakikalık yayın süresi gerekir.

### Kendi yayınımda yayın yardımcısını nasıl kullanırım?
Analytics içinde **Co-pilot** düğmesine ya da izleyicideki göz düğmesine basın. Küçük bir pencere üstte kalır ve yanıtlanmamış soruları, dönen destekçileri, ilk kez sohbet edenleri ve hedefinizi gösterir. Bir soruyu yanıtladıktan sonra ona tıklayın. Hedefinizi Settings → **Live co-pilot** içinde ayarlayın.

### Haftalık özeti nasıl alırım?
Analytics içinde **Weekly digest** düğmesine basarak onu hemen oluşturun. Ayrıca Settings → **Weekly digest** içindeki gün ve saatte de oluşturulur ve başlık telefonunuza gidebilir.

---

## 10. Arama

### Kaydedilmiş herhangi bir yayında bir yorumu, hediyeyi ya da kişiyi nasıl bulurum?
**Search** sayfasını açın. Kelimeler yazın, sonra daraltın:

1. türe göre: chat, gifts, follows, guests veya battles;
2. hesaba ve döneme göre;
3. kişiye göre (**From**);
4. hediye boyutuna göre (**Gifts from N diamonds**).

O anı tam olarak tekrar izlemek için bir sonuca çift tıklayın. **Export CSV** sonuçları kaydeder.

### Tüm yayınlarım arasında en büyük hediyeleri nasıl bulurum?
Search → **Gifts** → **Gifts from 500 diamonds** (ya da herhangi bir boyut) ayarlayın.

### Söylenenleri değil, uygulamanın fark ettiklerini nasıl ararım?
**Activity** sayfasını açın ve süzgeçlerini ve arama kutusunu kullanın. **Replay this moment of the live** için bir girişe sağ tıklayın.

### Bir hesaba ya da sayfaya hızla nasıl atlarım?
**Ctrl+K** tuşlarına basın ve yazın. Hesapları, izleyicileri, takipçileri, sayfaları ve eylemleri bulur.

---

## 11. Gönderiler ve hikâyeler

### Yeni gönderileri kendiliğinden nasıl kaydederim?
Varsayılan olarak açıktır: Settings → Posts → **Auto-download new posts** ve **Auto-download stories**. Hikâyeler 24 saat sonra kaybolur, bu yüzden bulunan her hikâye kaydedilir.

### Hesabı eklemeden önce var olan gönderileri nasıl kaydederim?
Hesabı eklemeden önce Settings → Posts → **Download existing posts at first check**. Zaten eklenmiş bir hesap için herhangi bir gönderiye sağ tıklayın ve **Download all not yet saved** seçin.

### Bir gönderiyi nasıl kaydeder ya da açarım?
Ona sağ tıklayın: **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** ve **Copy link**.

### Bir gönderiyi uygulamanın içinde nasıl izlerim?
**Browse** sayfasını açın, hesabı seçin ve bir videoya tıklayın. Sağdaki panelde oynar.

### Kayıtlı gönderiler nerede?
Veri klasörünüzdeki `Downloads\<username>` ya da hesabın **Posts & stories** sekmesi.

### Bir gönderi olağan düzeyime kıyasla nasıl gitti?
Analytics → Posts → **Scoreboard**, her gönderiyi görüntülemeleri, beğenileri ve beğeni oranıyla, ve 1 saat, 24 saat ve 7 gün sonraki görüntülemeleriyle listeler; her biri üstünde, altında ya da olağan olarak işaretlenir. Olağan düzeyiniz, hesabın aynı yaştaki en son 20 diğer gönderisinin ortanca değeridir. Bkz. [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Bir gönderi neden 1 saat ya da 24 saat sonraki görüntülemeleri yerine – gösteriyor?
Uygulama her yeni gönderinin görüntülemelerini yaklaşık saatte bir not eder ve sayıyı o anın çevresindeki iki okuma arasında hesaplar. O sırada çalışmıyorsa ya da hesabı eklediğinizde gönderi zaten eskiyse, yeterince yakın okuma yoktur; bu yüzden – gösterir ve tahmin yürütmez.

### Neden hiçbir şey üstünde ya da altında olarak işaretlenmiyor?
Bir gönderi, aynı yaşta bir okuması olan en az 5 diğer gönderiyle karşılaştırılır. Hesapta o kadar gönderi olana kadar skor tablosu sayıları hüküm vermeden gösterir. Buradaki 5'i Settings → Goals & reports → Analytics içinde değiştirin.

### Bir gönderi hâlâ büyüyor mu, yoksa bitti mi?
Analytics → Posts → **Growth**. Bir gönderinin son 24 saatlik okumaları görüntülemelerine yüzde 2'den azını eklediyse gönderi bitmiştir. Görünüm ayrıca biten gönderilerin görüntülemelerinin yüzde 95'ine ulaşmasının ne kadar sürdüğünü ve en yeni gönderilerin her biri için bir eğri gösterir.

### "Gönderi parlıyor" uyarısı nedir?
1 saat ile 3 gün arasındaki bir gönderi, gönderilerinizin aynı yaşta genelde aldığı görüntülemenin en az 3 katına sahip. Gönderi başına bir kez, bilgisayarda ve telefonda haber verilir. Bunu ya da yalnızca bir hesap için Settings → Notifications → **A post is taking off** içinde kapatın. Buradaki 3'ü Settings → Goals & reports → Analytics → **Posts: taking off means** içinde değiştirin.

### Paylaşım için en iyi zaman ne zaman?
Analytics → Posts → **Best time to post**, haftanın gününü ve paylaşım saatini 24 saatteki görüntülemelerle karşılaştırır. En iyi gün ya da saat, yalnızca en az ikisinin 3'er gönderisi olduğunda adlandırılır; ondan önce "not enough posts yet" der. Şimdiye kadar neyin iyi gittiğini gösterir, nedenini değil.

---

## 12. Klipler, reel'ler ve dışa aktarmalar

### Bir yayından nasıl klip keserim?
Analytics → Host → Broadcasts → yayını seçin → bir öne çıkanın yanındaki **Clip** düğmesine basın. Yayın kaydedilmiş olmalıdır. Giriş ve çıkış süresini Settings → Insights & clips içinde ayarlayın.

### Altyazılı klipler söylediklerimi mi kullanır?
Hayır. Bir tekrar izlemede **Clip with captions…**, o bölümün kayıtlı sohbetini, en çok on dakikaya kadar, görüntüye işler. Uygulamada konuşmadan metne yoktur. Bir kayıt ve ffmpeg gerekir.

### Bir öne çıkanlar reel'i nasıl yaparım?
Analytics → Host → Broadcasts → yayını seçin → **Highlight reel**. En iyi anları tek bir dikey videoya keser. Uzunluğunu ve altyazılarını Settings → Insights & clips içinde ayarlayın.

### Bir yayından neleri dışa aktarabilirim?
Analytics → Host → Broadcasts → **Export**: yayın raporu (HTML), bir bölüm listesi, öne çıkan işaretleri (CSV), DaVinci Resolve işaretleri (EDL), altyazı olarak sohbet (SRT) ve sohbet ile hediyeler (CSV).

### Bir listeyi nasıl dışa aktarırım?
Uygulamadaki herhangi bir listeye ya da tabloya sağ tıklayın ve **Export this list (CSV)** seçin. "Show more" arkasındaki satırlar dahil listenin tamamı kaydedilir. **Copy this list** onu panoya koyar, elektronik tabloya yapıştırmaya hazır. Top gifters, Ranking, People ve Whole live tablolarında ayrıca bir **Export** düğmesi vardır.

### Bir tekrar izlemenin sohbetini ve hediyelerini nasıl dışa aktarırım?
Replay'de Chat listesine ya da Gifts listesine sağ tıklayın → **Export this list (CSV)**. Her satırda yayına göre zaman, tarih ve saat, kim, ne ve elmaslar bulunur. Chat listesi, süzgecinin ve aramasının gösterdiğini dışa aktarır.

### Dışa aktarmalar nereye gider?
Veri klasörünüzdeki `Exports` klasörü. Bir dışa aktarma bittiğinde uygulama klasörü açar.

---

## 13. Uygulamada gezinme

### Sağ tık ne yapar?
| Sağ tıklanan | Elde ettiğiniz |
|---|---|
| Bir hesap | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Bir kişi | View profile, open in web browser, copy username, Gifter profile, supporter history, their comments and gifts, start watching |
| Geçmiş bir yayın | Replay, numbers, gifts, people, own window, exports, show the recording |
| Bir kayıt | Play with chat and gifts, your video player, show in folder, send to phone, keep for ever, delete |
| Bir etkinlik girişi | Replay that moment, the live's gifts and people, open the post or file, plus the person and the account |
| Bir gönderi ya da kayıt | Open, save, download, show in folder |

### Satır sonundaki ok ve üç nokta nedir?
Ok satırı açar: kaydı oynatır, yayını açar ya da o ana atlar. Çift tıklama ve Enter aynısını yapar. Üç nokta satırın menüsünü açar, sağ tıklamanın açtığıyla aynıdır. Tek tık yalnızca satırı seçer. Replay'in sohbet ve hediye listelerinde tek tık o ana atlar.

### Klavye kısayolları nelerdir?
| Tuşlar | Yaptığı |
|---|---|
| Ctrl+K | Her şeye atla |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (menü yukarıdan başlayarak) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (About sayfasında da bir düğme) |
| F5 | Her hesabı şimdi kontrol et |
| Ctrl+M | Bir yayında bu anı işaretle |
| Space, Left, Right | Replay'de: oynat ya da duraklat, 10 saniye geri ya da ileri |
| Ctrl+W | Pencereyi gizle |
| Esc | Bir Replay ya da profil penceresini kapat |

### Tepsi menüsünde ne var?
Tepsi simgesine sağ tıklayın: uygulamayı aç, kim canlı, son gönderiler, hepsini şimdi kontrol et, izlemeyi duraklat, rahatsız etme, indirilenleri aç, ayarlar, dil ve çık.

### Bir liste 100 kişide duruyor. Geri kalanını nasıl görürüm?
Sonraki 100 için listenin altındaki **Show more** düğmesine basın.

### Bir listeyi nasıl sıralarım?
Bir sütun başlığına tıklayın. Tersine çevirmek için yeniden, özgün sıraya dönmek için üçüncü kez tıklayın. "Show more" arkasındaki satırlar dahil listenin tamamı sıralanır.

### Bir sütunu ya da paneli nasıl genişletirim?
Bir sütun başlığının kenarını sürükleyin; sığdırmak için çift tıklayın. Yeniden boyutlandırmak için iki panel arasındaki boşluğu (liste ve açtığı şey) sürükleyin; uygulama bıraktığınız yeri hatırlar.

### Bir sayının arkasında ne olduğunu nasıl görürüm?
Satıra sağ tıklayın → **Details**. Bir kişide: gösterilen yayında ya da yayınlarda onun her hediyesi, yorumu ve takibi. Bir hediye türünde: kimin gönderdiği. Bir hediye boyutu bandında, bir öne çıkanda ya da bir savaşta: içindeki her şey. O anı oynatmak için Details içindeki bir satıra çift tıklayın.

---

## 14. Depolama, temizlik ve gizlilik

### Dosyalarım nerede?
About → Locations her klasörü listeler. Varsayılan veri klasörü `%LOCALAPPDATA%\TTHostKit\Data`; onu Settings → Storage içinde değiştirin. Ayarlar `%APPDATA%\TTHostKit\settings.json` içinde durur.

### Nasıl yer açarım?
1. About → **Manage data** sayfasını açın (ya da Ctrl+K ve "manage" yazın).
2. Bir veri türünü işaretleyin ve ne kadar eski olabileceğini söyleyin. Kayıtların kaplayacağı alana da bir üst sınır koyabilirsiniz.
3. **Would be removed** bölümünü okuyun, sonra **Clean up now** düğmesine basın.

Dosyalar Geri Dönüşüm Kutusu'na gider. Geçici dosyalar, günlükler ve veritabanı girişleri kalıcı olarak silinir. Yazılmakta olan dosyalara asla dokunulmaz.

### Kendiliğinden nasıl temizlerim?
**Manage data** içinde kuralları ayarlayın, **Save these rules** düğmesine basın ve **Automatic clean-up** seçeneğini açın. Siz açana kadar kapalıdır ve yalnızca kayıtlı kurallarınızın söylediğini kaldırır.

### Yalnızca bir hesabı nasıl temizlerim?
Manage data içinde **Apply to** altından hesabı seçin.

### Kayıtlı sohbetleri nasıl silerim?
Hesabı açın → **Chat logs**, bir ya da daha fazlasını seçin ve Delete'e basın ya da eskileri ya da hepsini kaldırmak için menüyü kullanın. Geri Dönüşüm Kutusu'na giderler. Bir yayının sohbetini kaldırmak onu Replay'den, Search'ten ve Analytics'ten kaldırır.

### Bir izleyici verilerini kaldırmamı istedi. Bunu nasıl yaparım?
1. Onu herhangi bir listede (sohbet, hediye gönderenler, destekçiler, takipçiler, konuklar, arama sonuçları) sağ tıklayın ya da satırındaki üç noktaya basın ve **Erase this person's data…** seçin.
2. Uygulamanın onun hakkında tuttuklarını okuyun: sohbet satırları ve hediyeleri, konuk listelerindeki ve sıralamalardaki yeri, takipçi listesi girişi, onunla ilgili notunuz ve önceki sürümleri, kayıtlı resmi.
3. **Erase** düğmesine basın.

Geri Dönüşüm Kutusu'na taşınmaz, kalıcı olarak silinir. Diğer herkesin satırları olduğu gibi kalır. Kutu bir yayının hâlâ sürdüğünü söylüyorsa, o yayın bittikten sonra yeniden silin: çalışan bir yayının sohbetine dokunulmaz.

**Do not store this person again** sizin için işaretlidir. Bununla uygulama onu sonraki her yayından, listeden ve uyarıdan çıkarır. Onu tanımak için adını değil, TikTok kimliğinin karıştırılmış bir işaretini tutar. Bir yayın sürerken yine de yayın izleyicisinde görünür; bunun hiçbiri kaydedilmez.

### Bir kişiyi sildiğimde ne kalır?
1. Kayıtlar, klipler, ekran görüntüleri ve kartlar. Bir videodan ya da resimden tek bir kişi çıkarılamaz; onu gösteriyorsa dosyayı silin.
2. Dışa aktardığınız dosyalar. Kutu, `Exports` içinde kaç dosyanın onun adını taşıdığını söyler.
3. Başkalarının sohbette onun hakkında yazdıkları.
4. Bir yayının toplamları, örneğin elmasları ve yorumları. Bunlar düz sayılardır.
5. Zaten gönderilmiş her şey: bir rapor, bir Discord ya da Telegram uyarısı, başka bir bilgisayar için yapılmış bir dosya.

`Backups` içindeki veritabanı kopyaları da temizlenir: günlük olanlar ve başka bir bilgisayardan dosya içe aktardığınızda tutulanlar (adlarında "before-import" ya da "replaced" olanlar).

Bir kişi TikTok kimliğiyle bulunur, bu yüzden aynı görünen ada sahip başka biri asla etkilenmez. İzlediğiniz bir hesap bu yolla silinmez: bunun yerine [hesabı kaldırın](#how-do-i-stop-watching-an-account).

### Silinen bir kişiyi yeniden nasıl saklarım?
Ona sağ tıklayın (içinde bulunduğu bir yayının izleyicisinde) ve **Store this person's data again…** seçin. Silinenler geri gelmez.

### Her yayın için ne kaydedilir?
Her yorum, hediye, takip ve paylaşım; kişi başına beğeniler; konuk değişiklikleri; savaş ve oyun skorları; TikTok'un sıralaması; zaman içinde izleyici sayısı; ve odada görülen herkes. Tek tek katılan kişiler, Settings → Live → **Log viewer joins** seçeneğini açmadıkça kaydedilmez.

### Bilgisayarımdan bir şey çıkıyor mu?
Yalnızca şunlar:

1. TikTok'a istekler;
2. katılınan bir yayının kullanıcı adı, canlı sohbet kitaplığının sohbeti açmak için kullandığı imzalama hizmetine (Euler Stream);
3. güncelleme kontrolleri için GitHub'a istekler ve uygulama ya da indirme araçları güncellenirken Python paket dizinine istekler;
4. ntfy'ye göndermeyi seçtiğiniz uyarılar;
5. kendi Discord kanalınıza ya da Telegram sohbetinize göndermeyi seçtiğiniz uyarılar. İkisi de siz kurana kadar kapalıdır.

Telemetri yoktur. Telefon uygulamasını kendi bilgisayarınız kendi ağınıza sunar ve internete hiçbir şey göndermez. Bir rapor, bir teşekkür listesi ya da başka bir bilgisayar için bir dosya, yalnızca siz gönderdiğinizde çıkar. Tam açıklama [gizlilik sayfasındadır](https://tthostkit.github.io/privacy.html).

### Her şeyi yeni bir bilgisayara nasıl taşırım?
Settings → Storage → Move to another PC. Eski bilgisayarda bir dosya yapın, onu kopyalayın, yenisinde içe aktarın ve yeniden başlatın. Bir kez kopyalar; bir eşitleme değildir.

### İçe aktarma, bilgisayardakilerle birleşir mi?
Hayır. Oradaki hesapların, yayınların, gönderilerin, etkinliğin ve insanların yerini alır; önce eski veritabanının bir kopyasını Backups içinde tutar. Orada zaten bulunan kayıtlar, sohbet dosyaları ve gönderiler asla silinmez ya da üzerine yazılmaz.

### Taşıdığım dosyanın içinde ne var ve özel mi?
Veritabanı, ayarlarınız, izlenen hesapların resimleri ve işaretlediğiniz şeyler: sohbet, gönderiler, kayıtlar. Parolasız, sıradan bir zip dosyasıdır ve başkalarının adlarını, yorumlarını ve hediyelerini ve izleyiciler hakkındaki notlarınızı içerir. Onu özel tutun ve taşımadan sonra silin. Telefon eşleştirme anahtarınız, telefon uygulamasının ayarları ve bağlanabilecek kişilerin listesi asla içinde değildir; uyarı anahtarları yalnızca işaretlerseniz girer. Bir dosyayı içe aktarmak, o bilgisayarın telefon eşleştirmelerini olduğu gibi bırakır.

---

## 15. Güncellemeler

### Uygulamayı nasıl güncellerim?
About → **Check for updates**, sonra **Install update**. Verileriniz ve ayarlarınız korunur. Uygulama kendiliğinden de kontrol edebilir: Settings → Updates.

### Bir güncellemenin gerçeği olduğunu nasıl bilirim?
Uygulama bunu sizin için kontrol eder. Her sürümün sağlama toplamları listesi projenin anahtarıyla imzalanır; uygulama listesi onunla imzalanmamış bir güncellemeyi reddeder, sonra indirileni listeye göre kontrol eder. İki kontrolden biri başarısız olursa hiçbir şey kurulmaz. Bu 2.2.0 sürümüyle başlar: eski sürümler yalnızca sağlama toplamını kontrol eder. Kendiniz indirdiğiniz yükleyici dosyası hiçbir şeyle kontrol edilmez; onu elle `SHA256SUMS.txt` ile karşılaştırabilirsiniz. Bkz. [Updating](updating.md).

### İndirme araçlarını nasıl güncellerim?
About → **Update download tools**. TikTok sitesini değiştirdikten sonra ortaya çıkan sorunların çoğunu bu çözer.

### Microsoft Store'dan kurdum. Nasıl güncellenir?
Her Store uygulaması gibi Store tarafından. Store kopyasında uygulamanın kendi güncelleme kontrolü ve indirme araçlarının (yt-dlp, gallery-dl) güncellemeleri kapalıdır ve About **Updates come from the Microsoft Store** der: Store kuralları bir uygulamanın yeni kod indirmesine izin vermez ve bir Store uygulamasının dosyaları değiştirilemez. Yeni indirme araçları her Store güncellemesiyle gelir.

### Store kopyasıyla bu web sitesinden gelen kopya arasında geçiş yapabilir miyim?
Evet. İkisi de ayarları, kayıtları ve istatistikleri aynı klasörlerde tutar, bu yüzden biri diğerinin kaydettiğini bulur. Store kopyasını kaldırmak onları silmez. Store kopyası Microsoft tarafından imzalanır, bu yüzden kurarken Windows mavi uyarı göstermez.

### Neyin değiştiğini nasıl görürüm?
[Değişiklik günlüğünü](../CHANGELOG.md) ya da [sürümler sayfasını](https://github.com/tthostkit/tthostkit/releases) okuyun.

---

## 16. Bir şey ters gittiğinde

### Her şeyin çalıştığını nasıl kontrol ederim?
About → **Test with TikTok**. Her hesabı kontrol eder, biri canlıysa bir yayına bağlanır ve kısa bir süre kaydeder. TikTok'a ulaşılabilir olması gerekir.

### Kenar çubuğu Offline diyor. Ne yapmalıyım?
TikTok'a ulaşılamıyor. VPN'inizi bağlayın ya da proxy'nizi kontrol edin. Uygulama kendiliğinden yeniden dener ve TikTok yanıt verdiğinde devam eder.

### TikTok kontrolleri sınırlıyor diyor. Bu ne demek?
TikTok şimdilik veri olmadan yanıt veriyor; genellikle bağlantınızdan çok fazla istek geldiği için. Uygulama bu kontrolleri her seferinde daha uzun süre dinlendirir ve kendiliğinden yeniden dener. Yayınlar, sohbet ve kayıt genelde çalışmaya devam eder. Settings → Monitoring içinde kontrol sürelerini yükseltmek yardımcı olur.

### Bir konuk sayı olarak görünüyor. Neden?
TikTok konukları kullanıcı kimliği olarak gönderir. Ad, onlar sohbet edince, beğenince ya da sıralamaya girince dolar ve sonraki yayınlar için hatırlanır.

### Uygulamanın ne yaptığını nerede görürüm?
About → **Open logs** ya da her yerden **Ctrl+Shift+G**. Dosyalar veri klasörünüzdeki `Logs` içindedir; About'taki **Open log folder** onu açar.

### Ayarlarımı nasıl sıfırlarım?
Uygulamayı kapatın, `%APPDATA%\TTHostKit\settings.json` dosyasını yeniden adlandırın ve uygulamayı yeniden başlatın. Verilerinize dokunulmaz.

### Bir sorunu nerede bildiririm?
About'taki sürümle, ne yaptığınızla, ne olduğuyla ve günlüğün son satırlarıyla [bir sorun açın](https://github.com/tthostkit/tthostkit/issues/new/choose). Herkese açık olmasını istemediğiniz kullanıcı adlarını çıkarın. Daha fazla çözüm [Troubleshooting](troubleshooting.md) içindedir.

---

## 17. Uygulama hakkında

### Gizli hesapları izleyebilir mi?
Hayır. Gizli bir hesap gizli olarak bildirilir ve onun hakkında hiçbir şey okunamaz.

### Para rakamı kesin mi?
Hayır. Elmasları sizin belirlediğiniz değerle çarpar, tahmin olarak. TikTok'un bir yayıncıya ödemesi farklıdır.

### Sayılar bütün bir yayını kapsıyor mu?
Uygulamanın bağlıyken gördüklerini kapsar. Katılmadan önceki ya da bağlantısı kesikken olan her şey eksiktir.

### Bu TikTok ile bağlantılı mı?
Hayır. Bağımsız bir araçtır. Sorumlu kullanın ve yayıncıların haklarına ve gizliliğine saygı gösterin.

---

## 18. Yakalama ve paylaşma

### Uygulamanın ekran görüntüsünü nasıl alırım?
Uygulamanın herhangi bir penceresinde **Ctrl+Shift+S** tuşlarına basın ya da kenar çubuğunun altındaki **Capture** → **Screenshot** seçin. Öndeki pencere `Screenshots/<account>` içine PNG olarak kaydedilir ve panoya kopyalanır.

### Uygulamayı sesle nasıl kaydederim?
**Ctrl+Shift+R** tuşlarına basın ya da Capture → **Record** seçin. Başlık çubuğunun üstünde zamanlayıcılı ve durdurma düğmeli küçük kırmızı bir rozet belirir; kayıtta yer almaz. Bitirmek için kısayola ya da durdurma düğmesine yeniden basın. MP4, ekran görüntülerinin yanına kaydedilir. Ses, bilgisayarın o sırada çaldığı şeydir; Capture → **Record sound** ile kapatın.

### TikTok'un biçiminde nasıl kaydederim?
Capture → **Recording shape** → 9:16. Çerçeveyi dolduran bir görüntü için önce **Presentation mode** seçeneğini açın.

### Sunum modu nedir?
Capture → **Presentation mode** ya da **Ctrl+Shift+P**. Kenar çubuğu gider, metin büyür ve pencere 9:16 olur; bu yüzden bir kayıt baştan TikTok biçimindedir ve telefonda okunur. **Esc** ondan çıkar.

### Yalnızca tek bir paneli nasıl yakalarım?
Herhangi bir panoya (Top gifters, bir grafik, karne) sağ tıklayın → **Save as image** ya da **Record this**. Ekrandaki başka hiçbir şey sonuçta yer almaz.

### En çok hediye gönderenlerim için nasıl teşekkür kartı yaparım?
Analytics → Host → Broadcasts → yayını seçin → **Export** → **Share card** → **Top gifters card**. Resim kaydedilir, bir önizlemede gösterilir ve hazırlanmış bir açıklamayla birlikte panoya kopyalanır. Hediye gönderenler profil resimleriyle görünür.

### Başka hangi kartlar var?
**Battle result**, **Live recap** ve **Milestone** (bir takipçi dönüm noktası ya da yeni bir zirve izleyici rekoru). **Animated card** kısa videolar yapar: bir sıralama yarışı, bir elmas sayacı ve bir savaş skoru tekrarı.

### Bir gönderi için her şeyi tek seferde nasıl alırım?
Export → **End-of-live pack**. Özet kartı, en çok hediye gönderenler kartı, açıklamalar ve yayın kaydedildiyse öne çıkanlar reel'iyle tek bir klasör.

### Kartların boyutunu nasıl değiştiririm?
Settings → Capture → **Card size**: TikTok, Reels ve Shorts için 9:16, bir akış gönderisi için 1:1, YouTube için 16:9.

### Renklerimi ve imzamı her şeye nasıl koyarım?
Settings → Capture → **Brand kit**: iki renk, editör imzanız ve açıklamalar için etiketler. Her hesabın kendine ait olabilir (Accounts → hesap → kendi ayarları). O yayıncının ekran görüntüleri, panel resimleri ve kayıtları, yayıncının resmi, kullanıcı adı ve sizin imzanızla ince bir şerit alır.

### TikTok güvenli bölge kılavuzu nedir?
Dikey bir videoda TikTok'un kendi düğmelerinin ve açıklamasının nerede durduğunu işaretler. Capture menüsünden ya da bir kart önizlemesinde açın. Yalnızca bir kılavuzdur ve kayıtlı bir dosyada asla yer almaz. Bölgeler yaklaşıktır: TikTok kesin rakamlar yayımlamaz.

### Bir yayında az önce olan anı nasıl kaydederim?
**Ctrl+Shift+L** tuşlarına basın (Capture → **Save the last 30 seconds**). Zaten çalışan kayıttan son 30 saniyeyi `Clips/<account>` içine keser. Yayının kaydediliyor olması gerekir; değilse uygulama bunu söyler. Uzunluk Settings → Capture içindedir.

### Hediye gönderenlerin resimleri nereden geliyor?
Uygulama her hediye gönderenin resmini hediyesi geldiğinde kaydeder. 1.9.0 sürümünden önce kaydedilen yayınlar için o zamanki TikTok bağlantısını dener; bu bağlantıların süresi birkaç gün sonra dolar, bu yüzden daha eski hediye gönderenler bir baş harf gösterebilir.

---

## 19. Analizler ve raporlar

### Analytics sayfası nasıl düzenlenmiş?
Üstte altı mercek: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** ve **Reports**; her birinin altında kendi görünümleri var. Her görünüm aynı biçimdedir: soru, bir iki cümlelik yanıt, başlık sayıları, bir grafik, sonra tablolar.

### Analytics'te nereden başlarım?
Bir mercek seçin. Bir **Summary** ile açılır: o merceğin başlık yanıtları, bir grafik ve her görünüm, ne dediğiyle birlikte listelenir. Bir görünümü tam okumak için **See more** ya da **Open** düğmesine basın.

### Küçük bir pencerede bazı Analytics düğmeleri eksik. Nereye gittiler?
Çubuğun sonundaki **More** içine (karşılaştır, bir elmasın değeri, Goal), sekmeler sekme sırasının sonundaki **More views** içine ve mercekler **More lenses** içine. Hiçbir şey kaldırılmaz: pencereyi genişletin, sıraya geri dönerler.

### Bir dönemi nasıl inceler ya da ikisini karşılaştırırım?
Dönemi merceklerin yanından seçin (tüm zaman, son 7, 30 ya da 90 gün, bu ay, geçen ay, bu yıl ya da herhangi iki tarih için **Custom dates…**). **Compared with the period before**, her sayının hemen önceki döneme göre değişimini ekler. Sayfadaki her görünüm ikisine de uyar.

### Bir dönem boyunca hediye vermeyi, bir hesap ya da hepsi için nasıl görürüm?
Analytics → Gifters → **Over time**. Dönemi çubuktan seçin. Gün, hafta ya da ay olarak elmasları, değeri, hediyeleri ve hediye gönderenleri (**Steps** kesimi değiştirir), her adımın en çok hediye göndereni ve dönem boyunca kimin verdiğini alırsınız. **All accounts together** her hesabı toplar ve alttaki iki tablo eklediğiniz her hesabı yan yana koyar. Her yayına bağlıyken uygulamanın gördüğü hediyeleri sayar.

### Bir elmasın değerini nasıl ayarlarım?
Analytics çubuğundaki elmas değeri düğmesine tıklayın (dar bir pencerede **More** altındadır). Değeri ve para birimi simgesini, her hesap için ya da yalnızca gösterilen hesap için ayarlayın. Aynı ikisi Settings → Insights & clips içinde de var. Uygulamadaki her para rakamı bunları kullanır. Bir tahmindir: TikTok'un gerçek ödemesi değişir.

### Aylık bir hedefi nasıl ayarlarım?
Analytics → **Goal**. Ay için elmasları ve yeni takipçileri ayarlayın. Overview → **Goals** sonra nerede olduğunuzu, bu hızla ayın nerede biteceğini ve kaç yayın daha gerektiğini gösterir.

### Kimi geri kazanmaya çalışmalıyım?
Analytics → Gifters → **Win back**: son üç yayını ya da daha fazlasını kaçırmış düzenli hediye gönderenler, eskiden verdiklerine göre sıralı. **Lifecycle**, hediye gönderenlerin ne kadar kaldığını ve ne zaman bırakma eğiliminde olduklarını gösterir.

### Hediyeler ne zaman geliyor ve savaşların değeri nedir?
Gifters → **Gift timing**, bir yayının en iyi kısmını ve savaşlar sırasında ya da ekranda bir konukla ne kadar geldiğini gösterir. Host → **Battles**, savaş içindeki ve dışındaki dakika başına elmasları rakibe göre karşılaştırır ve yalnızca savaşlarda hediye veren hediye gönderenleri listeler.

### İzleyici kitlem büyüyor mu, yoksa dağılıyor mu?
Audience → **Loyalty**: bir haftada ilk kez görülen insanlardan kaçı sonraki haftalarda geri geldi. **Funnel**, kaç izleyicinin sohbet ettiğini, takip ettiğini ve hediye verdiğini gösterir. **New followers**, takip eden kaç kişinin geri geldiğini gösterir.

### Neyi tekrarlamalıyım ve ne kadar yayında kalmalıyım?
Host → **What to repeat**, yayınlarınızı güne, günün saatine, uzunluğa ve bir savaş ya da konuk olup olmadığına göre sıralar. **Length**, dakika başına elmasların nerede düştüğünü gösterir.

### İnsanlar sohbette ne konuşuyor?
Host → **Chat topics**: en çok kullanılan kelimeler (en az iki kişi tarafından) ve sorulan sorular, bir önceki döneme göre yükselenlerle birlikte.

### Birkaç yayıncıyı nasıl karşılaştırırım?
Reports → **Hosts side by side**: izlenen her yayıncı için aynı ölçülerde bir satır, her birinin kendi elmas değeriyle.

### Göndermek için nasıl rapor alırım?
Bir dönem için: Reports → **Make the report**, çubuktaki hesap ve dönem için tek sayfalık bir rapor açar; **Save as PDF** onu PDF olarak kaydeder. Aylık bir rapor da her ayın başında kendiliğinden yapılır (Settings → Goals & reports). Bir yayın için bkz. [Yayıncıya bir yayının raporunu nasıl gönderirim?](#how-do-i-send-the-host-a-report-of-one-live)

### Olağandışı yayınlarla ilgili uyarılar nedir?
Bir yayından sonra uygulama, yayının rekor olup olmadığını, olağan düzeyinizin çok altında kalıp kalmadığını ya da bir ara vermiş en iyi hediye göndereni geri getirip getirmediğini söyler. Hangilerini alacağınızı Settings → Notifications içinde seçin.

### Bunlar ne kadar geriye gidiyor ve neyi kaçırıyor?
Dönemdeki her kayıtlı yayını kapsarlar. Sayılar yalnızca uygulamanın bağlıyken gördüklerini kapsar. Loyalty ve New followers, bir şey söylemeden önce en az iki farklı haftada yayın gerektirir.

### Son yayınımda hediye verenlere nasıl teşekkür ederim?
Analytics → Gifters → **Thank-you list**. En yeni yayının en çok verenlerini, ilk kez verenleri, geri gelenleri ve yeni takipçilerini, üç **Copy** düğmesiyle listeler: bir açıklama için kısa bir metin, sabitlenmiş bir yorum için daha uzun bir metin ve yalnızca @kullanıcıadları. Dashboard'daki **Supporters to thank** da hızlı bir kopya sunar. Uygulama hiçbir şey paylaşmaz; yapıştıran sizsiniz.

### Her ay ne kadar kazandım?
Analytics → Reports → **Income by month**: her ay için yayınlar, saatler, elmaslar ve tahmini değerleri; net kazanç açıksa platformun payı ve ajansın ücretiyle birlikte. Bir elektronik tablo ya da yazdırılacak bir sayfa olarak kaydedin. Bu, uygulamanın gördüğü hediyelerden yapılan bir tahmindir, TikTok'un ödemesi değildir; son sütun uygulamanın yalnızca kısmen gördüğü yayınları sayar.

### TikTok Studio'daki sayılarımı içeri alabilir miyim?
Evet, bir dosyadan. TikTok Studio'nun analiz sayfalarından bir CSV ya da XLSX indirin, sonra Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Önizlemeyi kontrol edin: uygulama TikTok'un dosyalarından bir örnek olmadan yazıldı; bu yüzden her sütunu gösterir ve bir şey saklamadan önce her birinin ne olduğunu sorar. İçe aktarılan sayılar içe aktarılmış olarak işaretlenir ve **Remove imported numbers…** onları yeniden çıkarır. Bkz. [kılavuz](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Yayın yardımcıları ve yayıncı araçları

### Bir hesabın takipçileri neden eşitlenmiyor ve ne yaptığını nasıl görürüm?
Hesabı açın → Followers. Sayının altındaki satır ne olduğunu söyler: şu an okuyor (bir döner simge, işleyen bir sayı ve bir ilerleme çubuğuyla), bir sonraki okumanın ne zaman olduğu ya da neden beklediği (TikTok'a ulaşılamıyor, TikTok liste okumalarını sınırlıyor, izleme duraklatıldı, liste kapalı ya da gizli). Listeler varsayılan olarak günde bir kez yeniden okunur; **Sync** şimdi okur. Herhangi bir kontrol sürerken kenar çubuğu ve hesap başlığı aynısını gösterir.

### Oda boşalırken nasıl uyarılırım?
Yayın yardımcısının **Alerts** paneli, izleyiciler ya da sohbet hızı belirli bir sürede belirli bir oranda düştüğünde uyarır. Settings → Live helpers → Drop alerts oranı, süreyi, uyarıdan sonraki sessiz dönemi ve izleyicilerin, sohbetin ya da ikisinin izlenip izlenmeyeceğini ayarlar.

### Bir en iyi destekçi geldiğinde nasıl öğrenirim?
Yayın yardımcısı, seçtiğiniz segmentlerden biri katıldığında ya da ilk kez konuştuğunda bunu bir kez söyler; isteğe bağlı bir sesle. Settings → Live helpers → Supporter arrives. TikTok büyük bir odada her katılımı göndermez, bu yüzden bir varış bunun yerine ilk yorumunda ya da hediyesinde görünebilir.

### Savaş çubuğunun altındaki satır nedir?
Fark, her tarafın ne kadar hızlı puan aldığı ve berabere kalmak için dakikada neye ihtiyacınız olduğu. Kapanış saniyeleri vurgulanır. Settings → Live helpers → Battles o pencerenin uzunluğunu ayarlar.

### Her yayından sonra ne alırım?
Bir özet: en iyi anlar, izleyicilerdeki en büyük düşüşler, en çok hediye gönderenleriniz arasındaki yeni kişiler ve en fazla beş öneri. Exports içine kaydedilir ve Activity'de görünür. Settings → Live helpers → After a live.

### Bir hedef çubuğunu, sıralamayı ya da son hediyeleri OBS'e nasıl koyarım?
Settings → Live helpers → **Overlays for OBS**, sonra uygulamayı yeniden başlatın. Adresler (hedef çubuğu, sıralama, son hediyeler, anket ve kazanan) için `http://127.0.0.1:8765/` adresini açın ve birini Browser source olarak ekleyin. Yalnızca bu bilgisayarda çalışırlar ve marka renklerinizi kullanırlar.

### Platform ve ajansımdan sonra elimde ne kaldığını nasıl görürüm?
Settings → Goals & reports → Take-home: platformun payını ve ajansın ücretini ayarlayın. Analytics → Overview sonra net kazancı tahmini değerin yanında gösterir.

### Yayın hedefi kendiliğinden yükselebilir mi?
Evet. Settings → Goals & reports → "Raise the live goal when it is reached", adım ve isteğe bağlı bir sınırla.

### Sessizleşen bir destekçiye nasıl mesaj yazarım?
Ona sağ tıklayın → **Copy a message for them**. Kendi şablonunuz doldurulur ve kopyalanır; göndermek istediğiniz yere yapıştırın. Uygulama hiçbir şey göndermez.

### Gönderiler sonraki yayını yükseltiyor mu ve hangi aralık en iyi?
Analytics → Posts → **Posts and lives**, her gönderiden sonraki yayını olağan düzeyinizle karşılaştırır ve paylaşım ile yayına çıkma arasında hangi aralığın en iyi gittiğini, kaç gönderiye dayandığıyla birlikte gösterir.

### Kendimi tek bir başka yayıncıyla nasıl karşılaştırırım?
Analytics → Reports → **Rival**. Rakibi Settings → Goals & reports içinde seçin ya da boş bırakın; en çok izleyiciyi paylaştığınız izlenen yayıncı seçilir. Ayrıca sizin yayınlarınızda hiç görülmemiş hediye gönderenlerini de listeler.

### Tahmin nedir?
Analytics → Overview → **Forecast**, yayına çıkmayı planladığınız saatler için elmasları son yayınlarınızdan, olası bir aralıkla tahmin eder. Bir tahmindir, söz değil.

### Yayın yardımcısında spam'i nasıl gizler ve kelimeleri nasıl işaretlerim?
Settings → Live helpers → Spam and warn words. Çok sık tekrarlanan bir mesaj listelerin dışında tutulur. "My warn words" kendi listenizdir; TikTok'un kuralları hakkında hiçbir şey söylemez.

### Moderatör görünümü nedir?
Odada yardım eden biri için para rakamları olmayan yayın yardımcısı. Hangi panelleri göstereceğini de seçebilirsiniz.

### Yayındayken uygulama hediyeleri sesli okuyabilir mi?
Evet, yayın yardımcısı o yayın için açıkken. Yayın yardımcısındaki hoparlör düğmesine tıklayın. Neyin okunacağını ve bir satırı hak eden en küçük hediyeyi seçin. Yalnızca bilgisayarınızda duyulur; yayına hiçbir şey gönderilmez. Yayın yardımcısını kapatın, durur. Hiç ses kurulu olmayan bir bilgisayar bunun yerine kısa sesler çalar.

### Adil bir çekilişi nasıl yaparım?
Co-pilot → Giveaway. Kuralı ayarlayın, sesli okuyun ve Draw düğmesine basın. Kazananı bilgisayarın güvenli rastgele kaynağı seçer. "Copy proof" zamanı, kuralı, kaç kişinin katıldığını ve kazananı verir. Yeniden çekiliş, yeniden çekiliş olarak kaydedilir.

### Uygulama sohbete bir anket ya da kazanan gönderebilir mi?
Hayır. Uygulama yalnızca bir yayını okur. Poll sekmesi sesli söylemeniz için bir satır gösterir, sonra anket çalışırken yayın yardımcısı açık kaldığı sürece sohbetten kişi başına bir oy sayar.

### Planladığım bir yayından önce nasıl hatırlatma alırım?
Co-pilot menüsü → **Before you go live…** ya da hesabın Live sayfasındaki → Weekly plan içindeki **Before you go live** düğmesi. Zaman dilimlerinizi ekleyin. Uyarı 15 dakika önce gelir; bunu "Remind me" yanından değiştirin. Yalnızca uygulama çalışırken gelir.

### Başka araçlar büyük hediyelere tepki verebilir mi?
Settings → Live helpers → Gift-tier triggers. Bir hediye bir kademeye ulaştığında veri klasöründeki `Triggers/events.jsonl` dosyasına bir satır yazılır ve overlay'ler açıksa `/api/events` adresine gönderilir. Yalnızca bu bilgisayar.

---

## 21. Ekiple çalışma

### Bir yardımcının telefon uygulamasını kullanmasına nasıl izin veririm?
Settings → Phone app → **People who can connect**. Adını yazın, **Full access** ya da **View only** seçin ve **Add a person** düğmesine basın. Bir bağlantı ve bir kod bir kez gösterilir: onlar kodu tarar ya da siz bağlantıyı gönderirsiniz. Bilgisayarla aynı ağda olmaları gerekir. Kimseye kendi kodunuzu vermeyin. Bkz. [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Yalnızca görüntüleyen bir yardımcı neleri görebilir?
Tam erişimli bir kişinin görebildiği her şeyi: yayınlar, sohbet, hediyeler, destekçiler, kayıtlar, analizler ve devir notları. View only, bir kişinin neyi göreceğini değil neyi değiştirebileceğini sınırlar. Duraklatamaz, kaydedemez, hesap ekleyemez ve siz izin vermedikçe not yazamaz.

### İzleyiciler hakkındaki notlarımı kim okuyabilir?
Settings → Phone app → **Show notes about viewers in the phone app** seçeneğini açana kadar yalnızca siz, bilgisayarda. Varsayılan olarak kapalıdır. Açıldığında telefon uygulamasıyla eşleşmiş herkes onları okuyabilir ve tam erişimi olanlar yazabilir. Bir hesaptaki devir notları farklıdır: eşleşmiş herkes onları her zaman okuyabilir.

### Bir yardımcıyı nasıl durdururum?
Settings → Phone app → People who can connect → adının yanındaki çöp kutusu. Bağlantısı çalışmaz olur ve açık olan bir telefonun bağlantısı saniyeler içinde kesilir. Başka hiç kimse etkilenmez. **New link** ona yeni bir bağlantı verir ve eskisini sonlandırır.

### Yayıncıya bir yayının raporunu nasıl gönderirim?
Geçmiş yayını açın ve **Report** düğmesine basın (ya da Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML, herhangi bir tarayıcıda açılan ve PDF olarak yazdırılan tek bir dosya verir; Copy text bir sohbet uygulaması için aynısını verir. İzleyicileri ve hediyelerini adlarıyla gösterir, bu yüzden yalnızca bunu görmesi gereken kişilere gönderin.

### Uyarılar ekibimin Discord'una ya da Telegram'ına gidebilir mi?
Evet, kendi Discord webhook'unuz ya da Telegram botunuzla: Settings → Notifications → Alerts for a team. Bir Discord webhook bağlantısı ya da bir Telegram bot belirteci ve sohbet kimliği yapıştırın, açın ve bir test gönderin. Hangi uyarıların oraya gideceğini Events tablosunda seçin.

### Bir Discord ya da Telegram uyarısı ne gönderir ve kim görür?
Yalnızca işaretlediğiniz uyarıların metni: hesap, ne olduğu ve bazen bir izleyicinin adı ya da sözleri. Discord'a ya da Telegram'a gider ve o kanaldaki ya da sohbetteki herkes okuyabilir. Kanal kapalıyken hiçbir şey gönderilmez.

### Discord webhook bağlantım ya da Telegram bot belirtecim uygulamada güvende mi?
Bu bilgisayardaki ayar dosyasında tutulur, gizli yazılır ve günlüğe asla yazılmaz. Uygulama onu yalnızca Discord'un ve Telegram'ın kendi adreslerine gönderir. Ona bir parola gibi davranın; sızarsa webhook'u silin ya da belirteci iptal edin.

### Bir ekip neyi kararlaştırmalı?
İzleyicilerin adlarını ve hediyelerini kimin göreceğini, raporların ve uyarıların nereye gönderileceğini ve dosyaları kullanımdan sonra kimin sileceğini. Kısa bir liste [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it) içindedir.
