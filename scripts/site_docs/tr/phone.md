# Telefonunuzda TT HostKit

İkisi birbirinden ayrı iki şey var ve birini ya da ikisini birden kullanabilirsiniz. [3. Bölüm](#part-3-privacy-when-a-team-uses-it), canlı yayınlarınıza başkaları yardım ettiğinde geçerlidir: kim neyi görebilir ve bir ekip için iyi uygulama.

| | Telefon uyarıları | Telefon uygulaması |
|---|---|---|
| Nedir | Bir şey olduğu anda telefonunuza gelen bir mesaj | Bilgisayarınızdaki uygulamanın yoldaşı: TT HostKit'in kendisi, telefon boyutunda, her tarayıcıda |
| Ne için kullanılır | "Nova is LIVE", yeni gönderiler, bitmiş bir kayıt | Bir şeye bakmak, bir canlı yayını sohbetiyle yeniden izlemek, hediye gönderenler, analizler, kayıt başlatmak |
| Nerede çalışır | Telefonunuzun interneti olan her yerde | Evde, bilgisayarınızla aynı Wi-Fi ağında |
| Telefonda gerekenler | Ücretsiz **ntfy** uygulaması | Kurulacak bir şey yok: yalnızca bir tarayıcı. Tablet ya da başka bir bilgisayar da olur |
| Bilgisayarda gerekenler | TT HostKit çalışıyor olmalı | TT HostKit çalışıyor olmalı |
| Kurulum yeri | Settings → **Notifications** | Settings → **Phone app** |

Her iki durumda da tüm işi bilgisayar yapar. Bilgisayar kapalıysa ya da uykudaysa veya TT HostKit kapalıysa hiçbir şey kontrol edilmez ve ikisinin de gösterecek bir şeyi olmaz.

---

## 1. Bölüm. Telefon uyarıları

Uyarılar, ücretsiz bir bildirim hizmeti olan **ntfy** üzerinden gönderilir. Bilgisayarınız her uyarıyı özel bir kanala gönderir ve telefonunuzdaki ntfy uygulaması onu gösterir.

### Kurulum

1. Telefonunuza **ntfy** uygulamasını Play Store'dan (Android) ya da App Store'dan (iPhone) kurun.
2. Bilgisayarınızda TT HostKit → **Settings** → **Notifications** sayfasını açın. En üstte bir kod gösterilir.
3. ntfy uygulamasında **+** düğmesine dokunun ve kodu tarayın. Telefonunuzun kamerası bunun yerine bir web sayfası açarsa, o sayfada **Subscribe** düğmesine dokunun.
4. Bilgisayara dönün ve **ntfy push to phone** ayarını açın.
5. **Send test to phone** düğmesine basın. Telefonunuz birkaç saniye içinde titremeli.

### Telefon olmadan görün

Settings → Notifications → **See it on a phone**, anahtarlarınızın göndereceği uyarı örneklerini uygulamanın kendi sözleriyle, bir telefonun kilit ekranında gösterir. Hiçbir şey gönderilmez. Tam görünüm telefona göre değişir; gerçek bir telefonu **Send test to phone** sınar.

### Telefonunuza neyin ulaşacağını seçin

- **Hangi olaylar.** Settings → Notifications'ta her olay türü için bir satır vardır; biri bilgisayar, biri telefon için iki anahtar bulunur.
- **Hangi hesaplar.** Bir hesabı açın → kendi ayarları → **Alerts on**; böylece geri kalanlara dokunmadan bir hesabı susturabilirsiniz.
- **Ne zaman.** **Quiet hours** uyarıları geceleri tutar; **Do not disturb** siz kapatana kadar her şeyi tutar.
- **Ne kadar yüksek sesle.** Her olayın 1 ile 5 arasında bir önceliği vardır. ntfy uygulaması yüksek öncelikleri farklı ele alabilir; örneğin telefonunuzun kendi rahatsız etmeyin modunu aşmalarına izin verebilir.

### Gizli tutun

Kanal adı uzun ve rastgeledir ve bir parola gibi çalışır: **onu bilen herkes uyarılarınızı okuyabilir**. Kodun ekran görüntüsünü paylaşmayın. Sızmış olabileceğinden şüpheleniyorsanız Settings → Notifications içinde **New topic** düğmesine basın ve yeni kodu tarayın.

Uyarılar internet üzerinden ntfy.sh hizmetinden geçer. Uyarıda gördüğünüz şeyi içerirler: hesabın adı ve ne olduğu. Herkese açık bir hizmet kullanmak istemiyorsanız ntfy kendi sunucunuzda çalıştırılabilir; adresini **ntfy server** alanına yazın.

### Telefon uyarıları: bir şey ters gittiğinde

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Test hiç gelmiyor | Telefon bu kanala abone değil | Kodu ntfy uygulamasında yeniden tarayın ve uygulamanın listesindeki kanalın bilgisayarda gösterilen bağlantıyla aynı olduğunu kontrol edin. |
| Test geliyor, gerçek uyarılar gelmiyor | O olayın telefon anahtarı kapalı ya da hesabın uyarıları kapalı | Settings → Notifications: istediğiniz olaylar için telefon sütununu açın. Hesabın kendi **Alerts on** ayarını kontrol edin. |
| Belirli saatlerde hiçbir şey gelmiyor | TT HostKit'te Quiet hours ya da Do not disturb | Settings → Notifications → **Quiet**. Kenar çubuğunun altındaki **Quiet**, Do not disturb'ün açık olup olmadığını gösterir. |
| Android'de uyarılar geç geliyor | Telefon pil tasarrufu için ntfy'yi uykuya alıyor | Android Settings → Apps → ntfy → Battery → **Unrestricted**. ntfy'de, kanalın ayarlarında "instant delivery" de kullanılabilir. |
| Uyarılar sessiz geliyor | Telefonun ntfy için bildirim ayarları | Telefon Settings → Notifications → ntfy: sese izin verin. ntfy'de kanalın sessize alınmadığını kontrol edin. |
| Hiçbir şey gelmiyor ve bilgisayar Logs'ta "ntfy failed" gösteriyor | Bilgisayar ntfy sunucusuna ulaşamıyor | Bilgisayarın internetini kontrol edin. VPN ya da proxy kullanıyorsanız ntfy.sh'ye izin verdiğini kontrol edin. |
| "New topic" sonrası uyarılar durdu | Telefon hâlâ eski kanalı dinliyor | Yeni kodu tarayın. Eski kanalı ntfy uygulamasında kaldırın. |

---

## 2. Bölüm. Telefon uygulaması

Açarsanız telefonunuz TT HostKit'i tarayıcısında açabilir: uygulama mağazası yok, kurulacak bir şey yok ve internete hiçbir şey gönderilmez. Telefonunuz yalnızca kendi bilgisayarınızla konuşur.

Bu, bilgisayarınızdaki uygulamanın bir **yoldaşıdır**, kendi verileri olan ayrı bir uygulama değil. İzlemeyi, kaydı ve saklamayı hâlâ bilgisayar yapar; yoldaş ona açılan bir penceredir. Bilgisayarınızın sunduğu bir web sayfası olduğu için **ev ağınızdaki her modern tarayıcı onu açabilir**: telefon, tablet, dizüstü ya da başka bir bilgisayar.

### İçinde neler yapabilirsiniz

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Sekme | Neler var |
|---|---|
| **Home** | Şu an kim canlı, işleyen bir saatle. Check all, Pause ve Quiet düğmeleri. Sonra bilgisayardaki Dashboard ile aynı bölümler, orada **Customise** ile seçtiğiniz sırayla: kaydedilenler ve kaçırılanlar, son canlı yayın ve olağan düzey, bu hafta, teşekkür edilecek destekçiler, kalan alan, takipçi eğilimi, son etkinlik. |
| **Accounts** | İzlediğiniz her hesap. Birini açın: takipçi eğilimi, canlı yayınlar, son gönderiler ve üç anahtarı: izle, uyarılar, her canlı yayını kaydet. **+** ile hesap ekleyin. |
| **Replays** | Kaydedilmiş her canlı yayın. Birini açın ve **kaydı, sohbet, hediyeler ve savaşlar eş zamanlı kayarak oynatın**. Videoyu oraya atlatmak için herhangi bir sohbet satırına, öne çıkan ana ya da konuğa dokunun. |
| **Insights** | Bilgisayardaki analizler: genel bakış, hedefler, hediye verme, destekçiler, geri kazanılacaklar, hediye zamanlaması, savaşlar, neyin işe yaradığı, en iyi süre, her gönderinin performansı, gönderi büyümesi, paylaşım için en iyi zaman, teşekkür listesi, aylara göre gelir, TikTok Studio'dan alınan sayılar ve daha fazlası, herhangi bir dönem için. |
| **More** | Aramalı tüm etkinlik, hesaplar ve kişiler arasında arama, kullanılan alan, koyu ya da açık görünüm, dil ve "Forget this phone". |

**Dil.** Telefon uygulaması bilgisayardaki uygulamanın dilindedir ve onunla birlikte değişir: bilgisayarda Settings → General → **Language** altından seçin. Bir telefonun başka bir dilde olması için o telefonda **More → Language** sayfasını açıp birini seçin; **Same as the PC** geri döner. Yalnızca o telefon değişir ve seçim onda saklanır. Bilgisayarda hesaplanan sayılar ve raporlar bilgisayarın dilinde kalır. İngilizce listenin başındadır ve her zaman "English" yazılır. Arapça ve Urduca sağdan sola dizilir. Çeviriler makineyle yapıldı ve henüz anadili konuşanlarca okunmadı; sohbet, adlar ve hediye adları TikTok'un gönderdiği gibi gösterilir.

Bir hesap canlıyken Home'da ona dokunmak onun **canlı odasını** açar: değişen izleyiciler, elmaslar, beğeniler ve hediyeler, şu ana kadarki en çok hediye gönderenler, gelen sohbet ve **Record** ile **Mark moment** düğmeleri.

### Neye ihtiyacınız var

- Bilgisayarınızda açık TT HostKit 2.1 ya da daha yenisi. Her yardımcı için bir bağlantı, yalnızca izleme erişimi ve ortak notlar için 2.2 gerekir.
- Telefon ve bilgisayar **aynı Wi-Fi ya da ev ağında**.
- Herhangi bir modern tarayıcı: Android'de Chrome, iPhone ya da iPad'de Safari ya da başka bir bilgisayarda Edge, Chrome ya da Safari.

### Telefonunuzu eşleştirin

1. Bilgisayarda: **Settings** → **Phone app** → **Phone app** anahtarını açın.
2. Windows mavi bir **Windows Defender Firewall** kutusu gösterirse **Private networks** kutusunu işaretleyin ve **Allow access** düğmesine basın. Telefonunuzun bilgisayara ulaşmasını sağlayan budur; "Public networks" kutusunu işaretsiz bırakın.
3. O sayfanın en üstünde bir kod görünür. Telefonunuzun **kamerasını** ona tutun ve çıkan bağlantıya dokunun.
4. TT HostKit telefonun tarayıcısında açılır. O telefon artık eşleşmiştir ve eşleşmiş kalır.

Her telefon bir kez eşleştirilir. Başka bir telefonu ya da tableti eşleştirmek için aynı kodu onda tarayın.

### Tablette ya da başka bir bilgisayarda açın

Bir tablet, telefon gibi eşleşir: kodu kamerasıyla tarayın. Bir bilgisayarın tutacak kamerası olmadığı için bağlantıyı kullanın.

1. TT HostKit'i çalıştıran bilgisayarda: Settings → Phone app → **Copy link**.
2. Bağlantıyı kendinize gönderin; örneğin yalnızca sizin okuyabileceğiniz bir e-postayla ya da notla.
3. Diğer bilgisayarda bağlantıyı tarayıcısında açın. Artık bir telefon gibi eşleşmiştir.

Diğer bilgisayar aynı ağda olmalıdır. Bağlantı eşleştirme anahtarını içerir, bu yüzden onu yalnızca kendi cihazlarınıza gönderin. Geniş bir ekranda yoldaş, pencerenin ortasında derli toplu bir sütun olarak kalır.

### Önce bilgisayarda deneyin

Settings → Phone app → **Try it on this PC**, telefon uygulamasını kendi verilerinizle bilgisayarda telefon boyutunda bir pencerede açar. Telefon gerekmez; bu yüzden ne yaptığını görmenin ve uygulamadaki bir arızayı ağdaki bir arızadan ayırmanın hızlı bir yoludur: burada çalışıp telefonda çalışmıyorsa neden Wi-Fi, güvenlik duvarı ya da bir VPN'dir (aşağıdaki tabloya bakın).

Pencere, kuruluysa Edge ya da Chrome'u, değilse her zamanki tarayıcınızı kullanır.

### Ana ekranınıza koyun

Böylece başka her uygulama gibi bir simgeden tam ekran açılır.

- **Android (Chrome):** sağ üstteki **⋮** düğmesine dokunun → **Add to Home screen**.
- **iPhone (Safari):** **Share** düğmesine dokunun → **Add to Home Screen**.

### Yalnızca bakın ya da bakın ve yönetin

Settings → Phone app → **Let the phone make changes** (o sayfada **Advanced** altında).

- **On:** telefon kontrolü duraklatıp sürdürebilir, şimdi kontrol edebilir, uyarıları sessize alabilir, kaydı başlatıp durdurabilir, bir an işaretleyebilir, hesap ekleyebilir ve bir hesabın üç anahtarını çevirebilir.
- **Off:** telefon yalnızca bakabilir.

Hangisi olursa olsun telefon **hiçbir şeyi silemez**, uygulamanın diğer ayarlarını değiştiremez ve dosyalarınızı göremez: ona yalnızca TT HostKit'in kendisinin kaydettiği resimler ve videolar verilir.

### Bir kaydı telefona gönderin

Bilgisayardaki **Recordings** sayfasında bir kaydın üç noktasına basın → **Send to phone…** ve aynı Wi-Fi'deki eşleşmiş bir telefonla kodu tarayın. Kayıt orada oynar ve telefonun tarayıcısı onu kaydedebilir. Kod anahtar içermez: eşleşmemiş bir telefondan önce eşleşmesi istenir. Bu yolla yalnızca kayıtlar ve klipler gönderilebilir.

### Yardımcılarla paylaşın: her kişi için bir bağlantı

Settings → Phone app sayfasının en üstündeki kod **sizindir**. Canlı yayınlara başkaları yardım ediyorsa onlara kendi kodunuzu vermeyin: her birine üzerinde adı yazılı kendi bağlantısını verin. Böylece kimin bağlı olduğunu görebilir, bazılarının yalnızca bakmasına izin verebilir ve başka kimseyi rahatsız etmeden bir kişiyi durdurabilirsiniz.

![Settings, Phone app: bağlanabilecek kişiler, her birinin kendi erişimiyle](images/dark_phone_people.png)

![Yalnızca izleyebilen bir yardımcı için telefon uygulaması](images/phone_view_only.png)

**Bir kişi ekleyin**

1. Bilgisayarda: Settings → Phone app → **People who can connect**.
2. Adını yazın, **Full access** ya da **View only** seçin ve **Add a person** düğmesine basın.
3. Bir kod ve bir bağlantı, **bir kez**, görünür. Kodu telefonlarıyla tarar ya da siz onlara bağlantıyı gönderirsiniz. Bilgisayarla aynı Wi-Fi ağında olmaları gerekir.

Uygulama her kişinin anahtarının yalnızca karıştırılmış bir biçimini tutar, bu yüzden bağlantı ikinci kez gösterilemez. Kaybolursa adının yanındaki **New link** düğmesine basın; eski bağlantı hemen çalışmaz olur.

**Her tür kişi neler yapabilir**

| | Siz (kendi kodunuz) | Full access | View only |
|---|---|---|---|
| Kim canlı, tekrar izlemeler, sohbet, hediye gönderenler, destekçiler, analizler, etkinlik | Evet | Evet | Evet |
| Bir hesaptaki devir notunu okuma | Evet | Evet | Evet |
| İzleyici notlarını okuma | Yalnızca siz açarsanız | Yalnızca siz açarsanız | Yalnızca siz açarsanız |
| Duraklatma, şimdi kontrol, uyarıları sessize alma, kayıt, an işaretleme, hesap ekleme, bir hesabın anahtarlarını çevirme | Evet | Evet | **Hayır** |
| Devir notu yazma ve paylaşıldıklarında izleyici notu yazma | Evet | Evet | Hayır, siz izin vermedikçe |
| Herhangi bir şeyi silme, diğer ayarları değiştirme, dosyalarınızı görme, kişi ekleme ya da kaldırma | Hayır. Bu bilgisayarda yapılır | Hayır | Hayır |

Yalnızca izleyebilen bir kişi her ekranın en üstünde **View only** görür ve bir şeyi değiştiren düğmeler orada yoktur. Kuralı sayfa değil bilgisayar uygular: yalnızca izleyebilen bir telefondan gönderilen değişiklik, telefon ne gösterirse göstersin reddedilir. **Let the phone make changes** ayarını kapatmak, sizinki de dahil her telefondan gelen her değişikliği durdurur ve bu, not yazmayı da kapsar. Sizin telefonunuz bunun üzerine **More** altında telefondan değişikliklerin bilgisayarda kapatıldığını söyler.

Her kişinin ekranı kim olduğunu söyler: **More** → **Signed in as Maya · view only**.

**Bir kişiyi değiştirin ya da kaldırın**

- **Erişimini değiştirin:** adının yanından Full access ya da View only seçin. Bir sonraki dokunuşundan itibaren geçerli olur.
- **Yeni bir bağlantı verin:** **New link**. Elindeki bağlantı hemen çalışmaz olur.
- **Kaldırın:** adının yanındaki çöp kutusu, sonra **Remove**. Bağlantısı çalışmaz olur ve açık olan telefonu birkaç saniye içinde kesilir. Yazdığı notlar adıyla birlikte saklanır. Başka kimse etkilenmez.

**New key** (kendi kodunuzun yanında) yalnızca kendi kodunuzu değiştirir. Listedeki kişileri kaldırmaz: onları orada kaldırın.

Liste, her kişinin en son ne zaman bağlandığını gösterir. Ağınızda hangi adresten geldiğini görmek için o satırın üzerine gelin.

### Ekibinizin paylaştığı notlar

İki tür not vardır ve farklı şekilde paylaşılırlar.

- **Devir notları** ekip içindir. Eşleşmiş herkes onları her zaman okuyabilir.
- **İzleyici notları** bilgisayarda kalır. **Show notes about viewers in the phone app** ayarını açana kadar hiçbir telefon onları okuyamaz ya da yazamaz. Varsayılan olarak kapalıdır, böylece yalnızca kendi gözleriniz için yazdığınız notlar yanlışlıkla yardımcılara gösterilmez.

**Bir izleyici hakkında not.** Bunu açtıktan sonra, onunla ilgili notu okumak ve izniniz varsa yazmak için telefon uygulamasında bir destekçiyi açın (bir hesap → **Supporters** → bir kişi): doğum günü, nelerden hoşlandığı, ne söz verildiği. Bu, bilgisayardaki uygulamanın o destekçiyi açtığınızda gösterdiği aynı nottur ve bilgisayar hangisi olduğunu söyler: "Private note (only on this PC)" ya da eşleşmiş kişilerin okuyabileceği bir not. Altında onu en son kimin ne zaman değiştirdiği yazar, örneğin "Last edited by Maya, 2 h ago", ve **History** önceki her sürümü listeler. Supporters listesinde bir adın yanındaki küçük kalem, o kişinin bir notu olduğu anlamına gelir.

İki kişi aynı notu aynı anda değiştirirse son kaydedilen gösterilir. Önceki metin **kaybolmaz**: History içindedir ve ikinci kaydeden kişiye, yazarken notun değiştiği söylenir. Bilgisayarda uygulama önce sorar: biri açıkken bir izleyici notunu değiştirdiyse onun notunu ve sizinkini gösterir ve siz **Keep theirs**, **Keep mine** ya da düzenlemeye devam etmek için **Go back** seçene kadar hiçbir şey kaydedilmez.

**Bir hesaptaki devir notu.** O hesabın ekranının en üstünde, "sıradaki kim olacaksa" için kısa bir not: neler planlandı, nelere dikkat etmeli. İzleyici notları anahtarı ne derse desin, eşleşmiş herkes onu okuyabilir. Bilgisayarda hesabın Overview sayfasının en üstündedir. Aynı "last edited by" satırı ve History vardır.

Notlar düz metindir; bir izleyici için en çok 2.000, bir devir notu için 500 karakter.

Settings → Phone app → **Notes** altında (o sayfada **Advanced** altında) iki anahtar:

- **Show notes about viewers in the phone app.** Varsayılan olarak kapalı: izleyici notları bilgisayarda kalır ve eşleşmiş hiçbir telefon onları okuyamaz ya da yazamaz. Açarsanız eşleşmiş herkes onları bir destekçinin sayfasında okuyabilir. Önce notlarınızı okuyun: yalnızca kendi gözleriniz için yazılmış her şeyi yardımcılarınız görecektir.
- **View-only people may write notes.** Varsayılan olarak kapalı. Yalnızca izleyebilenlerin devir notları ve, paylaşıldıklarında, izleyici notları yazmasına izin vermek için açın. Başka hiçbir şeyi yine de değiştiremezler.

### Kim neyi görebilir

Sürpriz olmasın diye açıkça söyleniyor:

- **Eşleştirdiğiniz herkes**, kodunuzla ya da kendi bağlantısıyla, uygulamanın izlediğiniz hesaplar hakkında kaydettiği her şeyi görür: canlı yayınlar, sohbet, hediyeler, destekçiler, kayıtlar, gönderiler, analizler, etkinlik, ne kadar disk alanı kullanıldığı ve devir notları. View only, bir kişinin neyi **değiştirebileceğini** sınırlar, neyi **görebileceğini** değil.
- **İzleyici notlarını**, "Show notes about viewers in the phone app" ayarını açana kadar telefonda hiç kimse görmez. Açıldığında eşleşmiş herkes onları görür.
- **Bir kişinin adı**, yazdığı notların yanında eşleşmiş herkese gösterilir.
- **Siz**, bilgisayarda, her kişinin adını, erişimini, en son ne zaman bağlandığını ve ağınızda hangi adresten bağlandığını görürsünüz. Telefonları hakkında başka hiçbir şey kaydedilmez.
- **Ağınızın dışında hiç kimse** hiçbir şey görmez. Telefon uygulaması yalnızca bilgisayarla aynı ağdaki cihazlara yanıt verir ve içindeki hiçbir şey internete gönderilmez. Başka bir evdeki bir yardımcı onu kullanamaz; onlar için telefon uyarılarını ya da Settings → Notifications içindeki ekip uyarılarını kullanın.
- **Bir kişiyi silmek** (isteği üzerine, verilerini bilgisayardan), hakkındaki notu ve onun her önceki sürümünü de kaldırır.

### Nasıl güvende tutulur

- Siz açana kadar **kapalıdır**.
- Yalnızca bu bilgisayarın kendi ağındaki cihazlara yanıt verir. İnternetten ya da bir VPN'in öbür tarafından gelen bir çağrı, elindeki anahtar ne olursa olsun reddedilir.
- Taradığınız kodun içindeki **eşleştirme anahtarı** olmadan hiçbir şey açılmaz.
- Anahtar tahmin edilemeyecek kadar uzundur. Ağınızdaki tek bir adresten on dakika içinde on yanlış anahtar gelirse o adrese on dakika beklemesi söylenir; doğru anahtar yine de hemen çalışır, bu yüzden kimse sizi dışarıda bırakamaz.
- Bir telefonun eşleşmesini kaldırmak için: o telefonda **More** → **Forget this phone**.
- **Kendi kodunuzu** kullanan her telefonun eşleşmesini bir kerede kaldırmak için: bilgisayarda Settings → Phone app → **New key**. O anda bağlı olan bir telefon birkaç saniye içinde kesilir. Sonra yeni kodu hâlâ istediğiniz telefonlarda tarayın.
- Eklediğiniz bir kişiyi durdurmak için: Settings → Phone app → **People who can connect** → adının yanındaki çöp kutusu. Birkaç saniye içinde kesilirler. Her kişinin anahtarı kendisine aittir ve bilgisayarda yalnızca karıştırılmış bir biçimi tutulur.
- Herkesi bir kerede durdurmak için: **Phone app** anahtarını kapatın.

Bilmeniz gereken bir şey: ev ağınızın içinde bağlantı şifrelenmez, tıpkı bir yazıcı ya da akıllı televizyon gibi. Güvendiğiniz bir ağda kullanın. Bilgisayar bir kafe ya da otel gibi herkese açık Wi-Fi'deyken açmayın.

### Telefon uygulaması: bir şey ters gittiğinde

| Ne görüyorsunuz | Neden | Ne yapmalı |
|---|---|---|
| Sayfa hiç yüklenmiyor ("site can't be reached") | Telefon ve bilgisayar aynı ağda değil | Telefonu bilgisayarla aynı Wi-Fi'ye alın. Mobil veri işe yaramaz. Bir **misafir** Wi-Fi ağı genellikle diğer cihazlara ulaşamaz: ana ağı kullanın. |
| Hiç yüklenmiyor ve ikisi de aynı Wi-Fi'de | Windows Firewall engelliyor | Bilgisayarda: Start → **Allow an app through Windows Firewall** yazın → Change settings → **Python** öğesini bulun (TT HostKit onun üzerinde çalışır) → **Private** kutusunu işaretleyin → OK. Sonra yeniden deneyin. |
| Hiç yüklenmiyor ve güvenlik duvarına izin verilmiş | Bilgisayardaki bir VPN onu ev ağından koparıyor | VPN uygulamasında "allow local network access" ayarını açın (adı LAN access ya da split tunnelling olabilir). Bu olmadan VPN, bilgisayarı telefonunuzdan gizler. |
| Çalışıyordu, şimdi yüklenmiyor | Bilgisayar uykuya geçti, TT HostKit kapatıldı ya da yönlendirici bilgisayara yeni bir adres verdi | Bilgisayarı uyandırın ve TT HostKit'i açın. Yine olmuyorsa kodu yeniden tarayın: içindeki adres her zaman güncel olandır. |
| "Pair this phone" sayfası çıkıyor | Bu telefonda anahtar yok ya da anahtar **New key** ile değiştirildi | Settings → Phone app içindeki kodu yeniden tarayın. |
| "That code is no longer valid" | Kod eski bir fotoğraftan ya da eski bir bağlantıdan tarandı | Kodu bilgisayar ekranında şu an göründüğü haliyle tarayın. |
| "Too many wrong tries" | Bu telefondan on yanlış anahtar geldi, genellikle eski bir bağlantıdan | Kodu bilgisayar ekranında şu an göründüğü haliyle tarayın. Doğru anahtar hemen çalışır. |
| Settings "could not start on this port" diyor | Başka bir program o port numarasını kullanıyor | Settings → Phone app → **Port**: 8788 ya da 8790 deneyin. Kod kendiliğinden güncellenir; yeniden tarayın. |
| Hiç kod gösterilmiyor | Telefon uygulaması kapalı | O sayfada **Phone app** anahtarını açın. |
| Bir tekrar izleme sohbeti gösteriyor ama "No recording for this live" | O canlı yayın kaydedilmedi | Hesap için **Record every live** ayarını açın. Sohbet, hediyeler ve sayılar uygulamanın katıldığı her canlı yayın için kaydedilir (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | MKV olarak kaydedilmiş, telefonlar onu oynatmaz | Settings → Live → **Recording format** → MP4. Bundan sonra yapılan kayıtlar telefonda oynar. |
| Eski bir telefonda video siyah ya da başlamıyor | Kayıt, telefonun çözemediği daha yeni bir video biçimini kullanıyor | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, bundan sonra yapılacak kayıtlar için. Bunu bilgisayarda oynatın. |
| Record gibi düğmeler yok | Kontrol kapalı | Settings → Phone app → Advanced → **Let the phone make changes**. |
| Üstte "View only" yazıyor ve düğmeler yok | Bu telefon yalnızca izleme bağlantısıyla eşleştirildi | Sahibi bunu bilgisayarda değiştirir: Settings → Phone app → People who can connect → adınızın yanında **Full access**. |
| Bir yardımcı birden "Pair this phone" görüyor | Kaldırıldı ya da yeni bir bağlantı verildi | Ona yeni bağlantıyı gönderin ya da People who can connect içinde yeniden ekleyin. |
| Bir destekçinin sayfasında not yok | İzleyici notları siz paylaşana kadar bilgisayarda kalır | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Eşleşmiş herkes bundan sonra onları okuyabilir. |
| Yalnızca bir yardımcının telefonunda "Too many wrong tries" | O telefon eski bir bağlantıyı açıp durdu | Ona **New link** verin. Diğer kişiler etkilenmez: sayım ağınızdaki her adres için ayrı tutulur. |
| Canlı oda "not connected to this live's chat" diyor | Uygulama o odaya katılmadı | Settings → Live → **Auto-connect to live chat** ya da canlı yayını bilgisayarda izleyicide açın. |
| Telefon uygulaması okuyamadığım bir dilde | Bilgisayarın dili değiştirildi ya da bu telefonda bir dil seçildi | Telefonda: **More** (son sekme) → o ekrandaki açılır listeyi açın → **English**. Listenin başına yakındır ve her zaman "English" yazılır. Bilgisayarı ve onu izleyen her telefonu değiştirmek için [Troubleshooting](troubleshooting.md#language) sayfasına bakın. |
| Sayılar eski görünüyor | Sayfa arka plandaydı | Yeniden açın; kendiliğinden yenilenir. Olmazsa sekmeyi aşağı çekin ya da yeniden açın. |
| Evden uzakta çalışmıyor | Tasarım gereği | Telefon uygulaması ev ağınız içindir. Evden uzakta telefon uyarılarını kullanın (1. Bölüm). |

Hâlâ takıldınız mı? [Troubleshooting](troubleshooting.md) sayfasına bakın ya da denediklerinizle [bir sorun açın](https://github.com/tthostkit/tthostkit/issues/new/choose).

---

## 3. Bölüm. Bir ekip kullandığında gizlilik

TT HostKit, başkalarının herkese açık canlı yayınlarda yaptıklarını kaydeder: adlarını, yorumlarını, hediyelerini ve göründükleri kayıtları. Tek başınıza kullandığınızda bunlar bilgisayarınızda kalır. Bir ekiple bir kısmı başkalarına ulaşır. Bu bölüm tam olarak neyin ulaştığını ve nasıl düzenli tutulacağını söyler.

### Bir şeyin başka birine ulaşmasının her yolu

| Ne açıyor ya da yapıyorsunuz | Bilgisayardan ne çıkıyor | Sonra kim görebilir | Nasıl durdurulur |
|---|---|---|---|
| Kendi kodunuzla telefon uygulaması | İnternete hiçbir şey gitmez. Anahtarınıza sahip ağınızdaki cihazlar uygulamanın kaydettiklerini okuyabilir | Siz, kendi cihazlarınızda | **New key** (yalnızca kendi kodunuzu değiştirir; yardımcılar bağlantılarını korur) ya da telefon uygulamasını kapatın |
| Bir yardımcı için bağlantı (full access ya da view only) | Aynısı, o kişinin cihazı için | O kişi: canlı yayınlar, sohbet, hediyeler, destekçiler, kayıtlar, gönderiler, analizler, etkinlik, devir notları | Adının yanındaki çöp kutusu |
| **Show notes about viewers in the phone app** (varsayılan olarak kapalı) | İzleyici notlarınız, eşleşmiş cihazlara | Eşleşmiş herkes, her notu kimin yazdığının adıyla | Yeniden kapatın |
| Telefon uyarıları (ntfy) | Her uyarının metni, ntfy hizmeti üzerinden | Kanal adınızı bilen herkes | **New topic** |
| **Alerts for a team** (Discord ya da Telegram) | İşaretlediğiniz her uyarının metni ve varsa bağlantısı. Resim yok, dosya yok | O kanaldaki ya da sohbetteki herkes, ve Discord ya da Telegram'ın kendisi | Kanalı kapatın; webhook'u silin ya da bot token'ını iptal edin |
| Bir canlı yayının **Report** raporu, bir teşekkür listesi, dışa aktarılmış bir liste | Kendinizin gönderdiği bir dosya ya da metin | Gönderdiğiniz kişi ve onun ilettiği herkes | Bir kez gönderildikten sonra geri alınamaz |
| **Send to phone…** | Bir kayıt, ağınızdaki eşleşmiş bir telefona | O telefonu elinde tutan kişi, dosyayı kaydedebilir | Kaydedildikten sonra geri alınamaz |
| **Move to another PC** | Veritabanı ve işaretlediklerinizi içeren bir zip dosyası | Dosyayı elinde tutan kişi. Parolası yoktur | Taşımadan sonra dosyayı silin |

Bu tablodaki hiçbir şey, siz açana ya da yapana kadar açık değildir. Uygulamanın kendi sunucusu ve telemetrisi yoktur.

### View only ne anlama gelir ve ne anlama gelmez

**View only**, bir kişinin bir şeyleri değiştirmesini engeller: duraklatamaz, kayıt yapamaz, an işaretleyemez, hesap ekleyemez ve siz izin vermedikçe not yazamaz. Hiçbir şeyi gizlemez. Yalnızca izleyebilen bir yardımcı, para rakamları dahil, sizinle aynı sohbeti, hediyeleri, destekçileri ve analizleri okur. Birisi bunu görmemeliyse onu eşleştirmeyin; ona bir rapor gönderin ya da ekip uyarılarını kullanın.

### Sahip olarak yardımcılar hakkında neleri görebilirsiniz

Her kişinin adı, erişimi, en son ne zaman bağlandığı ve ağınızda hangi adresten bağlandığı. Telefonları hakkında başka hiçbir şey kaydedilmez. Adları, yazdıkları notların yanında eşleşmiş herkese gösterilir ve onları kaldırdıktan sonra da o notlarda kalır.

### Ne nerede tutulur

- **Eşleştirme anahtarları.** Uygulama her yardımcının anahtarının yalnızca karıştırılmış bir biçimini tutar, bu yüzden bir bağlantı iki kez gösterilemez. Kendi eşleştirme anahtarınız ile Discord ve Telegram anahtarları bilgisayardaki ayarlar dosyasında olduğu gibi tutulur: Windows hesabınızı açabilen herkes onları okuyabilir.
- **Ağınızda** telefon uygulamasının bağlantısı şifrelenmez. Güvendiğiniz bir ağda kullanın.
- **Başka bir bilgisayar için dosya**, yardımcıların listesini ya da hiçbir eşleştirme anahtarını içermez. Bir dosyayı içe aktarmak o bilgisayarın eşleşmelerini olduğu gibi bırakır, bu yüzden yeni bir bilgisayarda telefon uygulamasını açar ve yardımcılarınızı yeniden eklersiniz.

### Bir izleyici kaldırılmayı istediğinde

Bilgisayarda kişiye sağ tıklayın → **Erase this person's data…**. Uygulamanın o kişi hakkında kaydettiği her şeyi, onunla ilgili notunuz ve onun her önceki sürümü dahil, siler ve onun yeniden saklanmasını engelleyebilir. Bilgisayardan zaten çıkmış olana ulaşamaz: birine gönderilen bir rapor, bir Discord ya da Telegram mesajı, bir yardımcının telefonuna kaydedilmiş bir kayıt, başka bir bilgisayar için yapılmış bir dosya. Bunlara sahip olanlardan silmelerini isteyin. Kişiyi gösteren kayıtlar, klipler ve ekran görüntüleri de değişmez; gitmeleri gerekiyorsa dosyaları silin. Ayrıntılar [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that) sayfasındadır.

### Bir ekip için iyi uygulama

1. **Her kişiye bir bağlantı.** Kendi kodunuzu ya da bir yardımcının bağlantısını asla ikinci bir kişiyle paylaşmayın. Böylece bir kişiyi kaldırmak kimseyi rahatsız etmez ve her not doğru adı taşır.
2. **View only ile başlayın.** Full access'i yalnızca duraklatmaya, kayıt yapmaya ya da hesap eklemeye gerçekten ihtiyacı olanlara verin.
3. **Notlarınızı paylaşmadan önce okuyun.** İzleyici notlarını yalnızca içindeki her şeyin tüm ekibin okuması için uygun olduğu zaman açın. Notları, izleyici bir gün görmek isteyebilirmiş gibi yazın.
4. **Ekipten ayrılan kişileri aynı gün kaldırın.** Ara sıra "last connected" bilgisine bakın; tanımadığınız herkesi kaldırın ve kendi kodunuz için **New key** düğmesine basın.
5. **Ekip uyarılarını özel bir kanalda tutun.** Yalnızca ekibin bulunduğu bir Discord kanalı ya da Telegram sohbeti kullanın ve yalnızca ekibin ihtiyacı olan uyarıları işaretleyin. Uyarılar bir izleyicinin adını ya da sözlerini taşıyabilir.
6. **Bağlantıları, kodları ve anahtarları parola gibi görün.** Eşleştirme bağlantısını doğrudan kişiye gönderin, asla bir grupta değil. Phone app ya da Notifications sayfasının ekran görüntüsünü paylaşmayın.
7. **Raporları yalnızca yayıncıya ve yayıncının adını verdiği kişilere gönderin.** İzleyicileri ve her birinin ne verdiğini listelerler.
8. **Yalnızca bir kez gerekeni silin:** başka bir bilgisayar için yapılmış bir dosya, bir telefona gönderilen kayıt, dışa aktarılmış bir liste.
9. **Başkalarının kayıtları sizin sorumluluğunuzdadır.** Başkasının canlı yayınını kaydetmenize, saklamanıza ya da paylaşmanıza izin olup olmadığı bulunduğunuz yerdeki yasaya ve onların haklarına bağlıdır. Ekipte kimin neyi paylaşabileceği konusunda anlaşın ve kayıttaki kişi isterse kaydı silin.
10. **Yalnızca güvendiğiniz bir ağda.** Bilgisayar herkese açık Wi-Fi'deyken telefon uygulamasını kapatın.
