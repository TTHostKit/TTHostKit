# Soalan lazim: bagaimana saya…?

Jawapan ringkas, dikumpulkan mengikut apa yang anda cuba lakukan. Setiap satu menyatakan di mana hendak klik.

Tiga perkara berfungsi hampir di mana-mana dan patut dipelajari dahulu:

1. **Anak panah dan tiga titik** di hujung baris: anak panah membukanya, tiga titik membuka menunya. Klik kanan membuka menu yang sama.
2. **Ctrl+K** melompat ke mana-mana akaun, penonton, pengikut, halaman atau tindakan dengan menaip beberapa huruf.
3. **Halakan tetikus** pada mana-mana butang atau tetapan untuk petua satu baris.

## Kandungan

1. [Penyediaan](#1-getting-set-up)
2. [Akaun](#2-accounts)
3. [Makluman](#3-alerts)
4. [Menonton live](#4-watching-a-live)
5. [Merakam](#5-recording)
6. [Battle dan permainan](#6-battles-and-games)
7. [Main semula live yang lalu](#7-replaying-a-past-live)
8. [Orang: pemberi hadiah, penonton dan pengikut](#8-people-gifters-viewers-and-followers)
9. [Angka untuk hos](#9-numbers-for-hosts)
10. [Mencari](#10-searching)
11. [Siaran dan cerita](#11-posts-and-stories)
12. [Klip, reel dan eksport](#12-clips-reels-and-exports)
13. [Bergerak dalam apl](#13-getting-around)
14. [Storan, pembersihan dan privasi](#14-storage-clean-up-and-privacy)
15. [Kemas kini](#15-updates)
16. [Apabila ada masalah](#16-when-something-is-wrong)
17. [Tentang apl](#17-about-the-app)
18. [Menangkap dan berkongsi](#18-capturing-and-sharing)
19. [Analitik dan laporan](#19-analytics-and-reports)
20. [Pembantu live dan alat hos](#20-live-helpers-and-host-tools)
21. [Bekerja dengan pasukan](#21-working-with-a-team)

---

## 1. Penyediaan

### Bagaimana saya memasangnya?
Cara paling mudah: muat turun [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), buka dan tekan **Install**. Windows menunjukkan amaran biru kerana fail itu tidak ditandatangani dengan sijil berbayar: klik **More info**, kemudian **Run anyway**.

Atau tampal ini ke dalam PowerShell dan tekan Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Ia memasang apl, meletakkan ikon pada desktop dan dalam menu Start, dan memulakannya. Lihat [Bermula](getting-started.md).

### Bolehkah saya menggunakannya pada Mac?
Boleh, sebagai **beta yang belum dicuba pada Mac sebenar**. Ia dibina dan diuji pada mesin Mac GitHub sahaja, jadi sila laporkan apa yang anda temui. Buka **Terminal**, tampal baris ini dan tekan Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Ia meletakkan TT HostKit dalam folder Applications pengguna anda sendiri, tempat Launchpad dan Spotlight menemuinya. Ia tidak meminta kata laluan dan tidak memasang apa-apa yang lain. Jalankan baris yang sama sekali lagi untuk mengemas kini. Untuk membuangnya, tambah ` -s -- --uninstall` pada hujung baris; rakaman, data dan tetapan anda dikekalkan.

Apa yang berbeza pada Mac:

- Ia berada dalam **bar menu** di bahagian atas skrin, bukan dalam dulang.
- Makluman ada tajuk, teks dan bunyi, tetapi tiada butang atau gambar, dan Mac menyenaraikannya di bawah "Script Editor". Makluman pertama mungkin meminta anda membenarkan pemberitahuan.
- Rakaman memerlukan **ffmpeg**, yang tidak dipasang untuk anda. Dengan Homebrew: `brew install ffmpeg`.
- Rakaman apl itu sendiri hanya membawa bunyi pemain live, main semula dan siaran.
- Kali pertama anda merakam apl, Mac meminta kebenaran untuk TT HostKit merakam skrin: benarkan di System Settings → Privacy & Security → Screen Recording, kemudian mulakan rakaman sekali lagi.
- Binaan ini untuk Mac Intel. Mac Apple-silicon menjalankannya melalui Rosetta, yang Apple tawarkan untuk dipasang.
- **Start with Windows** dipanggil **Start at login**.

### Saya ada dua ikon "TT HostKit" pada Desktop, atau ikon itu tidak berbuat apa-apa. Mengapa?
Desktop anda dikongsi antara PC anda oleh OneDrive. Ikon yang dibuat pada satu PC menuju ke fail PC itu, jadi ia tidak berfungsi pada PC yang lain. Dari versi 2.0.6, pemasang membiarkan ikon PC lain dan memberi setiap PC ikonnya sendiri, bernama **TT HostKit (nama PC)**. Gunakan yang bernama PC ini, atau entri menu Start, yang tidak pernah dikongsi.

### Adakah saya perlukan akaun TikTok?
Tidak. Semuanya berfungsi pada halaman awam tanpa log masuk. Log masuk adalah pilihan; lihat [Bagaimana saya log masuk ke TikTok?](#how-do-i-sign-in-to-tiktok)

### Bagaimana saya menjadikannya bermula bersama Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** menentukan sama ada tetingkap dibuka atau ia bermula senyap dalam dulang. Ini berfungsi dalam salinan Microsoft Store juga.

### Bagaimana saya mengekalkannya berjalan apabila saya menutup tetingkap?
Settings → General → **Close button hides to tray**. Jika ini dimatikan, menutup tetingkap menamatkan apl. Untuk keluar dari dulang, klik kanan ikon dulang dan pilih **Quit**.

### Bagaimana saya bertukar antara gelap dan cerah?
Klik **Light** atau **Dark** di bahagian bawah bar sisi, atau pilih Settings → General → **Theme**.

### Bolehkah saya menggunakan apl dalam bahasa saya?
Boleh, jika ia salah satu daripada 26: English, Gujarati, Nepali, Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu dan Vietnamese. Pilih di salah satu daripada tiga tempat:

1. skrin pertama penyediaan, kali pertama apl bermula;
2. Settings → General → **Language**;
3. klik kanan ikon dulang → **Language**.

Apl bertukar serta-merta, tanpa mula semula, dan apl telefon mengikutinya. Bahasa Arab dan Urdu dipaparkan dari kanan ke kiri. Tarikh, nombor dan bentuk jamak mengikut bahasa. Tetingkap yang sudah dibuka sendiri, seperti main semula atau co-pilot, menunjukkan bahasa baharu apabila anda membukanya semula. Lihat [Language](user-guide.md#language) dalam panduan pengguna.

### Bagaimana saya kembali ke bahasa Inggeris?
Tekan butang bertanda **English** di sebelah senarai Language (Settings → General, atau skrin pertama penyediaan). Ia sentiasa ditulis dalam bahasa Inggeris, dengan glob di atasnya. Atau klik kanan ikon dulang → **Language** → **English**, entri pertama.

### Terjemahan salah. Bagaimana saya membetulkannya?
Terjemahan dibuat oleh mesin dan belum dibaca oleh penutur asli setiap bahasa, jadi pembetulan dialu-alukan. Dua cara:

1. [Buka isu](https://github.com/tthostkit/tthostkit/issues) dengan bahasa, teks seperti yang apl tunjukkan, di mana ia berada, dan apa yang sepatutnya tertulis.
2. Ubah sendiri: setiap bahasa ialah satu fail, `tthostkit/locale/<code>.json`, tempat setiap teks Inggeris ada terjemahannya di sebelah. Betulkan teks dan buka pull request. [Apl dalam bahasa lain](translating.md#8-translating-a-language) mempunyai langkah dan peraturannya, seperti mengekalkan setiap `{placeholder}` seperti asal.

### Mengapa sesetengah teks masih dalam bahasa Inggeris?
Beberapa perkara sengaja ditinggalkan dalam bahasa Inggeris atau seperti asalnya:

1. **Sembang, nama, nama hadiah dan tajuk live** dipaparkan seperti yang TikTok hantar. Apl tidak menterjemah apa yang orang tulis, dan nota anda sendiri kekal seperti yang anda taip.
2. **Beberapa butang sistem sendiri**, seperti Yes, No dan Cancel, kekal dalam bahasa Inggeris.
3. **Kata kunci yang anda taip.** Apabila tetapan meminta anda menaip kata kunci daripada senarai yang ditunjukkan, kata kunci itu ialah perkataan Inggeris yang ditunjukkan: apl hanya memahami yang itu.
4. **Nama** TT HostKit, TikTok, Discord, Telegram, ntfy dan ffmpeg, serta nama fail dan folder.
5. **Laman web, bantuan ini dan pemasang** hanya dalam bahasa Inggeris.
6. **Entri lama.** Makluman yang sudah ada dalam Activity kekal dalam bahasa ia ditulis.

Jika seluruh ayat apl itu sendiri dalam bahasa Inggeris sedangkan selebihnya diterjemahkan, terjemahan itu tiada atau ditolak kerana rosak: sila [laporkannya](https://github.com/tthostkit/tthostkit/issues).

### Bagaimana saya menyembunyikan atau menyematkan bar sisi?
Klik pin di bahagian atas bar sisi. Apabila tidak disematkan, ia mengecil menjadi ikon dan terbuka apabila anda menghalakan tetikus.

### Terlalu banyak tetapan. Yang mana penting?
Buka Settings → **Essentials**: dua dozen yang kebanyakan orang perlukan, pada satu halaman. Selebihnya berada dalam bahagiannya sendiri di bawah **Advanced**. Kotak carian melihat setiap tetapan dan memberitahu anda berapa banyak yang ditemui.

### Bagaimana saya menyembunyikan bahagian apl yang tidak pernah saya gunakan?
Settings → Essentials → **Show these areas**. Matikan Browse, Analytics, Search, Activity, Recordings atau live co-pilot dan ia keluar daripada menu. Tiada apa-apa dipadam; hidupkan semula bila-bila masa.

### Bagaimana saya melihat penyediaan kali pertama sekali lagi?
Settings → Essentials → **Run setup again**, di bahagian bawah halaman. Ia mengubah tetapan yang sama seperti halaman Settings.

### TikTok hanya berfungsi untuk saya melalui VPN. Ada apa-apa untuk ditetapkan?
Sambungkan VPN dan apl menggunakannya. Jika anda menggunakan proksi sebaliknya, masukkannya dalam Settings → Network → **Proxy**. Apabila TikTok tidak dapat dicapai, bar sisi menyatakan **Offline** dan semakan menunggu, bukan gagal.

### Bagaimana saya log masuk ke TikTok?
1. Pergi ke Settings → **TikTok account** dan tekan **Sign in to TikTok**.
2. Log masuk pada halaman TikTok sendiri, yang dibuka dalam apl. Apl tidak pernah melihat atau menyimpan kata laluan anda.
3. Pilihan: hidupkan **Use my sign-in for checks** supaya muat turun dan semakan menggunakan sesi anda.

Log keluar semula dari tempat yang sama.

---

## 2. Akaun

### Bagaimana saya melihat satu akaun sahaja di mana-mana?
Pilihnya dalam suis akaun di bahagian atas mana-mana halaman, di sebelah Back. Setiap halaman kemudian hanya menunjukkan akaun itu, sehingga anda menekan **✕** di sebelah suis atau memilih **All accounts**. Makluman tetap datang untuk setiap akaun. Lihat [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### Bagaimana saya menambah akaun untuk dipantau?
1. Buka **Accounts** dan tekan **Add account**.
2. Tampal @username atau pautan profil. Anda boleh menampal beberapa sekali gus.

Hanya nama pengguna dan pautan profil TikTok diterima. Semasa anda menampal, kotak itu menyatakan akaun mana yang akan ditambah dan bahagian mana yang bukan nama pengguna. Semakan pertama senyap: siaran sedia ada dicatat, tidak diumumkan.

### Bagaimana saya mengekalkan akaun di bahagian atas setiap senarai?
Buka akaun itu dan tekan **Pin**, atau klik kanan → **Pin to the top of every list**. Akaun yang disemat berada dahulu dalam setiap senarai akaun. **Unpin** dari tempat yang sama.

### Bagaimana saya menambah seseorang yang saya lihat dalam senarai?
Klik kanan mereka di mana-mana (pemberi hadiah, pengikut, tetamu, nama dalam sembang) dan pilih **Start watching this account**.

### Bagaimana saya berhenti memantau akaun?
1. Untuk menjedanya, buka akaun itu dan matikan **Monitoring**, atau klik kanan dan pilih **Pause monitoring**.
*Diubah dalam 2.3.1 (5 Disember 2026): tong sampah kini di bawah **More** → **Stop watching and remove…** pada akaun.*

2. Untuk membuangnya, buka akaun itu dan tekan ikon tong sampah. Kotak itu mengira fail yang disimpannya; tandakan **Also remove its library** dan ia dihantar ke Recycle Bin. Folder dengan rakaman yang ditandakan Keep for ever kekal di tempatnya.

### Bagaimana saya menyemak akaun sekarang juga?
Buka akaun itu dan tekan **Check now**, atau klik kanan dan pilih **Check now**. **F5** menyemak setiap akaun.

### Bagaimana saya memberi satu akaun tetapannya sendiri?
*Diubah dalam 2.3.1 (5 Disember 2026): **Overrides** kini di bawah **More** pada akaun, di sini dan dalam jawapan di bawah.*

Buka akaun itu dan tekan **Overrides**. Anda boleh menetapkan waktu semakan, rakaman, muat turun dan makluman sendiri. Tetapan yang ditandakan **per account** pada halaman Settings ialah yang boleh anda ganti.

### Bagaimana saya melihat sejarah pengikut sesebuah akaun?
Buka akaun itu. Tab **Overview** ada carta pengikut; pilih 24 jam, 7 hari, 30 hari atau semua.

### Mengapa akaun menunjukkan "Issue"?
Buka akaun itu dan baca baris di bawah butang. Sebab biasa ialah nama pengguna yang salah, akaun yang menjadi peribadi atau dibuang, atau TikTok menghadkan semakan seketika. Lihat [Apabila ada masalah](#16-when-something-is-wrong).

---

## 3. Makluman

### Bagaimana saya mematikan makluman untuk satu akaun?
Accounts → pilih akaun → **Overrides** → **Notifications** → tukar **Alerts on** kepada Custom dan matikannya. Akaun itu masih muncul dalam Activity; cuma pop timbul dan makluman telefon berhenti.

### Bagaimana saya memberi satu akaun bunyi makluman sendiri?
Accounts → pilih akaun → **Overrides** → **Notifications**. Tukar **Which sound** kepada Custom dan pilih bunyi Windows, **My own sound file** (fail .wav yang anda pilih di bawahnya) atau **No sound**. **Hear its alert** di bahagian atas memainkannya. Bunyi untuk semua yang lain ada dalam Settings → Notifications.

### Bagaimana saya mendapat makluman pada telefon saya?
1. Pasang apl **ntfy** percuma dari Play Store atau App Store.
2. Dalam Settings → **Notifications**, imbas kod QR dengan telefon anda dan ketik Subscribe.
3. Hidupkan **ntfy push to phone** dan tekan **Send test to phone**.

Jika ujian tidak sampai, lihat [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### Bolehkah saya menggunakan TT HostKit pada telefon saya?
Boleh, pada Wi-Fi rumah anda. Settings → **Phone app** → hidupkan **Phone app**, kemudian halakan kamera telefon anda pada kod dan buka pautan. Pelayar telefon anda menunjukkan siapa yang sedang live, setiap live yang disimpan dengan rakaman dan sembangnya, pemberi hadiah dan analitik, dan boleh memulakan rakaman. Tiada apa dipasang dan tiada apa dihantar ke internet. Panduan langkah demi langkah ialah [TT HostKit on your phone](phone.md#part-2-the-phone-app).

### Adakah apl telefon itu apl berasingan? Bolehkah saya membukanya pada tablet atau komputer lain?
Ia teman kepada apl pada PC anda, bukan apl berasingan: PC melakukan pemantauan dan rakaman, dan teman itu menunjukkannya. Ia halaman web yang PC anda sajikan, jadi mana-mana pelayar moden dalam rangkaian rumah anda boleh membukanya. Tablet mengimbas kod seperti telefon. Pada komputer lain, tekan **Copy link** dalam Settings → Phone app, hantar pautan kepada diri anda, dan buka di situ. Lihat [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Bagaimana saya memasangkan telefon?
1. Settings → **Phone app** → hidupkan **Phone app**. Jika Windows Firewall bertanya, benarkan pada rangkaian **Private**.
2. Letakkan telefon pada Wi-Fi yang sama dengan PC.
3. Halakan kamera telefon pada kod di halaman itu dan ketik pautan.

Untuk meletakkannya pada skrin utama: dalam Chrome ketik **⋮** → **Add to Home screen**; dalam Safari ketik **Share** → **Add to Home Screen**.

### Telefon saya tidak dapat membuka apl telefon. Mengapa?
Hampir selalu salah satu daripada tiga perkara: telefon berada pada data mudah alih atau Wi-Fi tetamu dan bukan Wi-Fi PC; Windows Firewall menyekatnya (benarkan **Python** pada rangkaian **Private**); atau VPN pada PC menyembunyikannya daripada rangkaian rumah anda (hidupkan "allow local network access" pada VPN). Setiap kes, dengan penyelesaiannya, ada dalam [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong).

### Bolehkah orang lain membuka apl telefon saya?
Hanya dengan kunci pemasangan, dan hanya dari rangkaian anda sendiri. Kunci anda sendiri ada di dalam kod yang anda imbas: jangan kongsi gambarnya. Jika ia mungkin bocor, tekan **New key** dalam Settings → Phone app: itu hanya menukar kod anda sendiri, jadi telefon yang dipasangkan dengannya mengimbas yang baharu, dan orang yang anda tambah mengekalkan pautan mereka sendiri. Untuk membenarkan pembantu masuk, jangan serahkan kod anda: [beri mereka pautan sendiri](#how-do-i-let-a-helper-use-the-phone-app). Apl telefon tidak pernah boleh memadam apa-apa, dan dengan **Let the phone make changes** dimatikan ia hanya boleh melihat.

### Bagaimana saya memainkan semula live pada telefon saya?
Dalam apl telefon buka **Replays**, ketik live yang bertanda **Recorded**, dan tekan main. Sembang, hadiah dan battle bergerak seiring video; ketik mana-mana baris, sorotan atau tetamu untuk terus ke situ. Rakaman yang disimpan sebagai MP4 dimainkan pada telefon.

### Bagaimana saya memilih apa yang saya dimaklumkan?
Settings → Notifications ada satu baris untuk setiap jenis peristiwa, dengan satu suis untuk pop timbul Windows dan satu untuk telefon anda. Peristiwanya ialah: mula live, live tamat, siaran baharu, cerita baharu, tetamu menyertai, akaun yang dipantau menjadi tetamu di tempat lain, orang yang dipantau dikesan dalam penonton, kata kunci disebut dalam sembang, nama panggilan, bio atau avatar berubah, pencapaian pengikut, rakaman selesai, live yang tidak dirakam, siaran meletup, live yang dirancang hampir bermula, siaran dimuat turun, ralat berulang, kemas kini apl, ringkasan mingguan. Sesetengah baris berada di bawah **Advanced** pada halaman itu.

### Bagaimana saya mendiamkan makluman seketika?
Klik **Quiet** di bahagian bawah bar sisi, atau klik kanan ikon dulang dan pilih **Do not disturb**. Semakan diteruskan; hanya makluman yang berhenti.

### Bagaimana saya mendapat makluman apabila satu perkataan disebut dalam sembang live?
Settings → Live → **Chat keywords to alert on**. Masukkan perkataan yang dipisahkan koma, contohnya nama anda atau "collab". Koma papan kekunci Jepun, Cina, Arab atau Urdu berfungsi sama seperti koma biasa.

### Bagaimana saya mendapat makluman apabila seseorang tertentu muncul dalam live orang lain?
Settings → **Guests & audience** → **Extra people to spot**. Masukkan @username mereka. Orang yang sudah anda pantau dikesan secara automatik. Apl melihat orang yang bersembang, memberi hadiah, menyukai, mengikut, berkongsi atau tersenarai; ia tidak dapat melihat penonton senyap mengikut nama melainkan TikTok melaporkan mereka menyertai.

### Bagaimana saya mendapat makluman apabila seseorang menyertai live sebagai tetamu?
Tetamu hos yang dipantau dikesan secara automatik. Untuk dimaklumkan tentang setiap tetamu, hidupkan Settings → Guests & audience → **Alert on every guest**.

### Bagaimana saya mengubah kelajuan ia mengesan sesuatu?
*Dibetulkan 5 Disember 2026: sejak versi 2.2.1 live disemak setiap minit secara lalai, bukan setiap 2 minit seperti baris berikut.*

Settings → **Monitoring**. Secara lalai live disemak setiap 2 minit, profil setiap 15, siaran setiap 20 dan cerita setiap 30. Masa yang lebih pendek merentasi banyak akaun berisiko TikTok menghadkan anda.

Sekitar waktu sesebuah akaun biasanya live (dari setengah jam sebelum hingga sejam selepas, berdasarkan live-nya dalam empat minggu lepas) semakan live dijalankan dua kali lebih kerap, tidak pernah lebih kerap daripada setiap 30 saat. Matikan ini dengan Settings → Monitoring → **Check more often near usual live times**. Satu semakan live yang gagal dicuba lagi selepas 15 saat; selepas kegagalan berulang, tempoh menunggu terpanjang ialah 10 minit. Selagi TikTok langsung tidak dapat dicapai, apl menguji sambungan setiap 20 saat.

**Selepas mengemas kini ke 2.2.1 sela saya berubah.** Jika tetapan anda masih mempunyai nilai lalai lama (120 saat untuk live, 3600 saat untuk tempoh menunggu terpanjang, 60 saat untuk ujian sambungan), ia berpindah ke nilai baharu sekali. Nilai yang anda pilih sendiri dibiarkan, dan anda boleh menetapkan semula nilai lama dalam Settings → Monitoring.

### Saya tidak mendapat pop timbul pada Windows. Mengapa?
Semak Windows Settings → System → Notifications → TT HostKit, dan matikan Do Not Disturb atau Focus. Kemudian tekan **Test Windows toast** dalam Settings → Notifications.

---

## 4. Menonton live

### Bagaimana saya menonton live?
1. Buka **Live**. Orang yang sedang live berada di bahagian atas senarai.
2. Klik salah seorang. Video dimainkan di sebelah kiri dengan tab di sebelah kanan.

Butang **Watch** juga muncul pada Dashboard, dalam makluman, dan dalam setiap menu klik kanan semasa seseorang sedang live.

### Apakah tab di sebelah video?
| Tab | Apa yang ditunjukkan |
|---|---|
| Chat | Komen, hadiah, ikutan dan penyertaan semasa ia berlaku |
| Gifts | Setiap hadiah, yang terbaharu dahulu |
| Top gifters | Semua yang memberi hadiah sejak apl bersambung, dengan diamond, hadiah dan bahagian |
| Ranking | Papan pendahulu TikTok sendiri untuk bilik |
| People | Semua yang dilihat dalam bilik dan apa yang setiap orang lakukan |
| Guests | Siapa yang berada di skrin bersama hos |
| Stats | Sedang menonton, puncak, jumlah penonton, masa, komen, hadiah, diamond, pemberi hadiah, ikutan, suka |

### Bagaimana saya melihat pemberi hadiah teratas dan angka penuh untuk seluruh live yang dirakam?
Buka main semula dan pilih tab **Whole live**. Ia ada angka akhir, kedudukan penuh pemberi hadiah, bagaimana pemberian diagihkan, hadiah terbesar, jenis hadiah, battle, permainan dan penyembang paling aktif. Pada tab **Top gifters**, tukar dari **Up to this moment** kepada **Whole live** untuk kedudukan akhir.

### Mengapa Top gifters berbeza daripada Ranking?
Ia mengukur perkara yang berbeza. **Top gifters** ialah kiraan apl sendiri bagi diamond daripada hadiah yang dilihatnya selepas bersambung. **Ranking** ialah papan pendahulu TikTok dalam mata TikTok, yang boleh termasuk pemberian sebelum apl menyertai. TikTok hanya menghantar beberapa teratas semasa; apl menyimpan semua yang pernah disenaraikan.

### Bolehkah saya melihat semua orang yang sedang menonton?
Tiada alat yang boleh menyenaraikan setiap penonton senyap. Tab **People** menyenaraikan semua yang TikTok laporkan: orang yang bersembang, memberi hadiah, menyukai, mengikut, berkongsi, menyertai atau tersenarai. Tapis mengikut Gifters, Chatters, Followed or shared, Likers, atau Only watched.

### Bagaimana saya mencari seseorang daripada sembang?
Klik atau klik kanan nama mereka dalam sembang. Menu menawarkan profil mereka, Gifter profile mereka, komen dan hadiah mereka, dan Start watching.

### Bagaimana saya menandakan detik untuk dikunjungi semula?
Tekan **Mark** dalam pemapar, atau **Ctrl+M**. Tanda dipaparkan sebagai sorotan untuk live itu.

### Bagaimana saya membuka halaman TikTok mereka?
Tekan **Profile**, atau butang kompas dalam pemapar. Ia dibuka dalam pelayar apl sendiri (halaman **Browse**).

### Bagaimana saya menjadikan pemapar terbuka sendiri apabila seseorang mula live?
Settings → Live → **Auto-open live viewer**. Gunakan Overrides untuk melakukannya bagi satu akaun sahaja.

---

## 5. Merakam

### Bagaimana saya menjadikan rakaman mengambil ruang yang lebih kecil?
Settings → Live → **Make recordings smaller**. Selepas live tamat, apl mengekod semula rakaman pada tahap yang anda pilih: Light, Balanced, Strong, Smallest, atau Custom dengan angka anda sendiri. Ia menggunakan pemproses seketika dan tidak pernah menyentuh rakaman sehingga yang lebih kecil siap. Untuk melakukannya bagi satu akaun sahaja, tetapkan dalam Overrides → Live & recording akaun itu.

### Bagaimana saya menyimpan hanya beberapa rakaman terakhir sesebuah akaun?
Settings → Live → **Recordings to keep per account**. 0 menyimpan semuanya. Dengan 5, yang keenam terbaharu dan lebih lama dihantar ke Recycle Bin selepas setiap rakaman baharu. Setiap akaun boleh mempunyai nombornya sendiri dalam Overrides.

### Bagaimana saya merakam live?
Tekan **Record** dalam pemapar. Butang itu menunjukkan dengan jelas apabila rakaman hidup. Tekan sekali lagi untuk berhenti.

### Bagaimana saya merakam setiap live secara automatik?
Settings → Live → **Auto-record lives**. Untuk merakam beberapa akaun sahaja, biarkan ini mati dan hidupkan dalam **Overrides** setiap akaun.

### Ke mana rakaman pergi?
`Recordings\<username>` di dalam folder data anda. Dalam apl: halaman **Recordings** menyenaraikan setiap rakaman setiap akaun, dan tab **Recordings** sesebuah akaun menyenaraikan miliknya sendiri. About → Locations menunjukkan folder.

### Apa yang saya perlukan untuk merakam?
ffmpeg. Jika rakaman tidak bermula, jalankan `winget install Gyan.FFmpeg`, atau tetapkan laluan dalam Settings → Live → **ffmpeg**.

Salinan Microsoft Store tidak pernah memasang ffmpeg sendiri (apl Store tidak boleh memuat turun program), jadi pada salinan itu pasangnya sekali dengan baris di atas.

### Bagaimana saya menghentikan rakaman memenuhkan cakera saya?
1. Settings → Live → **Maximum recording length** dan **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) boleh membuang rakaman yang lebih lama daripada beberapa hari, atau mengekalkan rakaman di bawah satu saiz.

### Bolehkah saya memulakan semula apl semasa ia merakam?
Boleh. Keluar dari dulang, atau memulakan semula selepas kemas kini, menyelesaikan fail rakaman dahulu. Fail baharu bermula apabila apl bersambung semula, dan Replay menyambung kedua-duanya pada satu garis masa.

### Di mana saya melihat setiap rakaman?
Buka **Recordings** dalam menu (Ctrl+5): setiap rakaman daripada setiap akaun, yang terbaharu dahulu. Cari mengikut nama atau tarikh, atau pilih satu akaun. **Play** membukanya dengan sembang dan hadiahnya.

### Bagaimana saya tahu rakaman berfungsi?
Recordings → **Status and missed lives**. Kad itu menyatakan **Recording**, **Armed** atau **Not armed** dalam satu ayat, menyenaraikan akaun mana yang dirakam sendiri dan mengapa yang lain tidak, dan menunjukkan ruang kosong pada pemacu rakaman.

### Bagaimana saya memastikan rakaman tidak pernah dipadam?
Pada halaman **Recordings** pilihnya dan tekan **Keep for ever** (ia juga ada dalam menu tiga titik, dan pada tab Recordings sesebuah akaun). Tiada pembersihan membuangnya, atau sembang dan hadiah livenya, walau apa pun peraturannya, dan "Recordings to keep per account" melangkaunya. Memadamnya dengan tangan bertanya anda tentangnya mengikut nama dahulu.

### Bagaimana saya tahu live tidak dirakam?
Anda mendapat makluman yang menyatakan sebabnya, contohnya cakera penuh atau ffmpeg tidak ditemui, dan live itu disenaraikan di bawah **Recordings → Status and missed lives** dan pada Dashboard. Live yang dirakam sebahagian sahaja turut disenaraikan, dengan apa yang tiada.

### Apl ditutup malam tadi. Adakah saya terlepas live?
Apl tidak dapat tahu, jadi ia menyatakannya: akaun yang anda rakam mendapat catatan "may have been missed" dengan masa apl ditutup, di bawah Recordings → Status and missed lives. Ia dicatat hanya apabila apl tiada selama dua puluh minit atau lebih, dan tiada makluman untuknya.

### Bagaimana saya mendapatkan satu rakaman ke telefon saya?
Pada halaman Recordings tekan tiga titik pada rakaman → **Send to phone…** dan imbas kod dengan telefon yang dipasangkan dengan apl telefon, pada Wi-Fi yang sama. Ia dimainkan di situ dan pelayar telefon boleh menyimpannya. Tiada kunci dalam kod itu, jadi telefon yang tidak dipasangkan diminta memasangkan dahulu. Apl telefon mesti dihidupkan.

---

## 6. Battle dan permainan

### Bagaimana saya melihat skor battle?
Buka live. Apabila hos berada dalam battle, bar skor muncul di atas video dengan kedua-dua skor, masa berbaki dan penyokong teratas setiap pihak. Ia menunjukkan keputusan apabila battle tamat.

### Bagaimana dengan battle berpasukan?
Bar menganggap setiap pasukan sebagai satu pihak, dinamakan mengikut hosnya, dengan jumlah pasukan dan mata setiap hos di bawahnya. Dengan tiga atau lebih hos atau pasukan ia menjadi senarai berkedudukan. TikTok menamakan hos apabila battle bermula, jadi jika anda menyertai pertengahan battle, hos tanpa nama dipaparkan sebagai "Host" dengan hujung id mereka sehingga battle seterusnya bermula.

### Apakah papan dalam live berbilang tetamu?
Apabila beberapa orang berada di skrin, TikTok memberi setiap seorang mata. Apl menunjukkannya sebagai papan berkedudukan di atas video: semua orang di skrin, yang terbaik dahulu, dengan hos ditandakan.

### Adakah skor disimpan?
Ya, bersama sembang, dari versi 1.4.0 (battle) dan 1.5.0 (mata berbilang tetamu). Replay menunjukkannya pada detik yang sedang dimainkan, dan tab **Stats** live yang lalu menyenaraikan battle dan permainannya. Live yang disimpan oleh versi lebih lama tiada skor tersimpan.

---

## 7. Main semula live yang lalu

### Bagaimana saya memainkan semula live yang lalu?
1. Buka **Live** dan pilih akaun (akaun luar talian disenaraikan di bawah yang sedang live).
2. Pilih **Past lives** dan buka live itu: tekan anak panah di hujung barisnya, atau klik dua kali.
3. Tab **Replay** memainkan rakaman dengan sembang dan hadiah bergerak seiring.

Anda juga boleh membuka rakaman pada halaman **Recordings**, atau klik kanan mana-mana live yang lalu dan pilih **Replay with chat and gifts**.

### Apa yang boleh saya lakukan dalam Replay?
1. Klik mana-mana baris untuk melompatkan video ke situ.
2. Gunakan garis masa: ungu ialah yang dirakam, tanda kuning ialah hadiah terbesar, biru ialah tetamu menyertai, merah menandakan battle bermula atau tamat. Halakan dekat tanda untuk membaca apa itu; klik untuk melompat ke sejurus sebelumnya. Kunci di bawah bar menamakan warnanya.
3. Gunakan tab yang sama seperti live. Setiap satu menunjukkan live seperti keadaannya pada detik yang dimainkan, jadi Top gifters dan Ranking terisi semasa rakaman dimainkan.
4. Tapis sembang mengikut jenis, atau cari di dalamnya.
5. Tukar kelajuan sehingga 4×. **Space** memainkan dan menjeda; **Left** dan **Right** bergerak 10 saat.

### Bagaimana jika live tidak dirakam?
Replay masih berfungsi. Ia melangkah melalui sembang dan hadiah mengikut jamnya sendiri, tanpa video.

### Di mana senarai pemberi hadiah teratas untuk seluruh live?
Buka live yang lalu dan klik tab **Gifts** di sebelah Replay. **Top gifters** ialah jadual pertama. Dalam Replay itu sendiri, tab **Top gifters** menunjukkan kedudukan sehingga detik yang dimainkan.

### Bagaimana saya terus melompat ke hadiah, tetamu atau sorotan?
Klik dua kali padanya dalam tab **Gifts**, **People** atau **Stats** live yang lalu. Replay dibuka pada detik itu.

### Bagaimana saya melihat angka live yang lalu?
Tab **Stats** live yang lalu: masa live, penonton puncak, komen, diamond, anggaran pendapatan, pengikut baharu, carta minit demi minit, battle, permainan dan sorotan.

---

## 8. Orang: pemberi hadiah, penonton dan pengikut

### Bagaimana saya mengetahui segala-galanya tentang seorang pemberi hadiah?
Klik kanan mereka dalam mana-mana senarai dan pilih **Gifter profile**. Ia menunjukkan:

1. segmen mereka (whale, regular, new, lapsed, one-time, occasional) dan sama ada pemberian mereka meningkat atau menurun;
2. diamond, anggaran nilai, kedudukan dan bahagian, live yang mereka beri hadiah, purata setiap live dan hadiah terbesar;
3. bila dalam live mereka biasanya memberi, dan berapa banyak semasa battle atau dengan tetamu di skrin;
4. jadual live demi live dan hadiah kegemaran mereka.

Pilih **All time**, 90, 30 atau 7 hari, atau **One live** di bahagian atas; setiap angka mengikutinya.

### Bagaimana saya melihat siapa penyokong terbesar saya?
Analytics → Gifters → **Gifters** menyenaraikan setiap pemberi hadiah dengan segmen dan aliran; tapis mengikut segmen atau cari mengikut nama. Gifters → **Supporters** menyenaraikan semua yang memberi hadiah atau bersembang.

### Bagaimana saya melihat siapa yang memberi lebih banyak, dan siapa yang semakin menjauh?
Analytics → Gifters → Gifters ada senarai **Rising**, **Slipping away** dan **New gifters**, dan **Who comes back**: daripada pemberi hadiah kali pertama setiap live, berapa ramai yang memberi lagi.

### Bagaimana saya mencari penyokong yang berhenti datang?
Analytics → Gifters → Supporters → **Gone quiet** menyenaraikan penyokong teratas yang terlepas live terbaru anda. Tetapkan berapa banyak dalam Settings → Insights & clips → **Gone quiet after**.

### Bagaimana saya menyimpan nota peribadi tentang penonton?
Analytics → Gifters → Supporters → buka penonton dan taip dalam kotak nota. Nota kekal pada PC anda, melainkan anda menghidupkan **Show notes about viewers in the phone app** (Settings → Phone app); kemudian semua yang dipasangkan dengan apl telefon boleh membacanya. Kotak itu menyatakan yang mana: "Private note (only on this PC)" atau nota yang boleh dibaca orang yang dipasangkan.

### Bagaimana saya melihat pengikut dan yang diikuti sesebuah akaun?
Buka akaun itu dan pilih **Followers** atau **Following**. Senarai menunjukkan 100 pada satu masa dengan **Show more**, dan **Search** mencapai seluruh senarai. **No longer listed** menunjukkan orang yang pergi.

### Bagaimana saya mengeksport pengikut ke hamparan?
Buka akaun → Followers (atau Following) → **Export CSV**.

### Mengapa senarai pengikut mengandungi kurang orang daripada yang profil nyatakan?
TikTok hanya memberikan sebahagian senarai besar, dan bahagian yang berbeza setiap kali. Apl menyimpan semua yang pernah diberikan. Atas sebab itu tiada sesiapa ditandakan "no longer listed" melainkan hampir seluruh senarai kembali.

### Bagaimana saya membuka profil TikTok seseorang?
Klik kanan mereka dan pilih **View profile** (dalam apl) atau **Open profile in web browser**. Klik dua kali pengikut atau penonton berkedudukan melakukan perkara yang sama.

### Bagaimana saya melihat segala yang dikatakan atau dihantar seseorang?
Klik kanan mereka dan pilih **Find their comments and gifts**. Search dibuka pada orang itu merentasi setiap live yang disimpan.

---

## 9. Angka untuk hos

Semua di sini dikira daripada live yang apl sambungkan. Pantau akaun anda sendiri untuk mendapat angka anda sendiri.

### Bagaimana saya melihat prestasi live saya secara keseluruhan?
Analytics → Host → **Scorecard**. Ia memberi ringkasan dalam ayat biasa, lapan angka utama dengan perubahan terkini berbanding lebih awal, carta live demi live yang boleh anda tukar antara sembilan ukuran, setiap live dalam satu jadual, kesetiaan penonton dan rekod battle anda.

### Bagaimana saya melihat laporan satu live?
Analytics → Host → **Broadcasts** → klik live itu; laporannya dipaparkan di bawah. Atau bukanya dari Live → Past lives.

### Bagaimana saya melihat hadiah yang saya terima?
Analytics → Gifters → **Gifts**: jumlah dan nilai, pemberi hadiah teratas, jenis hadiah, hadiah terbesar, saiz hadiah, bila hadiah tiba, streak dan segmen pemberi hadiah.

### Bagaimana saya melihat live atau siaran mana yang membawa pengikut?
Analytics → Audience → **Followers**. Setiap pertambahan atau kehilangan dikreditkan kepada live atau siaran terakhir sebelumnya. Senarai pengikut dibaca semula kira-kira sekali sehari, jadi perubahan hanya diketahui dalam lingkungan masa itu.

### Bagaimana saya melihat prestasi siaran?
Analytics → **Posts**. Scoreboard membandingkan setiap siaran dengan kebiasaan anda, dan **Post by post** menunjukkan lengkung satu siaran. Tontonan dan suka disampel dari semasa ke semasa, jadi lengkung terbina dari hari anda bermula.

### Bagaimana saya melihat tetamu mana yang membantu?
Analytics → Audience → **Guests** membandingkan masa setiap tetamu di skrin dengan yang lain dalam live yang sama, dan menunjukkan penonton yang dikongsi antara hos yang anda pantau.

### Bagaimana saya mencari masa terbaik untuk live?
Analytics → Host → **Best times**: peta haba minggu mengikut jam. Satu jam memerlukan sekurang-kurangnya 10 minit masa live untuk dikira.

### Bagaimana saya menggunakan co-pilot semasa live saya sendiri?
Tekan **Co-pilot** dalam Analytics, atau butang mata dalam pemapar. Tetingkap kecil kekal di atas menunjukkan soalan yang belum dijawab, penyokong yang kembali, penyembang kali pertama dan sasaran anda. Klik soalan sebaik anda menjawabnya. Tetapkan sasaran anda dalam Settings → **Live co-pilot**.

### Bagaimana saya mendapat ringkasan mingguan?
Tekan **Weekly digest** dalam Analytics untuk membuatnya sekarang. Ia juga dibuat pada hari dan masa dalam Settings → **Weekly digest**, dan tajuknya boleh dihantar ke telefon anda.

---

## 10. Mencari

### Bagaimana saya mencari komen, hadiah atau orang dalam mana-mana live yang disimpan?
Buka **Search**. Taip perkataan, kemudian sempitkan:

1. mengikut jenis: sembang, hadiah, ikutan, tetamu atau battle;
2. mengikut akaun dan mengikut tempoh;
3. mengikut orang (**From**);
4. mengikut saiz hadiah (**Gifts from N diamonds**).

Klik dua kali hasil untuk memainkan semula detik tepat itu. **Export CSV** menyimpan hasilnya.

### Bagaimana saya mencari hadiah terbesar merentasi semua live saya?
Search → **Gifts** → tetapkan **Gifts from 500 diamonds** (atau mana-mana saiz).

### Bagaimana saya mencari apa yang apl perhatikan, bukan apa yang dikatakan?
Buka **Activity** dan gunakan penapis serta kotak carinya. Klik kanan entri untuk **Replay this moment of the live**.

### Bagaimana saya melompat ke akaun atau halaman dengan cepat?
Tekan **Ctrl+K** dan taip. Ia menemui akaun, penonton, pengikut, halaman dan tindakan.

---

## 11. Siaran dan cerita

### Bagaimana saya menyimpan siaran baharu secara automatik?
Ia dihidupkan secara lalai: Settings → Posts → **Auto-download new posts** dan **Auto-download stories**. Cerita hilang selepas 24 jam, jadi setiap cerita yang ditemui disimpan.

### Bagaimana saya menyimpan siaran yang wujud sebelum saya menambah akaun?
Settings → Posts → **Download existing posts at first check**, sebelum menambah akaun. Untuk akaun yang sudah ditambah, klik kanan mana-mana siaran dan pilih **Download all not yet saved**.

### Bagaimana saya menyimpan atau membuka satu siaran?
Klik kanan padanya untuk **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** dan **Copy link**.

### Bagaimana saya menonton siaran dalam apl?
Buka **Browse**, pilih akaun dan klik video. Ia dimainkan dalam panel di sebelah kanan.

### Di mana siaran yang disimpan?
`Downloads\<username>` dalam folder data anda, atau tab **Posts & stories** akaun itu.

### Bagaimana prestasi siaran berbanding kebiasaan saya?
Analytics → Posts → **Scoreboard** menyenaraikan setiap siaran dengan tontonan, suka dan kadar sukanya, dan tontonannya selepas 1 jam, 24 jam dan 7 hari, masing-masing ditandakan di atas, di bawah atau biasa. Kebiasaan anda ialah nilai tengah 20 siaran lain terkini akaun itu pada usia yang sama. Lihat [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Mengapa siaran menunjukkan – dan bukan tontonannya selepas 1 jam atau 24 jam?
Apl mencatat tontonan setiap siaran terkini kira-kira setiap jam dan mengira angkanya antara dua bacaan di sekitar detik itu. Jika ia tidak berjalan ketika itu, atau siaran sudah lama semasa anda menambah akaun, tiada bacaan yang cukup dekat, jadi ia menunjukkan – dan tidak meneka.

### Mengapa tiada apa ditandakan di atas atau di bawah?
Siaran dibandingkan dengan sekurang-kurangnya 5 siaran lain yang mempunyai bacaan pada usia yang sama. Sehingga akaun mempunyai sebanyak itu, scoreboard menunjukkan angka tanpa keputusan. Ubah 5 itu dalam Settings → Goals & reports → Analytics.

### Adakah siaran masih berkembang, atau sudah selesai?
Analytics → Posts → **Growth**. Siaran selesai apabila bacaan 24 jam terakhirnya menambah kurang daripada 2% kepada tontonannya. Paparan itu juga menunjukkan berapa lama siaran yang selesai mencapai 95% tontonannya, dan lengkung untuk setiap siaran terbaharu.

### Apakah makluman "post is taking off"?
Siaran berusia antara 1 jam dan 3 hari mempunyai sekurang-kurangnya 3 kali tontonan yang biasa siaran anda ada pada usia yang sama. Anda dimaklumkan sekali bagi setiap siaran, pada PC dan pada telefon anda. Matikannya, atau matikan untuk satu akaun, dalam Settings → Notifications → **A post is taking off**. Ubah 3 itu dalam Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Bila masa terbaik untuk menyiarkan?
Analytics → Posts → **Best time to post** membandingkan hari dalam minggu dan jam menyiarkan dengan tontonan pada 24 jam. Hari atau jam terbaik dinamakan hanya apabila sekurang-kurangnya dua mempunyai 3 siaran setiap satu; sebelum itu ia menyatakan "not enough posts yet". Ia menunjukkan apa yang berjalan baik setakat ini, bukan apa yang menyebabkannya.

---

## 12. Klip, reel dan eksport

### Bagaimana saya memotong klip daripada live?
Analytics → Host → Broadcasts → pilih live → tekan **Clip** di sebelah sorotan. Live itu mesti telah dirakam. Tetapkan lead-in dan lead-out dalam Settings → Insights & clips.

### Adakah klip dengan kapsyen menggunakan apa yang saya katakan?
Tidak. Dalam replay, **Clip with captions…** membakar sembang tersimpan bagi bahagian itu, sehingga sepuluh minit. Apl tidak mempunyai speech-to-text. Ia memerlukan rakaman dan ffmpeg.

### Bagaimana saya membuat reel sorotan?
Analytics → Host → Broadcasts → pilih live → **Highlight reel**. Ia memotong detik terbaik menjadi satu video menegak. Tetapkan panjang dan kapsyennya dalam Settings → Insights & clips.

### Apa yang boleh saya eksport daripada live?
Analytics → Host → Broadcasts → **Export**: laporan siaran (HTML), senarai bab, penanda sorotan (CSV), penanda DaVinci Resolve (EDL), sembang sebagai sari kata (SRT) dan sembang serta hadiah (CSV).

### Bagaimana saya mengeksport senarai?
Klik kanan mana-mana senarai atau jadual dalam apl dan pilih **Export this list (CSV)**. Seluruh senarai disimpan, termasuk baris di sebalik "Show more". **Copy this list** meletakkannya pada papan keratan, sedia untuk ditampal ke hamparan. Top gifters, Ranking, People dan jadual Whole live juga ada butang **Export**.

### Bagaimana saya mengeksport sembang dan hadiah sesebuah replay?
Dalam Replay, klik kanan senarai Chat atau senarai Gifts → **Export this list (CSV)**. Setiap baris ada masa dalam live, tarikh dan masa, siapa, apa dan diamond. Senarai Chat mengeksport apa yang ditunjukkan oleh penapis dan carinya.

### Ke mana eksport pergi?
Folder `Exports` dalam folder data anda. Apl membuka folder itu apabila eksport selesai.

---

## 13. Bergerak dalam apl

### Apa yang klik kanan lakukan?
| Klik kanan pada | Anda mendapat |
|---|---|
| Akaun | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Orang | View profile, open in web browser, copy username, Gifter profile, supporter history, komen dan hadiah mereka, start watching |
| Live yang lalu | Replay, angka, hadiah, orang, tetingkap sendiri, eksport, tunjuk rakaman |
| Rakaman | Play with chat and gifts, pemain video anda, show in folder, send to phone, keep for ever, delete |
| Entri aktiviti | Replay detik itu, hadiah dan orang live itu, buka siaran atau fail, serta orang dan akaunnya |
| Siaran atau rakaman | Open, save, download, show in folder |

### Apakah anak panah dan tiga titik di hujung baris?
Anak panah membuka baris itu: ia memainkan rakaman, membuka live, atau melompat ke detik itu. Klik dua kali dan Enter melakukan perkara yang sama. Tiga titik membuka menu baris, yang sama dengan yang dibuka klik kanan. Satu klik hanya memilih baris. Dalam senarai sembang dan hadiah Replay satu klik melompat ke detik itu.

### Apakah pintasan papan kekunci?
| Kekunci | Fungsi |
|---|---|
| Ctrl+K | Lompat ke apa-apa |
| Ctrl+1 hingga Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (menu dari atas) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (juga butang pada halaman About) |
| F5 | Semak setiap akaun sekarang |
| Ctrl+M | Tandakan detik ini dalam live |
| Space, Left, Right | Dalam Replay: main atau jeda, ke belakang atau ke depan 10 saat |
| Ctrl+W | Sembunyikan tetingkap |
| Esc | Tutup tetingkap Replay atau profil |

### Apa yang ada dalam menu dulang?
Klik kanan ikon dulang untuk: buka apl, siapa yang live, siaran terkini, semak semua sekarang, jeda pemantauan, jangan ganggu, buka muat turun, tetapan, bahasa dan keluar.

### Senarai berhenti pada 100 orang. Bagaimana saya melihat selebihnya?
Tekan **Show more** di bawah senarai untuk 100 yang seterusnya.

### Bagaimana saya mengisih senarai?
Klik tajuk lajur. Klik lagi untuk membalikkan, dan kali ketiga untuk susunan asal. Seluruh senarai diisih, termasuk baris di sebalik "Show more".

### Bagaimana saya melebarkan lajur atau panel?
Seret tepi tajuk lajur; klik dua kali untuk muat. Seret ruang antara dua panel (senarai dan apa yang dibukanya) untuk mengubah saiznya; apl mengingati di mana anda meninggalkannya.

### Bagaimana saya melihat apa di sebalik sesuatu angka?
Klik kanan baris → **Details**. Pada seseorang: setiap hadiah, komen dan ikutan mereka dalam live yang dipaparkan. Pada jenis hadiah: siapa yang menghantarnya. Pada jalur saiz hadiah, sorotan atau battle: semua di dalamnya. Klik dua kali baris dalam Details untuk memainkan detik itu.

---

## 14. Storan, pembersihan dan privasi

### Di mana fail saya?
About → Locations menyenaraikan setiap folder. Folder data lalai ialah `%LOCALAPPDATA%\TTHostKit\Data`; ubahnya dalam Settings → Storage. Tetapan berada dalam `%APPDATA%\TTHostKit\settings.json`.

### Bagaimana saya mengosongkan ruang?
1. Buka About → **Manage data** (atau Ctrl+K dan taip "manage").
2. Tandakan satu jenis data dan nyatakan berapa lama ia boleh bertahan. Anda juga boleh menghadkan ruang yang diambil rakaman.
3. Baca **Would be removed**, kemudian tekan **Clean up now**.

Fail dihantar ke Recycle Bin. Fail sementara, log dan entri pangkalan data dipadam selama-lamanya. Fail yang sedang ditulis tidak pernah disentuh.

### Bagaimana saya membersihkan secara automatik?
Dalam **Manage data**, tetapkan peraturan, tekan **Save these rules** dan hidupkan **Automatic clean-up**. Ia mati sehingga anda menghidupkannya, dan ia hanya membuang apa yang peraturan tersimpan anda nyatakan.

### Bagaimana saya membersihkan satu akaun sahaja?
Dalam Manage data, pilih akaun di bawah **Apply to**.

### Bagaimana saya memadam sembang yang disimpan?
Buka akaun → **Chat logs**, pilih satu atau lebih dan tekan Delete, atau gunakan menu untuk membuang yang lama atau semuanya. Ia dihantar ke Recycle Bin. Membuang sembang sesebuah live membuangnya daripada Replay, Search dan Analytics.

### Penonton meminta saya membuang data mereka. Bagaimana saya melakukannya?
1. Klik kanan mereka dalam mana-mana senarai (sembang, pemberi hadiah, penyokong, pengikut, tetamu, hasil carian), atau tekan tiga titik pada baris mereka, dan pilih **Erase this person's data…**.
2. Baca apa yang apl simpan tentang mereka: baris sembang dan hadiah mereka, tempat mereka dalam senarai tetamu dan kedudukan, entri senarai pengikut mereka, nota anda tentang mereka dengan versi terdahulunya, gambar tersimpan mereka.
3. Tekan **Erase**.

Ia dipadam selama-lamanya, tidak dipindahkan ke Recycle Bin. Baris orang lain kekal seperti asal. Jika kotak menyatakan live masih berjalan, padam sekali lagi selepas live itu tamat: sembang live yang sedang berjalan tidak disentuh.

**Do not store this person again** ditandakan untuk anda. Dengannya apl mengecualikan mereka daripada setiap live, senarai dan makluman kemudian. Untuk mengenali mereka ia menyimpan tanda kacau ID TikTok mereka, bukan nama mereka. Mereka masih dipaparkan dalam pemapar live semasa live berjalan; tiada apa-apa daripadanya disimpan.

### Apa yang kekal apabila saya memadam seseorang?
1. Rakaman, klip, tangkapan skrin dan kad. Video atau gambar tidak boleh dibuang seorang daripadanya; padam fail jika ia menunjukkan mereka.
2. Fail yang anda eksport. Kotak itu memberitahu berapa fail dalam `Exports` menamakan mereka.
3. Apa yang orang lain taip tentang mereka dalam sembang.
4. Jumlah sesebuah live, seperti diamond dan komennya. Ia angka biasa.
5. Apa-apa yang sudah dihantar: laporan, makluman Discord atau Telegram, fail yang dibuat untuk PC lain.

Salinan pangkalan data dalam `Backups` turut dibersihkan: yang harian, dan yang disimpan apabila anda mengimport fail daripada PC lain (dengan "before-import" atau "replaced" dalam namanya).

Seseorang ditemui melalui ID TikTok mereka, jadi orang lain dengan nama paparan yang sama tidak pernah disentuh. Akaun yang anda pantau tidak dipadam dengan cara ini: [buang akaun itu](#how-do-i-stop-watching-an-account) sebaliknya.

### Bagaimana saya menyimpan semula orang yang dipadam?
Klik kanan mereka (dalam pemapar live yang mereka ada) dan pilih **Store this person's data again…**. Apa yang dipadam tidak kembali.

### Apa yang disimpan untuk setiap live?
Setiap komen, hadiah, ikutan dan kongsi; suka bagi setiap orang; perubahan tetamu; skor battle dan permainan; kedudukan TikTok; bilangan penonton dari semasa ke semasa; dan semua yang dilihat dalam bilik. Orang yang menyertai satu demi satu tidak disimpan melainkan anda menghidupkan Settings → Live → **Log viewer joins**.

### Adakah apa-apa keluar dari PC saya?
Hanya ini:

1. permintaan kepada TikTok;
2. nama pengguna live yang disertai, kepada perkhidmatan menandatangani (Euler Stream) yang digunakan pustaka sembang live untuk membuka sembang;
3. permintaan kepada GitHub untuk semakan kemas kini, dan kepada indeks pakej Python apabila apl atau alat muat turunnya dikemas kini;
4. makluman yang anda pilih untuk dihantar ke ntfy;
5. makluman yang anda pilih untuk dihantar ke saluran Discord atau sembang Telegram anda sendiri. Kedua-duanya mati sehingga anda menyediakannya.

Tiada telemetri. Apl telefon disajikan oleh PC anda sendiri kepada rangkaian anda sendiri dan tidak menghantar apa-apa ke internet. Laporan, senarai terima kasih atau fail untuk PC lain hanya keluar apabila anda menghantarnya sendiri. [Halaman privasi](https://tthostkit.github.io/privacy.html) mempunyai kenyataan penuh.

### Bagaimana saya memindahkan segala-galanya ke PC baharu?
Settings → Storage → Move to another PC. Buat fail pada PC lama, salin, import pada yang baharu dan mula semula. Ia menyalin sekali; ia bukan penyegerakan.

### Adakah mengimport bergabung dengan apa yang ada pada PC?
Tidak. Ia menggantikan akaun, live, siaran, aktiviti dan orang di situ, selepas menyimpan salinan pangkalan data lama dalam Backups. Rakaman, fail sembang dan siaran yang sudah ada tidak pernah dipadam atau ditimpa.

### Apa yang ada dalam fail yang saya pindahkan, dan adakah ia peribadi?
Pangkalan data, tetapan anda, gambar akaun yang dipantau dan apa yang anda tandakan: sembang, siaran, rakaman. Ia fail zip biasa tanpa kata laluan, dan ia mengandungi nama, komen dan hadiah orang lain serta nota anda tentang penonton. Simpan secara peribadi dan padamkannya selepas pemindahan. Kunci pemasangan telefon anda, tetapan apl telefon dan senarai orang yang boleh menyambung tidak pernah ada di dalamnya; kunci makluman hanya jika anda menandakannya. Mengimport fail membiarkan pemasangan telefon PC itu seperti asal.

---

## 15. Kemas kini

### Bagaimana saya mengemas kini apl?
About → **Check for updates**, kemudian **Install update**. Data dan tetapan anda dikekalkan. Apl juga boleh menyemak sendiri: Settings → Updates.

### Bagaimana saya tahu kemas kini itu yang tulen?
Apl menyemaknya untuk anda. Senarai checksum setiap keluaran ditandatangani dengan kunci projek; apl menolak kemas kini yang senarainya tidak ditandatangani dengan kunci itu, kemudian menyemak muat turun dengan senarai itu. Jika mana-mana semakan gagal, tiada apa dipasang. Ini bermula dengan versi 2.2.0: versi lebih lama hanya menyemak checksum. Fail pemasang yang anda muat turun sendiri tidak disemak oleh apa-apa; anda boleh membandingkannya dengan `SHA256SUMS.txt` dengan tangan. Lihat [Updating](updating.md).

### Bagaimana saya mengemas kini alat muat turun?
About → **Update download tools**. Ini membetulkan kebanyakan masalah yang timbul selepas TikTok mengubah lamannya.

### Saya memasangnya daripada Microsoft Store. Bagaimana ia dikemas kini?
Oleh Store, seperti apl Store lain. Dalam salinan Store, semakan kemas kini apl sendiri dan kemas kini alat muat turunnya (yt-dlp, gallery-dl) dimatikan, dan About menyatakan **Updates come from the Microsoft Store**: peraturan Store tidak membenarkan apl memuat turun kod baharu, dan fail apl Store tidak boleh diubah. Alat muat turun baharu tiba bersama setiap kemas kini Store.

### Bolehkah saya bertukar antara salinan Store dan salinan daripada laman web ini?
Boleh. Kedua-duanya menyimpan tetapan, rakaman dan statistik dalam folder yang sama, jadi mana-mana satu menemui apa yang satu lagi simpan. Membuang salinan Store tidak memadamnya. Salinan Store ditandatangani oleh Microsoft, jadi Windows tidak menunjukkan amaran biru apabila anda memasangnya.

### Bagaimana saya melihat apa yang berubah?
Baca [changelog](../CHANGELOG.md) atau [halaman keluaran](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Apabila ada masalah

### Bagaimana saya menyemak bahawa semuanya berfungsi?
About → **Test with TikTok**. Ia menyemak setiap akaun, bersambung ke live jika ada yang sedang berlangsung, dan merakam seketika. Ia memerlukan TikTok dapat dicapai.

### Bar sisi menyatakan Offline. Apa yang saya lakukan?
TikTok tidak dapat dicapai. Sambungkan VPN anda atau semak proksi anda. Apl mencuba semula sendiri dan diteruskan apabila TikTok menjawab.

### Ia menyatakan TikTok sedang menghadkan semakan. Apa maksudnya?
TikTok menjawab tanpa data buat masa ini, biasanya kerana terlalu banyak permintaan datang dari sambungan anda. Apl merehatkan semakan itu, lebih lama setiap kali, dan mencuba semula sendiri. Live, sembang dan rakaman biasanya terus berfungsi. Menaikkan masa semakan dalam Settings → Monitoring membantu.

### Tetamu dipaparkan sebagai nombor. Mengapa?
TikTok menghantar tetamu sebagai id pengguna. Nama diisi apabila mereka bersembang, menyukai atau tersenarai, dan diingati untuk live kemudian.

### Di mana saya melihat apa yang apl sedang lakukan?
About → **Open logs**, atau **Ctrl+Shift+G** dari mana-mana. Fail berada dalam `Logs` dalam folder data anda; **Open log folder** pada About membukanya.

### Bagaimana saya menetapkan semula tetapan saya?
Tutup apl, namakan semula `%APPDATA%\TTHostKit\settings.json` dan mulakan apl semula. Data anda tidak disentuh.

### Di mana saya melaporkan masalah?
[Buka isu](https://github.com/tthostkit/tthostkit/issues/new/choose) dengan versi daripada About, apa yang anda lakukan, apa yang berlaku, dan baris terakhir log. Buang mana-mana nama pengguna yang anda tidak mahu awam. Lebih banyak penyelesaian ada dalam [Troubleshooting](troubleshooting.md).

---

## 17. Tentang apl

### Bolehkah ia memantau akaun peribadi?
Tidak. Akaun peribadi dilaporkan sebagai peribadi, dan tiada apa-apa tentangnya boleh dibaca.

### Adakah angka wang tepat?
Tidak. Ia mendarabkan diamond dengan nilai yang anda tetapkan, sebagai anggaran. Bayaran TikTok kepada pencipta adalah berbeza.

### Adakah angka meliputi seluruh live?
Ia meliputi apa yang apl lihat semasa bersambung. Apa-apa sebelum ia menyertai, atau semasa ia terputus, tiada.

### Adakah ini bergabung dengan TikTok?
Tidak. Ia alat bebas. Gunakan dengan bertanggungjawab, dan hormati hak dan privasi pencipta.

---

## 18. Menangkap dan berkongsi

### Bagaimana saya mengambil tangkapan skrin apl?
Tekan **Ctrl+Shift+S** dalam mana-mana tetingkap apl, atau klik **Capture** di bahagian bawah bar sisi → **Screenshot**. Tetingkap di hadapan disimpan sebagai PNG dalam `Screenshots/<account>` dan disalin ke papan keratan.

### Bagaimana saya merakam apl dengan bunyi?
Tekan **Ctrl+Shift+R**, atau Capture → **Record**. Lencana merah kecil dengan pemasa dan butang berhenti muncul di atas bar tajuk; ia tidak ada dalam rakaman. Tekan pintasan sekali lagi atau butang berhenti untuk menamatkan. MP4 disimpan di sebelah tangkapan skrin. Bunyi ialah apa sahaja yang PC mainkan; matikan dengan Capture → **Record sound**.

### Bagaimana saya merakam dalam bentuk TikTok?
Capture → **Recording shape** → 9:16. Untuk gambar yang memenuhi bingkai, hidupkan **Presentation mode** dahulu.

### Apakah presentation mode?
Capture → **Presentation mode**, atau **Ctrl+Shift+P**. Bar sisi hilang, teks menjadi lebih besar dan tetingkap menjadi 9:16, jadi rakaman sudah berbentuk TikTok dan boleh dibaca pada telefon. **Esc** keluar daripadanya.

### Bagaimana saya menangkap satu panel sahaja?
Klik kanan mana-mana papan (Top gifters, carta, scorecard) → **Save as image** atau **Record this**. Tiada apa-apa lagi pada skrin dalam hasilnya.

### Bagaimana saya membuat kad terima kasih untuk pemberi hadiah teratas saya?
Analytics → Host → Broadcasts → pilih live → **Export** → **Share card** → **Top gifters card**. Gambar disimpan, ditunjukkan dalam pratonton, dan disalin ke papan keratan bersama kapsyen yang dirangka. Pemberi hadiah dipaparkan dengan gambar profil mereka.

### Apakah kad lain yang ada?
**Battle result**, **Live recap** dan **Milestone** (pencapaian pengikut, atau rekod penonton puncak baharu). **Animated card** membuat video pendek: perlumbaan papan pendahulu, kiraan naik diamond dan main semula skor battle.

### Bagaimana saya mendapat segala-galanya untuk satu siaran sekali gus?
Export → **End-of-live pack**. Satu folder dengan kad rumusan, kad pemberi hadiah teratas, kapsyen dan, apabila live dirakam, reel sorotan.

### Bagaimana saya mengubah saiz kad?
Settings → Capture → **Card size**: 9:16 untuk TikTok, Reels dan Shorts, 1:1 untuk siaran suapan, 16:9 untuk YouTube.

### Bagaimana saya meletakkan warna dan kredit saya pada semuanya?
Settings → Capture → **Brand kit**: dua warna, kredit editor anda dan hashtag untuk kapsyen. Setiap akaun boleh mempunyai miliknya sendiri (Accounts → akaun itu → tetapannya sendiri). Tangkapan skrin, gambar panel dan rakaman hos itu mendapat jalur nipis dengan gambar hos, handle dan kredit anda.

### Apakah panduan safe-zone TikTok?
Ia menandakan di mana butang dan kapsyen TikTok sendiri berada pada video menegak. Hidupkan dari menu Capture atau pada pratonton kad. Ia panduan sahaja dan tidak pernah ada dalam fail yang disimpan. Zon itu anggaran: TikTok tidak menerbitkan angka tepat.

### Bagaimana saya menyimpan detik yang baru berlaku dalam live?
Tekan **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Ia memotong 30 saat terakhir daripada rakaman yang sedang berjalan ke dalam `Clips/<account>`. Live mesti sedang dirakam; apl menyatakannya apabila tidak. Panjangnya ada dalam Settings → Capture.

### Dari mana gambar pemberi hadiah?
Apl menyimpan gambar setiap pemberi hadiah semasa hadiah mereka tiba. Untuk live yang disimpan sebelum versi 1.9.0 ia mencuba pautan TikTok dari masa itu; pautan itu tamat tempoh selepas beberapa hari, jadi pemberi hadiah lebih lama mungkin menunjukkan huruf awal.

---

## 19. Analitik dan laporan

### Bagaimana halaman Analytics disusun?
Enam lensa di bahagian atas: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** dan **Reports**, masing-masing dengan paparannya sendiri di bawah. Setiap paparan mempunyai bentuk yang sama: soalan, jawapan dalam satu atau dua ayat, angka utama, satu carta, kemudian jadual.

### Di mana saya mulakan dalam Analytics?
Pilih lensa. Ia dibuka pada **Summary**: jawapan utama lensa itu, satu carta, dan setiap paparan disenaraikan dengan apa yang dinyatakannya. Tekan **See more** atau **Open** untuk membaca paparan sepenuhnya.

### Sesetengah butang Analytics hilang dalam tetingkap kecil. Ke mana ia pergi?
Ke dalam **More** di hujung bar (compare, nilai diamond, Goal), tab ke dalam **More views** di hujung baris tab, dan lensa ke dalam **More lenses**. Tiada apa dibuang: lebarkan tetingkap dan ia kembali ke baris.

### Bagaimana saya melihat satu tempoh, atau membandingkan dua?
Pilih tempoh di sebelah lensa (all time, 7, 30 atau 90 hari terakhir, bulan ini, bulan lepas, tahun ini, atau **Custom dates…** untuk mana-mana dua tarikh). **Compared with the period before** menambah perubahan setiap angka berbanding tempoh sebelumnya. Setiap paparan pada halaman mengikut kedua-duanya.

### Bagaimana saya melihat pemberian hadiah dalam satu tempoh, untuk satu akaun atau semuanya?
Analytics → Gifters → **Over time**. Pilih tempoh pada bar. Anda mendapat diamond, nilai, hadiah dan pemberi hadiah mengikut hari, minggu atau bulan (**Steps** mengubah potongan), pemberi hadiah teratas setiap langkah, dan siapa yang memberi sepanjang tempoh. **All accounts together** menjumlahkan setiap akaun, dan dua jadual di bahagian bawah meletakkan setiap akaun yang anda tambah bersebelahan. Ia mengira hadiah yang apl lihat semasa bersambung ke setiap live.

### Bagaimana saya menetapkan nilai sebutir diamond?
Klik butang nilai diamond pada bar Analytics (dalam tetingkap sempit ia berada di bawah **More**). Tetapkan nilai dan simbol mata wang, untuk setiap akaun atau hanya yang dipaparkan. Kedua-duanya juga ada dalam Settings → Insights & clips. Setiap angka wang dalam apl menggunakannya. Ia anggaran: bayaran sebenar TikTok berbeza-beza.

### Bagaimana saya menetapkan sasaran bulanan?
Analytics → **Goal**. Tetapkan diamond dan pengikut baharu untuk bulan itu. Overview → **Goals** kemudian menunjukkan di mana anda berada, di mana bulan akan berakhir pada kadar ini, dan berapa banyak lagi live diperlukan.

### Siapa yang patut saya cuba pujuk kembali?
Analytics → Gifters → **Win back**: pemberi hadiah tetap yang terlepas tiga live terakhir atau lebih, disusun mengikut apa yang dahulu mereka beri. **Lifecycle** menunjukkan berapa lama pemberi hadiah kekal dan bila mereka cenderung berhenti.

### Bila hadiah datang, dan berapa nilai battle?
Gifters → **Gift timing** menunjukkan bahagian terbaik sesebuah live dan berapa banyak datang semasa battle atau dengan tetamu di skrin. Host → **Battles** membandingkan diamond seminit dalam dan luar battle, mengikut lawan, dan menyenaraikan pemberi hadiah yang hanya memberi dalam battle.

### Adakah penonton saya bertambah atau berkurang?
Audience → **Loyalty**: daripada orang yang pertama kali dilihat dalam seminggu, berapa ramai kembali pada minggu berikutnya. **Funnel** menunjukkan berapa ramai penonton bersembang, mengikut dan memberi hadiah. **New followers** menunjukkan berapa ramai orang yang mengikut kembali.

### Apa yang patut saya ulang, dan berapa lama patut saya live?
Host → **What to repeat** menyusun live anda mengikut hari, waktu, panjang, dan sama ada ada battle atau tetamu. **Length** menunjukkan di mana diamond seminit mula merosot.

### Apa yang orang bualkan dalam sembang?
Host → **Chat topics**: perkataan paling banyak digunakan (oleh sekurang-kurangnya dua orang) dan soalan yang ditanya, dengan apa yang meningkat berbanding tempoh sebelumnya.

### Bagaimana saya membandingkan beberapa hos?
Reports → **Hosts side by side**: satu baris bagi setiap hos yang dipantau pada ukuran yang sama, masing-masing dengan nilai diamond sendiri.

### Bagaimana saya mendapat laporan untuk dihantar?
Untuk satu tempoh: Reports → **Make the report** membuka laporan satu halaman untuk akaun dan tempoh pada bar; **Save as PDF** menyimpannya sebagai PDF. Laporan bulanan juga dibuat sendiri awal setiap bulan (Settings → Goals & reports). Untuk satu live, lihat [Bagaimana saya menghantar laporan satu live kepada hos?](#how-do-i-send-the-host-a-report-of-one-live)

### Apakah makluman tentang live luar biasa?
Selepas live apl memberitahu anda jika ia rekod, jauh di bawah kebiasaan anda, atau membawa pemberi hadiah teratas kembali selepas jurang. Pilih yang anda mahu dalam Settings → Notifications.

### Sejauh mana ke belakang ini, dan apa yang terlepas?
Ia meliputi setiap live yang disimpan dalam tempoh itu. Angka hanya meliputi apa yang apl lihat semasa bersambung. Loyalty dan New followers memerlukan live dalam sekurang-kurangnya dua minggu berbeza sebelum ia menyatakan apa-apa.

### Bagaimana saya berterima kasih kepada orang yang memberi dalam live terakhir saya?
Analytics → Gifters → **Thank-you list**. Ia menyenaraikan pemberi teratas, pemberi kali pertama, orang yang kembali dan pengikut baharu live terbaharu, dengan tiga butang **Copy**: teks pendek untuk kapsyen, yang lebih panjang untuk komen disemat, dan @handle sahaja. **Supporters to thank** pada Dashboard juga ada salinan pantas. Apl tidak menyiarkan apa-apa; anda yang menampalnya.

### Berapa banyak yang saya peroleh setiap bulan?
Analytics → Reports → **Income by month**: live, jam, diamond dan anggaran nilainya bagi setiap bulan, dengan bahagian platform dan yuran agensi jika take-home dihidupkan. Simpan sebagai hamparan atau halaman untuk dicetak. Ia anggaran daripada hadiah yang apl lihat, bukan bayaran TikTok; lajur terakhir mengira live yang apl lihat sebahagian sahaja.

### Bolehkah saya membawa masuk angka saya daripada TikTok Studio?
Boleh, daripada fail. Muat turun CSV atau XLSX daripada halaman analitik TikTok Studio, kemudian Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Semak pratonton: apl ditulis tanpa sampel fail TikTok, jadi ia menunjukkan setiap lajur dan bertanya apa setiap satu sebelum menyimpan apa-apa. Angka yang diimport ditandakan sebagai diimport, dan **Remove imported numbers…** membuangnya semula. Lihat [panduan](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Pembantu live dan alat hos

### Mengapa pengikut sesebuah akaun tidak disegerakkan, dan bagaimana saya melihat apa yang ia lakukan?
Buka akaun → Followers. Baris di bawah kiraan menyatakan apa yang berlaku: sedang membaca (dengan pemintal, kiraan berjalan dan bar kemajuan), bila bacaan seterusnya, atau mengapa ia menunggu (TikTok tidak dapat dicapai, TikTok menghadkan bacaan senarai, pemantauan dijeda, senarai dimatikan atau peribadi). Senarai dibaca semula sekali sehari secara lalai; **Sync** membaca sekarang. Bar sisi dan pengepala akaun menunjukkan perkara yang sama semasa mana-mana semakan berjalan.

### Bagaimana saya diberi amaran apabila bilik semakin kosong?
Panel **Alerts** co-pilot memberi amaran apabila penonton atau kadar sembang jatuh sebanyak bahagian tertentu dalam masa tertentu. Settings → Live helpers → Drop alerts menetapkan bahagian, masa, tempoh senyap selepas amaran, dan sama ada hendak memantau penonton, sembang atau kedua-duanya.

### Bagaimana saya tahu bila penyokong teratas tiba?
Co-pilot menyatakannya sekali apabila seseorang dalam segmen yang anda pilih menyertai atau mula bercakap, dengan bunyi pilihan. Settings → Live helpers → Supporter arrives. TikTok tidak menghantar setiap penyertaan dalam bilik besar, jadi kedatangan mungkin dipaparkan pada komen atau hadiah pertama mereka.

### Apakah baris di bawah bar battle?
Jurang, kelajuan setiap pihak mendapat skor, dan apa yang anda perlukan seminit untuk seri. Saat penutup diserlahkan. Settings → Live helpers → Battles menetapkan panjang tetingkap itu.

### Apa yang saya dapat selepas setiap live?
Satu ringkasan: detik teratas, penurunan penonton terbesar, sesiapa yang baharu dalam pemberi hadiah teratas anda dan sehingga lima cadangan. Ia disimpan dalam Exports dan dipaparkan pada Activity. Settings → Live helpers → After a live.

### Bagaimana saya meletakkan bar sasaran, papan pendahulu atau hadiah terkini dalam OBS?
Settings → Live helpers → **Overlays for OBS**, kemudian mulakan semula apl. Buka `http://127.0.0.1:8765/` untuk alamatnya (bar sasaran, papan pendahulu, hadiah terkini, undian dan pemenang) dan tambah satu sebagai sumber Browser. Ia hanya berfungsi pada PC ini dan menggunakan warna jenama anda.

### Bagaimana saya melihat apa yang saya simpan selepas platform dan agensi saya?
Settings → Goals & reports → Take-home: tetapkan bahagian platform dan yuran agensi. Analytics → Overview kemudian menunjukkan take-home di sebelah anggaran nilai.

### Bolehkah sasaran live naik sendiri?
Boleh. Settings → Goals & reports → "Raise the live goal when it is reached", dengan langkah dan had pilihan.

### Bagaimana saya menghantar mesej kepada penyokong yang sudah senyap?
Klik kanan mereka → **Copy a message for them**. Templat anda sendiri diisi dan disalin; tampalnya di mana anda mahu menghantar. Apl tidak menghantar apa-apa.

### Adakah siaran mengangkat live seterusnya, dan jurang mana yang paling baik?
Analytics → Posts → **Posts and lives** membandingkan live selepas setiap siaran dengan kebiasaan anda, dan menunjukkan jurang antara menyiarkan dan live yang paling baik, dengan berapa banyak siaran yang menjadi asasnya.

### Bagaimana saya membandingkan diri saya dengan satu hos lain?
Analytics → Reports → **Rival**. Pilih pesaing dalam Settings → Goals & reports, atau biarkan kosong untuk hos yang dipantau yang berkongsi paling banyak penonton dengan anda. Ia juga menyenaraikan pemberi hadiah mereka yang tidak pernah dilihat dalam live anda.

### Apakah ramalan?
Analytics → Overview → **Forecast** menganggar diamond untuk jam yang anda rancang untuk live, daripada live terkini anda, dengan julat berkemungkinan. Ia anggaran, bukan janji.

### Bagaimana saya menyembunyikan spam dan menanda perkataan dalam co-pilot?
Settings → Live helpers → Spam and warn words. Mesej yang diulang terlalu kerap dikeluarkan daripada senarai. "My warn words" ialah senarai anda sendiri; ia tidak menyatakan apa-apa tentang peraturan TikTok.

### Apakah moderator view?
Co-pilot tanpa angka wang, untuk seseorang yang membantu dalam bilik. Anda juga boleh memilih panel yang ditunjukkannya.

### Bolehkah apl membacakan hadiah dengan kuat semasa saya live?
Boleh, semasa co-pilot dibuka untuk live itu. Klik butang pembesar suara dalam co-pilot. Pilih apa yang dituturkan dan hadiah terkecil yang berbaloi satu baris. Ia hanya didengar pada PC anda; tiada apa dihantar ke live. Tutup co-pilot dan ia berhenti. PC tanpa suara dipasang memainkan bunyi pendek sebaliknya.

### Bagaimana saya mengadakan pemberian percuma yang adil?
Co-pilot → Giveaway. Tetapkan peraturan, bacakannya, dan tekan Draw. Pemenang dipilih oleh sumber rawak selamat komputer. "Copy proof" memberi masa, peraturan, berapa ramai yang menyertai dan pemenang. Cabutan semula direkodkan sebagai cabutan semula.

### Bolehkah apl menyiarkan undian atau pemenang dalam sembang?
Tidak. Apl hanya membaca live. Tab Poll menunjukkan baris untuk disebut dengan kuat, kemudian mengira satu undi bagi setiap orang daripada sembang, selagi co-pilot dibuka dengan undian berjalan.

### Bagaimana saya diingatkan sebelum live yang saya rancang?
Menu co-pilot → **Before you go live…**, atau butang **Before you go live** pada halaman Live akaun → Weekly plan. Tambah slot anda. Makluman datang 15 minit sebelum; ubah itu di sebelah "Remind me". Ia datang hanya semasa apl berjalan.

### Bolehkah alat lain bertindak balas terhadap hadiah besar?
Settings → Live helpers → Gift-tier triggers. Satu baris ditulis ke `Triggers/events.jsonl` dalam folder data apabila hadiah mencapai tingkat, dan dihantar ke `/api/events` apabila overlay dihidupkan. Hanya PC ini.

---

## 21. Bekerja dengan pasukan

### Bagaimana saya membenarkan pembantu menggunakan apl telefon?
Settings → Phone app → **People who can connect**. Taip nama mereka, pilih **Full access** atau **View only**, dan tekan **Add a person**. Pautan dan kod ditunjukkan sekali: mereka mengimbas kod, atau anda menghantar pautan. Mereka mesti berada pada rangkaian yang sama dengan PC. Jangan beri sesiapa kod anda sendiri. Lihat [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Apa yang boleh dilihat pembantu lihat sahaja?
Semua yang boleh dilihat orang akses penuh: live, sembang, hadiah, penyokong, rakaman, analitik dan nota serah tugas. View only mengehadkan apa yang seseorang boleh ubah, bukan apa yang boleh dilihat. Mereka tidak boleh menjeda, merakam, menambah akaun atau, melainkan anda membenarkannya, menulis nota.

### Siapa yang boleh membaca nota saya tentang penonton?
Hanya anda, pada PC, sehingga anda menghidupkan Settings → Phone app → **Show notes about viewers in the phone app**. Ia mati secara lalai. Apabila dihidupkan, semua yang dipasangkan dengan apl telefon boleh membacanya, dan yang mempunyai akses penuh boleh menulisnya. Nota serah tugas pada akaun berbeza: semua yang dipasangkan sentiasa boleh membacanya.

### Bagaimana saya menghentikan seorang pembantu?
Settings → Phone app → People who can connect → tong sampah di sebelah nama mereka. Pautan mereka berhenti berfungsi dan telefon yang mereka buka diputuskan dalam beberapa saat. Tiada orang lain terjejas. **New link** memberi mereka pautan baharu dan menamatkan yang lama.

### Bagaimana saya menghantar laporan satu live kepada hos?
Buka live yang lalu dan tekan **Report** (atau Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML memberi satu fail yang dibuka dalam mana-mana pelayar dan dicetak ke PDF; Copy text memberi yang sama untuk apl sembang. Ia menamakan penonton dan hadiah mereka, jadi hantar hanya kepada orang yang patut melihatnya.

### Bolehkah makluman pergi ke Discord atau Telegram pasukan saya?
Boleh, dengan webhook Discord atau bot Telegram anda sendiri: Settings → Notifications → Alerts for a team. Tampal pautan webhook Discord, atau token bot Telegram dan ID sembang, hidupkan dan hantar ujian. Pilih makluman mana yang pergi ke sana dalam jadual Events.

### Apa yang dihantar makluman Discord atau Telegram, dan siapa yang melihatnya?
Hanya teks makluman yang anda tandakan: akaun, apa yang berlaku dan kadangkala nama atau kata-kata penonton. Ia pergi ke Discord atau Telegram, dan semua orang dalam saluran atau sembang itu boleh membacanya. Tiada apa dihantar semasa saluran dimatikan.

### Adakah pautan webhook Discord atau token bot Telegram saya selamat dalam apl?
Ia disimpan dalam fail tetapan pada PC ini, ditaip tersembunyi dan tidak pernah ditulis ke log. Apl menghantarnya hanya ke alamat Discord dan Telegram sendiri. Anggap seperti kata laluan; jika ia bocor, padam webhook atau batalkan token.

### Apa yang patut dipersetujui sesebuah pasukan?
Siapa yang boleh melihat nama penonton dan hadiah, ke mana laporan dan makluman dihantar, dan siapa yang memadam fail selepas digunakan. Senarai ringkas ada dalam [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
