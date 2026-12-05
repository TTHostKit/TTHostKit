# Kod imzalama ilkesi

**Durum: kurulum dosyası Windows için henüz imzalanmadı.** TT HostKit, açık kaynaklı projeler için ücretsiz kod imzalama amacıyla
SignPath Foundation'a başvurmaya hazırlanıyor. Bu kabul edilene kadar
`TTHostKit-Setup.exe` imzasızdır, Windows "Windows protected your PC" uyarısını gösterir ve
her sürüm, bir indirmenin doğrulanabilmesi için SHA-256 sağlama toplamlarını yayımlar.

**Microsoft Store kopyası imzalıdır.** 2.2.4 sürümünden itibaren her sürüm aynı kaynaktan bir Microsoft Store paketi (MSIX) de derler. Store bu paketi imzalar; bu yüzden Store'dan kurulan kopya uyarı olmadan açılır. GitHub'daki kurulum dosyası değişmedi ve hâlâ imzasızdır.

Ayrıca, 2.2.0 sürümünden itibaren uygulama kendi güncellemelerini denetler: sürümün sağlama toplamları listesi
bu projeye ait bir anahtarla imzalanır ve uygulama, listesi bununla imzalanmamış bir güncellemeyi reddeder.
Bu bir Windows kod imzalama sertifikası değildir ve uyarıyı kaldırmaz.
Bkz. [Projenin kendi güncelleme anahtarı](#the-projects-own-update-key).

Proje kabul edildiğinde sürümler şu ifadeyi taşıyacak:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Sertifika SignPath Foundation'a aittir; bu yüzden Windows, kurulum dosyasının yayımcısı olarak **SignPath Foundation**
adını gösterecektir.

## Neler imzalanır

Yalnızca `TTHostKit-Setup.exe`, yani kurulum dosyası, şu kaynaktan derlenmiş:
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Yalnızca bu projenin kendi
dosyalarını içerir, başkasına ait hiçbir şey içermez; tam liste
[üçüncü taraf bildirimlerinde](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Projenin kendi güncelleme anahtarı

Bir sürümün Windows dosyalarının sağlama toplamları listesi olan `SHA256SUMS.txt`, derleme sırasında
bir Ed25519 anahtarıyla imzalanır. İmza, yanında `SHA256SUMS.txt.sig` olarak yayımlanır. Özel
yarısı GitHub deposunun bir sırrıdır ve yalnızca derleme tarafından kullanılır; açık yarısı uygulamanın
içindedir (`tthostkit/update_key.py`). Bir güncellemeyi yüklemeden önce uygulama listenin imzasını,
sonra indirmeyi listeye karşı denetler ve biri başarısız olursa hiçbir şey yüklemez.

2.2.0 sürümünden itibaren Mac dosyalarının sağlama toplamları listesi (`SHA256SUMS-mac-*.txt`) da
aynı şekilde imzalanır ve imzası yanındadır. Bu imzayı sizin için hiçbir şey denetlemez: bir Mac indirmesini elle denetlemek isteyen
herkes için oradadır.

Bunun kapsamadıkları: bir kişinin elle indirdiği kurulum dosyası, Windows ve Mac kurulum
satırları (yalnızca sağlama toplamını denetlerler) ve bir git klonu. Deponun kendisini
ele geçirmiş birine karşı da koruyamaz.

## Bir sürüm nasıl derlenir

1. Depoya bir sürüm etiketi (örneğin `v2.0.4`) gönderilir.
2. GitHub Actions, GitHub'ın barındırdığı bir Windows çalıştırıcısında [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   dosyasını çalıştırır. Hiçbir şey kişisel bir bilgisayarda derlenmez.
3. Derleme, git'in izlediği dosyaları zip'ler ve kurulum dosyasını derler. Sonra sonucu
   bir geçici klasöre kurar, uygulamanın testlerini orada çalıştırır ve kaldırır.
4. Kabulden sonra aynı çalıştırma kurulum dosyasını SignPath'e gönderecek. Her sürüm için bir imzalama isteği
   elle onaylanır ve SignPath dosyanın bu deponun
   bu derlemesinden geldiğini denetler.
5. Aynı çalıştırma kurulum dosyasını, zip'i, SHA-256 sağlama toplamlarını, o listenin imzasını
   ve kurulum betiklerini etiket için bir taslak GitHub sürümüne ekler. Bir kişinin yaptığı tek adım o taslağı okuyup yayımlamaktır;
   hiçbir dosya elle yeniden indirilip yüklenmez.

## Ekip rolleri

| Rol | Kim |
|---|---|
| Katkıda bulunanlar ve gözden geçirenler | [TTHostKit kuruluşunun sahipleri](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Onaylayanlar | [TTHostKit kuruluşunun sahipleri](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Projenin tek bir bakımcısı vardır: KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)); kodu yazar,
başkalarından gelen her katkıyı birleştirilmeden önce gözden geçirir ve her
imzalama isteğini onaylar. Erişimi olan herkes GitHub'da ve SignPath'te çok adımlı oturum açma kullanır.

## Gizlilik ilkesi

TT HostKit'in hesabı ve kendi sunucusu yoktur ve kimseye telemetri, analiz ya da çökme
raporu göndermez. Kaydettiği şey kullanıcının bilgisayarında kalır.

İşini yapmak için şunlara ve başka hiçbir şeye bağlanır:

- **TikTok**: kullanıcının eklediği hesapları denetlemek, canlı yayınları oynatmak ve kaydetmek ve canlı sohbeti okumak için.
- **Bir imzalama hizmeti (Euler Stream)**, açık kaynaklı TikTokLive kütüphanesi tarafından
  canlı sohbet bağlantısını açmak için kullanılır. Bağlanılan canlı yayının kullanıcı adını alır.
- **GitHub**, daha yeni bir sürüm olup olmadığını görmek için varsayılan olarak günde bir kez; bu,
  Settings → Updates içinde kapatılabilir. Ayrıca Python paket dizini (PyPI): uygulama kendini güncellediğinde ve
  indirme araçlarını güncel tutmak için varsayılan olarak günde bir kez; bu da aynı yerde kapatılabilir.
- **ntfy.sh**, yalnızca kullanıcı telefon bildirimlerini açarsa. Varsayılan olarak kapalıdır.
- **Discord ya da Telegram**, yalnızca kullanıcı bir ekip için uyarıları kendi webhook'u ya da
  botuyla kurarsa. Varsayılan olarak kapalıdır ve yalnızca seçilen uyarıların metni gönderilir.

Yine varsayılan olarak kapalı olan telefon uygulaması, kullanıcının kendi bilgisayarı tarafından kullanıcının kendi
ağındaki cihazlara sunulur ve internete hiçbir şey göndermez.

Tam bildirim [gizlilik sayfasında](https://tthostkit.github.io/privacy.html) yer alır ve
kurulum dosyası, herhangi bir şey kurulmadan önce buna bağlantı verir.

## Kurma ve kaldırma

Kurulum dosyası, herhangi bir şey yapmadan önce neyi ekleyeceğini (kısayollar ve Windows ile birlikte başlama; her birinin kendi
onay kutusu var) söyler, yönetici hakları gerektirmez ve Windows Settings → Apps altına
bir kaldırıcı kaydeder. Kaldırma, kullanıcının kayıtlarını, verilerini ve ayarlarını korur.

## Sorun bildirme

Bu proje için imzalanmış bir dosyanın SignPath'in kurallarını çiğnediğine inanıyorsanız
support@signpath.io adresine yazın. Başka her şey için [bir issue açın](https://github.com/tthostkit/tthostkit/issues).
