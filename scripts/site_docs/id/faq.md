# FAQ: bagaimana cara…?

Jawaban singkat, dikelompokkan menurut apa yang ingin Anda lakukan. Setiap jawaban menyebut di mana harus mengklik.

Tiga hal ini berlaku hampir di mana saja dan layak dipelajari lebih dulu:

1. **Panah dan tiga titik** di ujung baris: panah membukanya, tiga titik membuka menunya. Klik kanan membuka menu yang sama.
2. **Ctrl+K** langsung menuju akun, penonton, pengikut, halaman, atau tindakan mana pun dengan mengetik beberapa huruf.
3. **Arahkan kursor** ke tombol atau pengaturan mana pun untuk melihat tips satu baris.

## Daftar isi

1. [Pengaturan awal](#1-getting-set-up)
2. [Akun](#2-accounts)
3. [Peringatan](#3-alerts)
4. [Menonton live](#4-watching-a-live)
5. [Merekam](#5-recording)
6. [Battle dan game](#6-battles-and-games)
7. [Memutar ulang live yang sudah lewat](#7-replaying-a-past-live)
8. [Orang: pengirim hadiah, penonton, dan pengikut](#8-people-gifters-viewers-and-followers)
9. [Angka untuk host](#9-numbers-for-hosts)
10. [Mencari](#10-searching)
11. [Postingan dan story](#11-posts-and-stories)
12. [Klip, reel, dan ekspor](#12-clips-reels-and-exports)
13. [Berpindah-pindah](#13-getting-around)
14. [Penyimpanan, pembersihan, dan privasi](#14-storage-clean-up-and-privacy)
15. [Pembaruan](#15-updates)
16. [Saat ada yang salah](#16-when-something-is-wrong)
17. [Tentang aplikasi](#17-about-the-app)
18. [Menangkap dan membagikan](#18-capturing-and-sharing)
19. [Analitik dan laporan](#19-analytics-and-reports)
20. [Pembantu live dan alat host](#20-live-helpers-and-host-tools)
21. [Bekerja dengan tim](#21-working-with-a-team)

---

## 1. Pengaturan awal

### Bagaimana cara memasangnya?
Cara termudah: unduh [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), buka, lalu tekan **Install**. Windows menampilkan peringatan biru karena file ini tidak ditandatangani dengan sertifikat berbayar: klik **More info**, lalu **Run anyway**.

Atau tempel ini ke PowerShell lalu tekan Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Perintah ini memasang aplikasi, menaruh ikon di desktop dan di menu Start, lalu menjalankannya. Lihat [Getting started](getting-started.md).

### Bisakah dipakai di Mac?
Ya, sebagai **beta yang belum dicoba di Mac sungguhan**. Aplikasi ini hanya dibuat dan diuji di mesin Mac milik GitHub, jadi mohon laporkan temuan Anda. Buka **Terminal**, tempel baris ini, lalu tekan Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Baris ini menaruh TT HostKit di folder Applications milik pengguna Anda sendiri, tempat Launchpad dan Spotlight menemukannya. Ia tidak meminta kata sandi dan tidak memasang apa pun yang lain. Jalankan baris yang sama lagi untuk memperbarui. Untuk menghapusnya, tambahkan ` -s -- --uninstall` di akhir baris; rekaman, data, dan pengaturan Anda tetap tersimpan.

Yang berbeda di Mac:

- Aplikasi berada di **menu bar** di bagian atas layar, bukan di tray.
- Peringatan punya judul, teks, dan suara, tetapi tanpa tombol atau gambar, dan Mac mencantumkannya di bawah "Script Editor". Peringatan pertama mungkin meminta Anda mengizinkan notifikasi.
- Perekaman membutuhkan **ffmpeg**, yang tidak dipasang untuk Anda. Dengan Homebrew: `brew install ffmpeg`.
- Rekaman aplikasi itu sendiri hanya membawa suara dari pemutar live, putar ulang, dan postingan.
- Saat pertama kali Anda merekam aplikasi, Mac meminta izin agar TT HostKit merekam layar: izinkan di System Settings → Privacy & Security → Screen Recording, lalu mulai rekaman lagi.
- Build ini untuk Mac Intel. Mac Apple-silicon menjalankannya lewat Rosetta, yang akan ditawarkan Apple untuk dipasang.
- **Start with Windows** disebut **Start at login**.

### Ada dua ikon "TT HostKit" di Desktop saya, atau ikonnya tidak berfungsi. Mengapa?
Desktop Anda dibagikan antar PC Anda lewat OneDrive. Ikon yang dibuat di satu PC menunjuk ke file PC itu, sehingga tidak berfungsi di PC yang lain. Mulai versi 2.0.6, installer membiarkan ikon PC lain dan memberi setiap PC ikonnya sendiri, bernama **TT HostKit (nama PC)**. Pakai yang bernama PC ini, atau entri menu Start, yang tidak pernah dibagikan.

### Apakah saya perlu akun TikTok?
Tidak. Semuanya berfungsi di halaman publik tanpa login. Login bersifat opsional; lihat [Bagaimana cara masuk ke TikTok?](#how-do-i-sign-in-to-tiktok)

### Bagaimana cara membuatnya berjalan saat Windows mulai?
Settings → General → **Start with Windows**. **Start minimised to tray** menentukan apakah jendela terbuka atau aplikasi mulai diam-diam di tray. Ini juga berfungsi di salinan Microsoft Store.

### Bagaimana cara membuatnya tetap berjalan saat jendela ditutup?
Settings → General → **Close button hides to tray**. Jika ini mati, menutup jendela akan menutup aplikasi. Untuk keluar dari tray, klik kanan ikon tray lalu pilih **Quit**.

### Bagaimana cara berpindah antara tema gelap dan terang?
Klik **Light** atau **Dark** di bagian bawah bilah samping, atau pilih Settings → General → **Theme**.

### Bisakah saya memakai aplikasi dalam bahasa saya?
Ya, jika termasuk dalam 26 bahasa ini: Inggris, Gujarat, Nepal, Arab, Bengali, Tionghoa (Sederhana), Tionghoa (Tradisional), Belanda, Filipino, Prancis, Jerman, Hindi, Indonesia, Italia, Jepang, Korea, Melayu, Polandia, Portugis, Rusia, Spanyol, Thai, Turki, Ukraina, Urdu, dan Vietnam. Pilih di salah satu dari tiga tempat:

1. layar pertama pengaturan awal, saat aplikasi pertama kali dimulai;
2. Settings → General → **Language**;
3. klik kanan ikon tray → **Language**.

Aplikasi langsung berubah, tanpa restart, dan aplikasi HP mengikutinya. Bahasa Arab dan Urdu ditata dari kanan ke kiri. Tanggal, angka, dan bentuk jamak mengikuti bahasa. Jendela yang sudah terbuka sendiri, seperti putar ulang atau co-pilot, menampilkan bahasa baru saat Anda membukanya lagi. Lihat [Language](user-guide.md#language) di panduan pengguna.

### Bagaimana cara kembali ke bahasa Inggris?
Tekan tombol bertanda **English** di samping daftar Language (Settings → General, atau layar pertama pengaturan awal). Tombol ini selalu tertulis dalam bahasa Inggris, dengan gambar bola dunia. Atau klik kanan ikon tray → **Language** → **English**, entri pertama.

### Ada terjemahan yang salah. Bagaimana cara memperbaikinya?
Terjemahannya dibuat oleh mesin dan belum dibaca oleh penutur asli tiap bahasa, jadi koreksi sangat disambut. Ada dua cara:

1. [Buka issue](https://github.com/tthostkit/tthostkit/issues) berisi bahasanya, teks seperti yang ditampilkan aplikasi, letaknya, dan seharusnya tertulis apa.
2. Ubah sendiri: setiap bahasa adalah satu file, `tthostkit/locale/<code>.json`, tempat setiap teks Inggris punya terjemahannya di sampingnya. Perbaiki teksnya lalu buka pull request. [Aplikasi dalam bahasa lain](translating.md#8-translating-a-language) memuat langkah dan aturannya, seperti membiarkan setiap `{placeholder}` apa adanya.

### Mengapa sebagian teks masih berbahasa Inggris?
Beberapa hal sengaja dibiarkan dalam bahasa Inggris atau seperti aslinya:

1. **Chat, nama, nama hadiah, dan judul live** ditampilkan persis seperti yang dikirim TikTok. Aplikasi tidak menerjemahkan apa yang ditulis orang, dan catatan Anda sendiri tetap seperti yang Anda ketik.
2. **Beberapa tombol bawaan sistem**, seperti Yes, No, dan Cancel, tetap berbahasa Inggris.
3. **Kata kunci yang Anda ketik.** Jika sebuah pengaturan meminta Anda mengetik kata kunci dari daftar yang ditampilkannya, kata kuncinya adalah kata Inggris yang ditampilkan: aplikasi hanya memahami kata-kata itu.
4. **Nama** TT HostKit, TikTok, Discord, Telegram, ntfy, dan ffmpeg, serta nama file dan folder.
5. **Situs web, bantuan ini, dan installer** hanya dalam bahasa Inggris.
6. **Entri lama.** Peringatan yang sudah ada di Activity tetap dalam bahasa saat ditulis.

Jika satu kalimat utuh dari aplikasi sendiri masih berbahasa Inggris padahal sisanya sudah diterjemahkan, berarti terjemahannya hilang atau ditolak karena cacat: mohon [laporkan](https://github.com/tthostkit/tthostkit/issues).

### Bagaimana cara menyembunyikan atau menyematkan bilah samping?
Klik pin di bagian atas bilah samping. Jika tidak disematkan, bilah mengecil menjadi ikon dan terbuka saat kursor diarahkan.

### Pengaturannya terlalu banyak. Mana yang penting?
Buka Settings → **Essentials**: dua lusin pengaturan yang dibutuhkan kebanyakan orang, dalam satu halaman. Selebihnya ada di bagian masing-masing di bawah **Advanced**. Kotak pencarian memeriksa semua pengaturan dan memberi tahu berapa yang ditemukan.

### Bagaimana cara menyembunyikan bagian aplikasi yang tidak pernah saya pakai?
Settings → Essentials → **Show these areas**. Matikan Browse, Analytics, Search, Activity, Recordings, atau live co-pilot dan bagian itu hilang dari menu. Tidak ada yang dihapus; nyalakan kembali kapan saja.

### Bagaimana cara melihat lagi pengaturan awal saat pertama dijalankan?
Settings → Essentials → **Run setup again**, di bagian bawah halaman. Ini mengubah pengaturan yang sama dengan halaman Settings.

### TikTok hanya berfungsi bagi saya lewat VPN. Ada yang perlu diatur?
Sambungkan VPN dan aplikasi akan memakainya. Jika Anda memakai proxy, masukkan di Settings → Network → **Proxy**. Saat TikTok tidak dapat dijangkau, bilah samping menampilkan **Offline** dan pemeriksaan menunggu, bukan gagal.

### Bagaimana cara masuk ke TikTok?
1. Buka Settings → **TikTok account** lalu tekan **Sign in to TikTok**.
2. Masuk di halaman TikTok sendiri, yang terbuka di dalam aplikasi. Aplikasi tidak pernah melihat atau menyimpan kata sandi Anda.
3. Opsional: nyalakan **Use my sign-in for checks** agar unduhan dan pemeriksaan memakai sesi Anda.

Keluar lagi dari tempat yang sama.

---

## 2. Akun

### Bagaimana cara melihat hanya satu akun di mana-mana?
Pilih akunnya di pengalih akun di bagian atas halaman mana pun, di samping Back. Setiap halaman lalu hanya menampilkan akun itu, sampai Anda menekan **✕** di samping pengalih atau memilih **All accounts**. Peringatan tetap datang untuk setiap akun. Lihat [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### Bagaimana cara menambahkan akun untuk dipantau?
1. Buka **Accounts** lalu tekan **Add account**.
2. Tempel @username atau tautan profil. Anda bisa menempel beberapa sekaligus.

Hanya username dan tautan profil TikTok yang diterima. Saat Anda menempel, kotak menyebutkan akun mana yang akan ditambahkan dan bagian mana yang bukan username. Pemeriksaan pertama berlangsung diam-diam: postingan yang sudah ada dicatat, tidak diumumkan.

### Bagaimana cara menjaga sebuah akun tetap di atas setiap daftar?
Buka akunnya lalu tekan **Pin**, atau klik kanan → **Pin to the top of every list**. Akun yang disematkan muncul pertama di setiap daftar akun. **Unpin** dari tempat yang sama.

### Bagaimana cara menambahkan seseorang yang saya lihat di sebuah daftar?
Klik kanan orangnya di mana saja (pengirim hadiah, pengikut, tamu, nama di chat) lalu pilih **Start watching this account**.

### Bagaimana cara berhenti memantau sebuah akun?
1. Untuk menjedanya, buka akunnya lalu matikan **Monitoring**, atau klik kanan lalu pilih **Pause monitoring**.
*Diubah di 2.3.1 (5 Desember 2026): tempat sampah kini ada di bawah **More** → **Stop watching and remove…** pada akun.*

2. Untuk menghapusnya, buka akunnya lalu tekan ikon tempat sampah. Kotak menghitung file tersimpannya; centang **Also remove its library** dan file-file itu masuk ke Recycle Bin. Folder berisi rekaman yang ditandai Keep for ever tetap di tempatnya.

### Bagaimana cara memeriksa sebuah akun sekarang juga?
Buka akunnya lalu tekan **Check now**, atau klik kanan lalu pilih **Check now**. **F5** memeriksa setiap akun.

### Bagaimana cara memberi satu akun pengaturannya sendiri?
*Diubah di 2.3.1 (5 Desember 2026): **Overrides** kini ada di bawah **More** pada akun, di sini dan di jawaban di bawah.*

Buka akunnya lalu tekan **Overrides**. Anda bisa mengatur waktu pemeriksaan, perekaman, unduhan, dan peringatan khusus akun itu. Pengaturan bertanda **per account** di halaman Settings adalah yang bisa Anda timpa.

### Bagaimana cara melihat riwayat pengikut sebuah akun?
Buka akunnya. Tab **Overview** memuat grafik pengikut; pilih 24 jam, 7 hari, 30 hari, atau semua.

### Mengapa sebuah akun menampilkan "Issue"?
Buka akunnya dan baca baris di bawah tombol. Penyebab yang umum adalah username yang salah, akun yang menjadi privat atau dihapus, atau TikTok membatasi pemeriksaan untuk sementara. Lihat [Saat ada yang salah](#16-when-something-is-wrong).

---

## 3. Peringatan

### Bagaimana cara mematikan peringatan untuk satu akun?
Accounts → pilih akunnya → **Overrides** → **Notifications** → ubah **Alerts on** ke Custom lalu matikan. Akun itu tetap muncul di Activity; hanya pop-up dan peringatan ke ponsel yang berhenti.

### Bagaimana cara memberi satu akun suara peringatannya sendiri?
Accounts → pilih akunnya → **Overrides** → **Notifications**. Ubah **Which sound** ke Custom lalu pilih suara Windows, **My own sound file** (file .wav yang Anda pilih di bawahnya), atau **No sound**. **Hear its alert** di bagian atas memutarnya. Suara untuk akun lain ada di Settings → Notifications.

### Bagaimana cara mendapat peringatan di ponsel?
1. Pasang aplikasi **ntfy** gratis dari Play Store atau App Store.
2. Di Settings → **Notifications**, pindai kode QR dengan ponsel Anda lalu ketuk Subscribe.
3. Nyalakan **ntfy push to phone** lalu tekan **Send test to phone**.

Jika tesnya tidak sampai, lihat [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### Bisakah saya memakai TT HostKit di ponsel?
Ya, lewat Wi-Fi rumah Anda. Settings → **Phone app** → nyalakan **Phone app**, lalu arahkan kamera ponsel ke kodenya dan buka tautannya. Browser ponsel menampilkan siapa yang sedang live, setiap live tersimpan beserta rekaman dan chat-nya, pengirim hadiah, dan analitik, serta bisa memulai rekaman. Tidak ada yang dipasang dan tidak ada yang dikirim ke internet. Panduan langkah demi langkah ada di [TT HostKit on your phone](phone.md#part-2-the-phone-app).

### Apakah aplikasi HP itu aplikasi terpisah? Bisakah dibuka di tablet atau komputer lain?
Ia pendamping bagi aplikasi di PC Anda, bukan aplikasi terpisah: PC yang memantau dan merekam, dan pendamping menampilkannya. Ia adalah halaman web yang disajikan PC Anda, jadi browser modern mana pun di jaringan rumah Anda bisa membukanya. Tablet memindai kodenya seperti ponsel. Di komputer lain, tekan **Copy link** di Settings → Phone app, kirim tautannya ke diri sendiri, lalu buka di sana. Lihat [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Bagaimana cara memasangkan ponsel?
1. Settings → **Phone app** → nyalakan **Phone app**. Jika Windows Firewall bertanya, izinkan di jaringan **Private**.
2. Hubungkan ponsel ke Wi-Fi yang sama dengan PC.
3. Arahkan kamera ponsel ke kode di halaman itu lalu ketuk tautannya.

Untuk menaruhnya di layar utama: di Chrome ketuk **⋮** → **Add to Home screen**; di Safari ketuk **Share** → **Add to Home Screen**.

### Ponsel saya tidak bisa membuka aplikasi HP. Mengapa?
Hampir selalu salah satu dari tiga hal: ponsel memakai data seluler atau Wi-Fi tamu, bukan Wi-Fi PC; Windows Firewall memblokirnya (izinkan **Python** di jaringan **Private**); atau VPN di PC menyembunyikannya dari jaringan rumah Anda (nyalakan "allow local network access" milik VPN). Setiap kasus beserta solusinya ada di [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong).

### Bisakah orang lain membuka aplikasi HP saya?
Hanya dengan kunci pemasangan, dan hanya dari jaringan Anda sendiri. Kunci Anda sendiri ada di dalam kode yang Anda pindai: jangan bagikan fotonya. Jika mungkin bocor, tekan **New key** di Settings → Phone app: ini hanya mengubah kode Anda sendiri, jadi ponsel yang dipasangkan dengannya memindai yang baru, dan orang yang Anda tambahkan tetap memakai tautan mereka sendiri. Untuk mengizinkan pembantu masuk, jangan serahkan kode Anda: [beri mereka tautan sendiri](#how-do-i-let-a-helper-use-the-phone-app). Aplikasi HP tidak pernah bisa menghapus apa pun, dan dengan **Let the phone make changes** mati, ia hanya bisa melihat.

### Bagaimana cara memutar ulang live di ponsel?
Di aplikasi HP buka **Replays**, ketuk live yang bertanda **Recorded**, lalu tekan putar. Chat, hadiah, dan battle bergulir selaras dengan video; ketuk baris, sorotan, atau tamu mana pun untuk melompat ke sana. Rekaman yang disimpan sebagai MP4 bisa diputar di ponsel.

### Bagaimana cara memilih hal apa yang diperingatkan kepada saya?
Settings → Notifications punya satu baris untuk setiap jenis kejadian, dengan satu sakelar untuk pop-up Windows dan satu untuk ponsel Anda. Kejadiannya: mulai live, live berakhir, postingan baru, story baru, tamu bergabung, akun yang dipantau menjadi tamu di tempat lain, orang yang dipantau terlihat di penonton, kata kunci diucapkan di chat, nickname, bio, atau avatar berubah, tonggak pengikut, rekaman selesai, live yang tidak terekam, postingan yang melejit, live terencana akan segera mulai, postingan terunduh, error berulang, pembaruan aplikasi, ringkasan mingguan. Sebagian baris ada di bawah **Advanced** di halaman itu.

### Bagaimana cara membisukan peringatan untuk sementara?
Klik **Quiet** di bagian bawah bilah samping, atau klik kanan ikon tray lalu pilih **Do not disturb**. Pemeriksaan tetap berjalan; hanya peringatan yang berhenti.

### Bagaimana cara mendapat peringatan saat sebuah kata diucapkan di chat live?
Settings → Live → **Chat keywords to alert on**. Masukkan kata dipisahkan koma, misalnya nama Anda atau "collab". Koma pada keyboard Jepang, Tionghoa, Arab, atau Urdu berfungsi sama seperti koma biasa.

### Bagaimana cara mendapat peringatan saat orang tertentu muncul di live orang lain?
Settings → **Guests & audience** → **Extra people to spot**. Masukkan @username mereka. Orang yang sudah Anda pantau terdeteksi otomatis. Aplikasi melihat orang yang chat, memberi hadiah, like, follow, share, atau masuk peringkat; ia tidak bisa melihat penonton diam berdasarkan nama kecuali TikTok melaporkan mereka bergabung.

### Bagaimana cara mendapat peringatan saat seseorang bergabung ke live sebagai tamu?
Tamu dari host yang dipantau terdeteksi otomatis. Untuk diberi tahu tentang setiap tamu, nyalakan Settings → Guests & audience → **Alert on every guest**.

### Bagaimana cara mengubah seberapa cepat aplikasi menyadari sesuatu?
*Dikoreksi 5 Desember 2026: sejak versi 2.2.1, live diperiksa setiap menit secara bawaan, bukan setiap 2 menit seperti kalimat berikutnya.*

Settings → **Monitoring**. Secara bawaan live diperiksa setiap 2 menit, profil setiap 15, postingan setiap 20, dan story setiap 30. Waktu yang lebih pendek pada banyak akun berisiko membuat TikTok membatasi Anda.

Di sekitar jam akun biasanya live (dari setengah jam sebelum sampai satu jam sesudah, menurut live-nya selama empat minggu terakhir) pemeriksaan live berjalan dua kali lebih sering, tetapi tidak pernah lebih sering dari setiap 30 detik. Matikan ini lewat Settings → Monitoring → **Check more often near usual live times**. Satu pengecekan live yang gagal dicoba lagi setelah 15 detik; setelah gagal berulang, waktu tunggu terlama adalah 10 menit. Selama TikTok tidak dapat dijangkau sama sekali, aplikasi menguji koneksi setiap 20 detik.

**Setelah memperbarui ke 2.2.1 interval saya berubah.** Jika pengaturan Anda masih memakai nilai bawaan lama (120 detik untuk live, 3600 detik untuk waktu tunggu terlama, 60 detik untuk uji koneksi), nilainya berpindah ke yang baru satu kali. Nilai yang Anda pilih sendiri tidak diubah, dan Anda bisa mengembalikan nilai lama di Settings → Monitoring.

### Saya tidak mendapat pop-up di Windows. Mengapa?
Periksa Windows Settings → System → Notifications → TT HostKit, dan matikan Do Not Disturb atau Focus. Lalu tekan **Test Windows toast** di Settings → Notifications.

---

## 4. Menonton live

### Bagaimana cara menonton live?
1. Buka **Live**. Orang yang sedang live ada di bagian atas daftar.
2. Klik salah satu. Video diputar di kiri dengan tab di kanan.

Tombol **Watch** juga muncul di Dashboard, di peringatan, dan di setiap menu klik kanan selama seseorang sedang live.

### Apa saja tab di samping video?
| Tab | Yang ditampilkan |
|---|---|
| Chat | Komentar, hadiah, follow, dan join saat terjadi |
| Gifts | Setiap hadiah, terbaru lebih dulu |
| Top gifters | Semua orang yang memberi hadiah sejak aplikasi terhubung, dengan diamond, hadiah, dan porsinya |
| Ranking | Papan peringkat resmi TikTok untuk ruangan itu |
| People | Semua orang yang terlihat di ruangan dan apa yang dilakukan masing-masing |
| Guests | Siapa yang ada di layar bersama host |
| Stats | Sedang menonton, puncak, total penonton, waktu, komentar, hadiah, diamond, pengirim hadiah, follow, like |

### Bagaimana cara melihat pengirim hadiah teratas dan angka lengkap untuk satu live yang sudah direkam?
Buka putar ulang dan pilih tab **Whole live**. Isinya angka akhir, peringkat lengkap pengirim hadiah, sebaran pemberian hadiah, hadiah terbesar, jenis hadiah, battle, game, dan pengobrol paling aktif. Di tab **Top gifters**, ubah dari **Up to this moment** ke **Whole live** untuk peringkat akhir.

### Mengapa Top gifters berbeda dari Ranking?
Keduanya mengukur hal yang berbeda. **Top gifters** adalah hitungan aplikasi sendiri atas diamond dari hadiah yang dilihatnya setelah terhubung. **Ranking** adalah papan peringkat TikTok dalam poin TikTok, yang bisa mencakup pemberian sebelum aplikasi bergabung. TikTok hanya mengirim beberapa teratas saat ini; aplikasi menyimpan semua orang yang pernah masuk peringkat.

### Bisakah saya melihat semua orang yang sedang menonton?
Tidak ada alat yang bisa mendaftar setiap penonton diam. Tab **People** mendaftar semua orang yang dilaporkan TikTok: yang chat, memberi hadiah, like, follow, share, join, atau masuk peringkat. Saring berdasarkan Gifters, Chatters, Followed or shared, Likers, atau Only watched.

### Bagaimana cara mencari seseorang dari chat?
Klik atau klik kanan namanya di chat. Menu menawarkan profilnya, Gifter profile-nya, komentar dan hadiahnya, dan Start watching.

### Bagaimana cara menandai momen untuk dikunjungi lagi?
Tekan **Mark** di pemutar, atau **Ctrl+M**. Tanda muncul sebagai sorotan untuk live itu.

### Bagaimana cara membuka halaman TikTok mereka?
Tekan **Profile**, atau tombol kompas di pemutar. Halaman terbuka di browser milik aplikasi (halaman **Browse**).

### Bagaimana cara agar pemutar terbuka sendiri saat seseorang mulai live?
Settings → Live → **Auto-open live viewer**. Pakai Overrides untuk melakukannya hanya bagi satu akun.

---

## 5. Merekam

### Bagaimana cara membuat rekaman memakai lebih sedikit ruang?
Settings → Live → **Make recordings smaller**. Setelah live berakhir, aplikasi mengodekan ulang rekaman pada tingkat yang Anda pilih: Light, Balanced, Strong, Smallest, atau Custom dengan angka Anda sendiri. Ini memakai prosesor selama beberapa waktu dan tidak pernah menyentuh rekaman sebelum versi yang lebih kecil selesai. Untuk melakukannya bagi satu akun saja, atur di Overrides → Live & recording akun itu.

### Bagaimana cara menyimpan hanya beberapa rekaman terakhir dari sebuah akun?
Settings → Live → **Recordings to keep per account**. 0 menyimpan semuanya. Dengan 5, rekaman terbaru keenam dan yang lebih lama masuk ke Recycle Bin setelah setiap rekaman baru. Setiap akun bisa punya angkanya sendiri di Overrides.

### Bagaimana cara merekam live?
Tekan **Record** di pemutar. Tombol menunjukkan dengan jelas bahwa perekaman aktif. Tekan lagi untuk berhenti.

### Bagaimana cara merekam setiap live secara otomatis?
Settings → Live → **Auto-record lives**. Untuk merekam hanya sebagian akun, biarkan ini mati dan nyalakan di **Overrides** tiap akun.

### Ke mana rekaman disimpan?
`Recordings\<username>` di dalam folder data Anda. Di aplikasi: halaman **Recordings** mendaftar setiap rekaman dari setiap akun, dan tab **Recordings** milik akun mendaftar rekamannya sendiri. About → Locations menampilkan foldernya.

### Apa yang saya butuhkan untuk merekam?
ffmpeg. Jika perekaman tidak mulai, jalankan `winget install Gyan.FFmpeg`, atau atur path-nya di Settings → Live → **ffmpeg**.

Salinan Microsoft Store tidak pernah memasang ffmpeg sendiri (aplikasi Store tidak boleh mengunduh program), jadi di salinan itu pasang sekali dengan baris di atas.

### Bagaimana cara mencegah rekaman memenuhi disk saya?
1. Settings → Live → **Maximum recording length** dan **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) dapat menghapus rekaman yang lebih tua dari sejumlah hari, atau menjaga rekaman di bawah ukuran tertentu.

### Bisakah saya me-restart aplikasi saat merekam?
Ya. Keluar dari tray, atau restart setelah pembaruan, menyelesaikan file rekaman lebih dulu. File baru dimulai saat aplikasi terhubung kembali, dan Replay menyatukan keduanya dalam satu lini waktu.

### Di mana saya melihat semua rekaman?
Buka **Recordings** di menu (Ctrl+5): semua rekaman dari semua akun, terbaru lebih dulu. Cari menurut nama atau tanggal, atau pilih satu akun. **Play** membukanya beserta chat dan hadiahnya.

### Bagaimana saya tahu perekaman berjalan?
Recordings → **Status and missed lives**. Kartu menyebut **Recording**, **Armed**, atau **Not armed** dalam satu kalimat, mendaftar akun mana yang direkam otomatis dan mengapa yang lain tidak, serta menampilkan ruang kosong di drive rekaman.

### Bagaimana cara memastikan rekaman tidak pernah dihapus?
Di halaman **Recordings** pilih rekamannya lalu tekan **Keep for ever** (juga ada di menu tiga titik, dan di tab Recordings milik akun). Tidak ada pembersihan yang menghapusnya, atau chat dan hadiah live-nya, apa pun aturannya, dan "Recordings to keep per account" melewatinya. Menghapusnya secara manual akan menanyakan nama rekaman itu lebih dulu.

### Bagaimana saya tahu sebuah live tidak terekam?
Anda mendapat peringatan yang menyebut alasannya, misalnya disk penuh atau ffmpeg tidak ditemukan, dan live-nya terdaftar di **Recordings → Status and missed lives** serta di Dashboard. Live yang hanya terekam sebagian juga terdaftar, beserta bagian yang hilang.

### Aplikasi mati semalam. Apakah saya melewatkan live?
Aplikasi tidak bisa tahu, jadi ia mengatakannya: akun yang Anda rekam mendapat catatan "may have been missed" beserta waktu aplikasi mati, di bawah Recordings → Status and missed lives. Ini dicatat hanya jika aplikasi tidak aktif selama dua puluh menit atau lebih, dan tidak ada peringatan untuknya.

### Bagaimana cara membawa satu rekaman ke ponsel?
Di halaman Recordings tekan tiga titik pada rekaman → **Send to phone…** lalu pindai kodenya dengan ponsel yang dipasangkan dengan aplikasi HP, di Wi-Fi yang sama. Rekaman diputar di sana dan browser ponsel bisa menyimpannya. Tidak ada kunci di kode itu, jadi ponsel yang belum dipasangkan diminta memasangkan lebih dulu. Aplikasi HP harus menyala.

---

## 6. Battle dan game

### Bagaimana cara melihat skor battle?
Buka live-nya. Saat host sedang battle, bar skor muncul di atas video dengan kedua skor, sisa waktu, dan pendukung teratas tiap pihak. Bar menampilkan hasilnya saat battle berakhir.

### Bagaimana dengan battle tim?
Bar memperlakukan setiap tim sebagai satu pihak, dinamai menurut host-nya, dengan total tim dan poin tiap host di bawahnya. Dengan tiga host atau tim atau lebih, bar menjadi daftar berperingkat. TikTok menyebut nama host saat battle dimulai, jadi jika Anda bergabung di tengah battle, host tanpa nama tampil sebagai "Host" dengan ujung id-nya sampai battle berikutnya dimulai.

### Apa itu papan di live multi-tamu?
Saat beberapa orang ada di layar, TikTok memberi tiap orang poin. Aplikasi menampilkannya sebagai papan berperingkat di atas video: semua orang di layar, terbaik lebih dulu, dengan host ditandai.

### Apakah skor disimpan?
Ya, bersama chat, sejak versi 1.4.0 (battle) dan 1.5.0 (poin multi-tamu). Replay menampilkannya pada momen yang sedang diputar, dan tab **Stats** live yang sudah lewat mendaftar battle dan game-nya. Live yang disimpan versi lama tidak punya skor tersimpan.

---

## 7. Memutar ulang live yang sudah lewat

### Bagaimana cara memutar ulang live yang sudah lewat?
1. Buka **Live** dan pilih akunnya (akun offline terdaftar di bawah yang live).
2. Pilih **Past lives** lalu buka live-nya: tekan panah di ujung barisnya, atau klik dua kali.
3. Tab **Replay** memutar rekaman dengan chat dan hadiah bergerak selaras.

Anda juga bisa membuka rekaman di halaman **Recordings**, atau klik kanan live yang sudah lewat lalu pilih **Replay with chat and gifts**.

### Apa yang bisa saya lakukan di Replay?
1. Klik baris mana pun untuk melompatkan video ke sana.
2. Pakai lini waktu: ungu adalah yang terekam, tanda kuning adalah hadiah terbesar, biru adalah tamu bergabung, merah menandai battle dimulai atau berakhir. Arahkan dekat tanda untuk membaca apa itu; klik untuk melompat ke sesaat sebelumnya. Keterangan di bawah bar menamai warnanya.
3. Pakai tab yang sama seperti live. Masing-masing menampilkan live seperti keadaannya pada momen yang sedang diputar, jadi Top gifters dan Ranking terisi seiring rekaman diputar.
4. Saring chat menurut jenis, atau cari di dalamnya.
5. Ubah kecepatan sampai 4×. **Space** memutar dan menjeda; **Left** dan **Right** bergeser 10 detik.

### Bagaimana jika live tidak terekam?
Replay tetap berfungsi. Ia menelusuri chat dan hadiah menurut jamnya sendiri, tanpa video.

### Di mana daftar pengirim hadiah teratas untuk satu live penuh?
Buka live yang sudah lewat lalu klik tab **Gifts** di samping Replay. **Top gifters** adalah tabel pertama. Di Replay sendiri, tab **Top gifters** menampilkan peringkat sampai momen yang sedang diputar.

### Bagaimana cara langsung melompat ke hadiah, tamu, atau sorotan?
Klik dua kali di tab **Gifts**, **People**, atau **Stats** milik live yang sudah lewat. Replay terbuka pada momen itu.

### Bagaimana cara melihat angka live yang sudah lewat?
Tab **Stats** live yang sudah lewat: waktu live, penonton puncak, komentar, diamond, perkiraan penghasilan, pengikut baru, grafik menit demi menit, battle, game, dan sorotan.

---

## 8. Orang: pengirim hadiah, penonton, dan pengikut

### Bagaimana cara mengenal satu pengirim hadiah sepenuhnya?
Klik kanan orangnya di daftar mana pun lalu pilih **Gifter profile**. Isinya:

1. segmennya (whale, regular, new, lapsed, one-time, occasional) dan apakah pemberiannya naik atau menurun;
2. diamond, perkiraan nilai, peringkat dan porsi, live tempat ia memberi, rata-rata per live, dan hadiah terbesar;
3. kapan dalam live ia biasanya memberi, dan berapa banyak saat battle atau dengan tamu di layar;
4. tabel live demi live dan hadiah favoritnya.

Pilih **All time**, 90, 30, atau 7 hari, atau **One live** di bagian atas; setiap angka mengikutinya.

### Bagaimana cara melihat siapa pendukung terbesar saya?
Analytics → Gifters → **Gifters** mendaftar setiap pengirim hadiah dengan segmen dan tren; saring menurut segmen atau cari menurut nama. Gifters → **Supporters** mendaftar semua orang yang memberi hadiah atau chat.

### Bagaimana cara melihat siapa yang memberi lebih banyak, dan siapa yang mulai menjauh?
Analytics → Gifters → Gifters punya daftar **Rising**, **Slipping away**, dan **New gifters**, serta **Who comes back**: dari pemberi hadiah pertama kali di tiap live, berapa yang memberi lagi.

### Bagaimana cara menemukan pendukung yang berhenti datang?
Analytics → Gifters → Supporters → **Gone quiet** mendaftar pendukung teratas yang melewatkan live terbaru Anda. Atur jumlahnya di Settings → Insights & clips → **Gone quiet after**.

### Bagaimana cara menyimpan catatan pribadi tentang seorang penonton?
Analytics → Gifters → Supporters → buka penontonnya lalu ketik di kotak catatan. Catatan tetap di PC Anda, kecuali Anda menyalakan **Show notes about viewers in the phone app** (Settings → Phone app); maka semua orang yang dipasangkan dengan aplikasi HP bisa membacanya. Kotaknya menyebut yang mana: "Private note (only on this PC)" atau catatan yang bisa dibaca orang yang dipasangkan.

### Bagaimana cara melihat pengikut dan yang diikuti sebuah akun?
Buka akunnya lalu pilih **Followers** atau **Following**. Daftar menampilkan 100 sekaligus dengan **Show more**, dan **Search** menjangkau seluruh daftar. **No longer listed** menampilkan orang yang pergi.

### Bagaimana cara mengekspor pengikut ke spreadsheet?
Buka akunnya → Followers (atau Following) → **Export CSV**.

### Mengapa daftar pengikut berisi lebih sedikit orang daripada yang tertulis di profil?
TikTok hanya memberikan sebagian dari daftar besar, dan bagian yang berbeda setiap kali. Aplikasi menyimpan semua orang yang pernah diberikan. Karena itu tidak ada yang ditandai "no longer listed" kecuali hampir seluruh daftar kembali.

### Bagaimana cara membuka profil TikTok seseorang?
Klik kanan orangnya lalu pilih **View profile** (di dalam aplikasi) atau **Open profile in web browser**. Klik dua kali pengikut atau penonton berperingkat melakukan hal yang sama.

### Bagaimana cara melihat semua yang dikatakan atau dikirim satu orang?
Klik kanan orangnya lalu pilih **Find their comments and gifts**. Search terbuka pada orang itu di setiap live tersimpan.

---

## 9. Angka untuk host

Semua yang ada di sini dihitung dari live yang diikuti aplikasi. Pantau akun Anda sendiri untuk mendapat angka Anda sendiri.

### Bagaimana cara melihat perkembangan live saya secara keseluruhan?
Analytics → Host → **Scorecard**. Isinya kesimpulan dalam kalimat biasa, delapan angka kunci dengan perubahan terbaru dibanding sebelumnya, grafik live demi live yang bisa Anda ubah antara sembilan ukuran, setiap live dalam satu tabel, loyalitas penonton, dan rekor battle Anda.

### Bagaimana cara melihat laporan satu live?
Analytics → Host → **Broadcasts** → klik live-nya; laporannya muncul di bawah. Atau buka dari Live → Past lives.

### Bagaimana cara melihat hadiah apa yang saya terima?
Analytics → Gifters → **Gifts**: total dan nilai, pengirim hadiah teratas, jenis hadiah, hadiah terbesar, ukuran hadiah, kapan hadiah datang, beruntun, dan segmen pengirim hadiah.

### Bagaimana cara melihat live atau postingan mana yang membawa pengikut?
Analytics → Audience → **Followers**. Setiap kenaikan atau penurunan dikreditkan ke live atau postingan terakhir sebelumnya. Daftar pengikut dibaca ulang sekitar sehari sekali, jadi perubahan hanya diketahui dalam rentang waktu itu.

### Bagaimana cara melihat performa sebuah postingan?
Analytics → **Posts**. Scoreboard membandingkan setiap postingan dengan biasanya, dan **Post by post** menampilkan kurva satu postingan. Penayangan dan like disampel seiring waktu, jadi kurva terbentuk sejak hari Anda mulai.

### Bagaimana cara melihat tamu mana yang membantu?
Analytics → Audience → **Guests** membandingkan waktu tiap tamu di layar dengan sisa live yang sama, dan menampilkan penonton yang dibagi antar host yang Anda pantau.

### Bagaimana cara menemukan waktu terbaik untuk live?
Analytics → Host → **Best times**: peta panas minggu per jam. Satu jam perlu setidaknya 10 menit waktu live agar dihitung.

### Bagaimana cara memakai co-pilot selama live saya sendiri?
Tekan **Co-pilot** di Analytics, atau tombol mata di pemutar. Jendela kecil tetap di atas menampilkan pertanyaan yang belum dijawab, pendukung yang kembali, pengobrol pertama kali, dan target Anda. Klik sebuah pertanyaan setelah Anda menjawabnya. Atur target Anda di Settings → **Live co-pilot**.

### Bagaimana cara mendapat ringkasan mingguan?
Tekan **Weekly digest** di Analytics untuk membuatnya sekarang. Ringkasan juga dibuat pada hari dan jam di Settings → **Weekly digest**, dan judulnya bisa dikirim ke ponsel Anda.

---

## 10. Mencari

### Bagaimana cara menemukan komentar, hadiah, atau orang di live tersimpan mana pun?
Buka **Search**. Ketik kata, lalu persempit:

1. menurut jenis: chat, hadiah, follow, tamu, atau battle;
2. menurut akun dan periode;
3. menurut orang (**From**);
4. menurut ukuran hadiah (**Gifts from N diamonds**).

Klik dua kali hasil untuk memutar ulang momen persisnya. **Export CSV** menyimpan hasilnya.

### Bagaimana cara menemukan hadiah terbesar di semua live saya?
Search → **Gifts** → atur **Gifts from 500 diamonds** (atau ukuran lain).

### Bagaimana cara mencari apa yang disadari aplikasi, bukan apa yang diucapkan?
Buka **Activity** dan pakai filter dan kotak pencariannya. Klik kanan sebuah entri untuk **Replay this moment of the live**.

### Bagaimana cara cepat menuju akun atau halaman?
Tekan **Ctrl+K** lalu ketik. Ia menemukan akun, penonton, pengikut, halaman, dan tindakan.

---

## 11. Postingan dan story

### Bagaimana cara menyimpan postingan baru secara otomatis?
Ini aktif secara bawaan: Settings → Posts → **Auto-download new posts** dan **Auto-download stories**. Story hilang setelah 24 jam, jadi setiap story yang ditemukan disimpan.

### Bagaimana cara menyimpan postingan yang sudah ada sebelum saya menambahkan akun?
Settings → Posts → **Download existing posts at first check**, sebelum menambahkan akun. Untuk akun yang sudah ditambahkan, klik kanan postingan mana pun lalu pilih **Download all not yet saved**.

### Bagaimana cara menyimpan atau membuka satu postingan?
Klik kanan untuk **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab**, dan **Copy link**.

### Bagaimana cara menonton postingan di dalam aplikasi?
Buka **Browse**, pilih akunnya lalu klik sebuah video. Video diputar di panel di kanan.

### Di mana postingan tersimpan?
`Downloads\<username>` di folder data Anda, atau tab **Posts & stories** milik akun.

### Bagaimana performa sebuah postingan dibanding biasanya?
Analytics → Posts → **Scoreboard** mendaftar setiap postingan dengan penayangan, like, dan tingkat like-nya, serta penayangannya setelah 1 jam, 24 jam, dan 7 hari, masing-masing ditandai di atas, di bawah, atau biasa. Biasanya Anda adalah nilai tengah dari 20 postingan lain terbaru akun itu pada usia yang sama. Lihat [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Mengapa sebuah postingan menampilkan – alih-alih penayangannya setelah 1 jam atau 24 jam?
Aplikasi mencatat penayangan tiap postingan terbaru kira-kira setiap jam dan menghitung angkanya di antara dua pembacaan di sekitar momen itu. Jika aplikasi tidak berjalan saat itu, atau postingan sudah lama saat Anda menambahkan akun, tidak ada pembacaan yang cukup dekat, jadi ia menampilkan – dan tidak menebak.

### Mengapa tidak ada yang ditandai di atas atau di bawah?
Sebuah postingan dibandingkan dengan setidaknya 5 postingan lain yang punya pembacaan pada usia yang sama. Sampai akun punya sebanyak itu, scoreboard menampilkan angka tanpa penilaian. Ubah angka 5 di Settings → Goals & reports → Analytics.

### Apakah sebuah postingan masih tumbuh, atau sudah selesai?
Analytics → Posts → **Growth**. Postingan dianggap selesai jika pembacaan 24 jam terakhirnya menambah penayangan kurang dari 2%. Tampilan ini juga menunjukkan berapa lama postingan yang selesai mencapai 95% penayangannya, dan kurva untuk setiap postingan terbaru.

### Apa itu peringatan "post is taking off"?
Sebuah postingan berusia antara 1 jam dan 3 hari punya setidaknya 3 kali penayangan yang biasanya dimiliki postingan Anda pada usia yang sama. Anda diberi tahu satu kali per postingan, di PC dan di ponsel. Matikan, atau matikan untuk satu akun, di Settings → Notifications → **A post is taking off**. Ubah angka 3 di Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Kapan waktu terbaik untuk posting?
Analytics → Posts → **Best time to post** membandingkan hari dalam minggu dan jam posting dengan penayangan pada 24 jam. Hari atau jam terbaik disebut hanya jika setidaknya dua di antaranya punya 3 postingan masing-masing; sebelum itu tertulis "not enough posts yet". Ini menunjukkan apa yang berjalan baik sejauh ini, bukan apa penyebabnya.

---

## 12. Klip, reel, dan ekspor

### Bagaimana cara memotong klip dari live?
Analytics → Host → Broadcasts → pilih live-nya → tekan **Clip** di samping sebuah sorotan. Live-nya harus sudah direkam. Atur lead-in dan lead-out di Settings → Insights & clips.

### Apakah klip dengan teks memakai apa yang saya ucapkan?
Tidak. Di putar ulang, **Clip with captions…** membakar chat tersimpan dari bagian itu ke dalam video, sampai sepuluh menit. Aplikasi tidak punya speech-to-text. Ia membutuhkan rekaman dan ffmpeg.

### Bagaimana cara membuat reel sorotan?
Analytics → Host → Broadcasts → pilih live-nya → **Highlight reel**. Ia memotong momen terbaik menjadi satu video vertikal. Atur panjang dan teksnya di Settings → Insights & clips.

### Apa yang bisa saya ekspor dari sebuah live?
Analytics → Host → Broadcasts → **Export**: laporan siaran (HTML), daftar bab, penanda sorotan (CSV), penanda DaVinci Resolve (EDL), chat sebagai subtitel (SRT), dan chat serta hadiah (CSV).

### Bagaimana cara mengekspor daftar?
Klik kanan daftar atau tabel mana pun di aplikasi lalu pilih **Export this list (CSV)**. Seluruh daftar disimpan, termasuk baris di balik "Show more". **Copy this list** menaruhnya di clipboard, siap ditempel ke spreadsheet. Tabel Top gifters, Ranking, People, dan Whole live juga punya tombol **Export**.

### Bagaimana cara mengekspor chat dan hadiah dari sebuah putar ulang?
Di Replay, klik kanan daftar Chat atau daftar Gifts → **Export this list (CSV)**. Setiap baris berisi waktu dalam live, tanggal dan jam, siapa, apa, dan diamond. Daftar Chat mengekspor apa yang sedang ditampilkan filter dan pencariannya.

### Ke mana ekspor disimpan?
Folder `Exports` di folder data Anda. Aplikasi membuka folder itu saat ekspor selesai.

---

## 13. Berpindah-pindah

### Apa yang dilakukan klik kanan?
| Klik kanan pada | Yang Anda dapat |
|---|---|
| Sebuah akun | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Seseorang | View profile, open in web browser, copy username, Gifter profile, supporter history, komentar dan hadiahnya, start watching |
| Live yang sudah lewat | Replay, numbers, gifts, people, own window, exports, show the recording |
| Sebuah rekaman | Play with chat and gifts, pemutar video Anda, show in folder, send to phone, keep for ever, delete |
| Entri aktivitas | Replay that moment, hadiah dan orang di live itu, buka postingan atau file, ditambah orang dan akunnya |
| Postingan atau rekaman | Open, save, download, show in folder |

### Apa itu panah dan tiga titik di ujung baris?
Panah membuka barisnya: memutar rekaman, membuka live, atau melompat ke momen itu. Klik dua kali dan Enter melakukan hal yang sama. Tiga titik membuka menu barisnya, sama dengan yang dibuka klik kanan. Satu klik hanya memilih baris. Di daftar chat dan hadiah Replay, satu klik melompat ke momen itu.

### Apa saja pintasan keyboard?
| Tombol | Fungsi |
|---|---|
| Ctrl+K | Langsung ke apa saja |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (menu dari atas) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (juga tombol di halaman About) |
| F5 | Periksa setiap akun sekarang |
| Ctrl+M | Tandai momen ini di live |
| Space, Left, Right | Di Replay: putar atau jeda, mundur atau maju 10 detik |
| Ctrl+W | Sembunyikan jendela |
| Esc | Tutup jendela Replay atau profil |

### Apa isi menu tray?
Klik kanan ikon tray untuk: buka aplikasi, siapa yang live, postingan terbaru, periksa semua sekarang, jeda pemantauan, do not disturb, buka unduhan, pengaturan, bahasa, dan keluar.

### Daftar berhenti di 100 orang. Bagaimana cara melihat sisanya?
Tekan **Show more** di bawah daftar untuk 100 berikutnya.

### Bagaimana cara mengurutkan daftar?
Klik judul kolom. Klik lagi untuk membalik, dan untuk ketiga kalinya untuk urutan asli. Seluruh daftar diurutkan, termasuk baris di balik "Show more".

### Bagaimana cara melebarkan kolom atau panel?
Seret tepi judul kolom; klik dua kali untuk menyesuaikan. Seret celah di antara dua panel (daftar dan apa yang dibukanya) untuk mengubah ukurannya; aplikasi mengingat posisi terakhir Anda.

### Bagaimana cara melihat apa di balik sebuah angka?
Klik kanan barisnya → **Details**. Pada seseorang: setiap hadiah, komentar, dan follow miliknya di live atau live-live yang ditampilkan. Pada jenis hadiah: siapa yang mengirimnya. Pada rentang ukuran hadiah, sebuah sorotan, atau sebuah battle: semua yang ada di dalamnya. Klik dua kali baris di Details untuk memutar momen itu.

---

## 14. Penyimpanan, pembersihan, dan privasi

### Di mana file saya?
About → Locations mendaftar setiap folder. Folder data bawaan adalah `%LOCALAPPDATA%\TTHostKit\Data`; ubah di Settings → Storage. Pengaturan ada di `%APPDATA%\TTHostKit\settings.json`.

### Bagaimana cara mengosongkan ruang?
1. Buka About → **Manage data** (atau Ctrl+K lalu ketik "manage").
2. Centang satu jenis data dan tentukan seberapa tua boleh. Anda juga bisa membatasi ruang yang dipakai rekaman.
3. Baca **Would be removed**, lalu tekan **Clean up now**.

File masuk ke Recycle Bin. File sementara, log, dan entri database dihapus permanen. File yang sedang ditulis tidak pernah disentuh.

### Bagaimana cara membersihkan secara otomatis?
Di **Manage data**, atur aturannya, tekan **Save these rules** lalu nyalakan **Automatic clean-up**. Ini mati sampai Anda menyalakannya, dan hanya menghapus apa yang disebut aturan tersimpan Anda.

### Bagaimana cara membersihkan hanya satu akun?
Di Manage data, pilih akunnya di bawah **Apply to**.

### Bagaimana cara menghapus chat tersimpan?
Buka akunnya → **Chat logs**, pilih satu atau lebih lalu tekan Delete, atau pakai menu untuk menghapus yang lama atau semuanya. Semuanya masuk ke Recycle Bin. Menghapus chat sebuah live menghapusnya dari Replay, Search, dan Analytics.

### Seorang penonton meminta saya menghapus datanya. Bagaimana caranya?
1. Klik kanan orangnya di daftar mana pun (chat, pengirim hadiah, pendukung, pengikut, tamu, hasil pencarian), atau tekan tiga titik di barisnya, lalu pilih **Erase this person's data…**.
2. Baca apa yang disimpan aplikasi tentang mereka: baris chat dan hadiahnya, tempatnya di daftar tamu dan peringkat, entrinya di daftar pengikut, catatan Anda tentang mereka beserta versi sebelumnya, gambarnya yang tersimpan.
3. Tekan **Erase**.

Data dihapus permanen, tidak dipindah ke Recycle Bin. Baris orang lain tetap persis seperti semula. Jika kotak mengatakan sebuah live masih berlangsung, hapus lagi setelah live itu berakhir: chat live yang sedang berjalan tidak disentuh.

**Do not store this person again** dicentang untuk Anda. Dengan itu aplikasi tidak menyertakan mereka di live, daftar, dan peringatan berikutnya. Untuk mengenali mereka, ia menyimpan tanda teracak dari ID TikTok mereka, bukan nama mereka. Mereka tetap tampil di pemutar live selama live berjalan; tidak ada yang disimpan.

### Apa yang tersisa saat saya menghapus seseorang?
1. Rekaman, klip, tangkapan layar, dan kartu. Satu orang tidak bisa dikeluarkan dari video atau gambar; hapus file-nya jika menampilkan mereka.
2. File yang Anda ekspor. Kotak memberi tahu berapa file di `Exports` yang menyebut nama mereka.
3. Apa yang diketik orang lain tentang mereka di chat.
4. Total sebuah live, seperti diamond dan komentarnya. Itu hanya angka biasa.
5. Apa pun yang sudah terkirim: laporan, peringatan Discord atau Telegram, file yang dibuat untuk PC lain.

Salinan database di `Backups` juga dibersihkan: yang harian, dan yang disimpan saat Anda mengimpor file dari PC lain (dengan "before-import" atau "replaced" dalam namanya).

Seseorang ditemukan lewat ID TikTok-nya, jadi orang lain dengan nama tampilan yang sama tidak pernah disentuh. Akun yang Anda pantau tidak dihapus dengan cara ini: [hapus akunnya](#how-do-i-stop-watching-an-account) saja.

### Bagaimana cara menyimpan lagi orang yang sudah dihapus?
Klik kanan mereka (di pemutar live yang mereka ikuti) lalu pilih **Store this person's data again…**. Apa yang sudah dihapus tidak kembali.

### Apa yang disimpan untuk setiap live?
Setiap komentar, hadiah, follow, dan share; like per orang; perubahan tamu; skor battle dan game; peringkat TikTok; jumlah penonton seiring waktu; dan semua orang yang terlihat di ruangan. Orang yang bergabung satu per satu tidak disimpan kecuali Anda menyalakan Settings → Live → **Log viewer joins**.

### Apakah ada yang keluar dari PC saya?
Hanya ini:

1. permintaan ke TikTok;
2. username live yang dimasuki, ke layanan penandatangan (Euler Stream) yang dipakai pustaka live-chat untuk membuka chat;
3. permintaan ke GitHub untuk pemeriksaan pembaruan, dan ke Python package index saat aplikasi atau alat unduhannya diperbarui;
4. peringatan yang Anda pilih untuk dikirim ke ntfy;
5. peringatan yang Anda pilih untuk dikirim ke kanal Discord atau chat Telegram Anda sendiri. Keduanya mati sampai Anda mengaturnya.

Tidak ada telemetri. Aplikasi HP disajikan oleh PC Anda sendiri ke jaringan Anda sendiri dan tidak mengirim apa pun ke internet. Laporan, daftar terima kasih, atau file untuk PC lain hanya keluar saat Anda sendiri yang mengirimnya. [Halaman privasi](https://tthostkit.github.io/privacy.html) memuat pernyataan lengkapnya.

### Bagaimana cara memindahkan semuanya ke PC baru?
Settings → Storage → Move to another PC. Buat file di PC lama, salin ke PC baru, impor di sana lalu restart. Ini menyalin satu kali; bukan sinkronisasi.

### Apakah impor menggabungkan dengan yang ada di PC?
Tidak. Impor menggantikan akun, live, postingan, aktivitas, dan orang di sana, setelah menyimpan salinan database lama di Backups. Rekaman, file chat, dan postingan yang sudah ada tidak pernah dihapus atau ditimpa.

### Apa isi file yang saya pindahkan, dan apakah privat?
Database, pengaturan Anda, gambar akun yang dipantau, dan apa yang Anda centang: chat, postingan, rekaman. File ini adalah file zip biasa tanpa kata sandi, dan memuat nama, komentar, dan hadiah orang lain serta catatan Anda tentang penonton. Simpan secara privat dan hapus setelah pemindahan. Kunci pemasangan ponsel Anda, pengaturan aplikasi HP, dan daftar orang yang bisa terhubung tidak pernah ada di dalamnya; kunci peringatan hanya jika Anda mencentangnya. Mengimpor file membiarkan pemasangan ponsel di PC itu seperti semula.

---

## 15. Pembaruan

### Bagaimana cara memperbarui aplikasi?
About → **Check for updates**, lalu **Install update**. Data dan pengaturan Anda tetap. Aplikasi juga bisa memeriksa sendiri: Settings → Updates.

### Bagaimana saya tahu pembaruan itu asli?
Aplikasi memeriksanya untuk Anda. Daftar checksum setiap rilis ditandatangani dengan kunci proyek; aplikasi menolak pembaruan yang daftarnya tidak ditandatangani dengan kunci itu, lalu memeriksa unduhan terhadap daftar. Jika salah satu pemeriksaan gagal, tidak ada yang dipasang. Ini dimulai dengan versi 2.2.0: versi lama hanya memeriksa checksum. File installer yang Anda unduh sendiri tidak diperiksa oleh apa pun; Anda bisa membandingkannya dengan `SHA256SUMS.txt` secara manual. Lihat [Updating](updating.md).

### Bagaimana cara memperbarui alat unduhan?
About → **Update download tools**. Ini memperbaiki sebagian besar masalah yang muncul setelah TikTok mengubah situsnya.

### Saya memasangnya dari Microsoft Store. Bagaimana cara pembaruannya?
Oleh Store, seperti aplikasi Store lainnya. Di salinan Store, pemeriksaan pembaruan aplikasi sendiri dan pembaruan alat unduhannya (yt-dlp, gallery-dl) dimatikan, dan About menyatakan **Updates come from the Microsoft Store**: aturan Store tidak mengizinkan aplikasi mengunduh kode baru, dan file aplikasi Store tidak bisa diubah. Alat unduhan baru datang bersama setiap pembaruan Store.

### Bisakah saya berpindah antara salinan Store dan salinan dari situs ini?
Ya. Keduanya menyimpan pengaturan, rekaman, dan statistik di folder yang sama, jadi masing-masing menemukan apa yang disimpan yang lain. Menghapus salinan Store tidak menghapusnya. Salinan Store ditandatangani oleh Microsoft, jadi Windows tidak menampilkan peringatan biru saat Anda memasangnya.

### Bagaimana cara melihat apa yang berubah?
Baca [changelog](../CHANGELOG.md) atau [halaman rilis](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Saat ada yang salah

### Bagaimana cara memeriksa bahwa semuanya berfungsi?
About → **Test with TikTok**. Ia memeriksa setiap akun, terhubung ke live jika ada yang sedang live, dan merekam sebentar. TikTok harus dapat dijangkau.

### Bilah samping menampilkan Offline. Apa yang harus saya lakukan?
TikTok tidak dapat dijangkau. Sambungkan VPN Anda atau periksa proxy Anda. Aplikasi mencoba lagi sendiri dan melanjutkan saat TikTok menjawab.

### Tertulis TikTok membatasi pemeriksaan. Apa artinya?
TikTok sementara menjawab tanpa data, biasanya karena terlalu banyak permintaan datang dari koneksi Anda. Aplikasi mengistirahatkan pemeriksaan itu, makin lama setiap kali, dan mencoba lagi sendiri. Live, chat, dan perekaman biasanya tetap berfungsi. Menaikkan waktu pemeriksaan di Settings → Monitoring membantu.

### Seorang tamu tampil sebagai angka. Mengapa?
TikTok mengirim tamu sebagai id pengguna. Namanya terisi setelah mereka chat, like, atau masuk peringkat, dan diingat untuk live berikutnya.

### Di mana saya melihat apa yang sedang dilakukan aplikasi?
About → **Open logs**, atau **Ctrl+Shift+G** dari mana saja. File ada di `Logs` di folder data Anda; **Open log folder** di About membukanya.

### Bagaimana cara mengatur ulang pengaturan saya?
Tutup aplikasi, ganti nama `%APPDATA%\TTHostKit\settings.json` lalu mulai aplikasi lagi. Data Anda tidak disentuh.

### Di mana saya melaporkan masalah?
[Buka issue](https://github.com/tthostkit/tthostkit/issues/new/choose) berisi versi dari About, apa yang Anda lakukan, apa yang terjadi, dan baris terakhir log. Hapus username yang tidak ingin Anda publikasikan. Perbaikan lainnya ada di [Troubleshooting](troubleshooting.md).

---

## 17. Tentang aplikasi

### Bisakah memantau akun privat?
Tidak. Akun privat dilaporkan sebagai privat, dan tidak ada yang bisa dibaca darinya.

### Apakah angka uangnya tepat?
Tidak. Aplikasi mengalikan diamond dengan nilai yang Anda atur, sebagai perkiraan. Pembayaran TikTok kepada kreator berbeda.

### Apakah angkanya mencakup seluruh live?
Angka mencakup apa yang dilihat aplikasi selama terhubung. Apa pun sebelum aplikasi bergabung, atau saat terputus, tidak ada.

### Apakah ini berafiliasi dengan TikTok?
Tidak. Ini alat independen. Pakailah dengan bertanggung jawab, dan hormati hak serta privasi kreator.

---

## 18. Menangkap dan membagikan

### Bagaimana cara mengambil tangkapan layar aplikasi?
Tekan **Ctrl+Shift+S** di jendela mana pun dari aplikasi, atau klik **Capture** di bagian bawah bilah samping → **Screenshot**. Jendela paling depan disimpan sebagai PNG di `Screenshots/<account>` dan disalin ke clipboard.

### Bagaimana cara merekam aplikasi dengan suara?
Tekan **Ctrl+Shift+R**, atau Capture → **Record**. Lencana merah kecil dengan penghitung waktu dan tombol berhenti muncul di atas bilah judul; lencana itu tidak ikut terekam. Tekan pintasan lagi atau tombol berhenti untuk menyelesaikan. MP4 disimpan di samping tangkapan layar. Suaranya adalah apa pun yang diputar PC; matikan lewat Capture → **Record sound**.

### Bagaimana cara merekam dalam bentuk TikTok?
Capture → **Recording shape** → 9:16. Agar gambar memenuhi bingkai, nyalakan **Presentation mode** lebih dulu.

### Apa itu mode presentasi?
Capture → **Presentation mode**, atau **Ctrl+Shift+P**. Bilah samping hilang, teks membesar, dan jendela menjadi 9:16, jadi rekaman sudah berbentuk TikTok dan terbaca di ponsel. **Esc** keluar darinya.

### Bagaimana cara menangkap hanya satu panel?
Klik kanan papan mana pun (Top gifters, grafik, scorecard) → **Save as image** atau **Record this**. Tidak ada hal lain di layar yang ikut dalam hasilnya.

### Bagaimana cara membuat kartu terima kasih untuk pengirim hadiah teratas saya?
Analytics → Host → Broadcasts → pilih live-nya → **Export** → **Share card** → **Top gifters card**. Gambar disimpan, ditampilkan dalam pratinjau, dan disalin ke clipboard bersama caption yang sudah disiapkan. Pengirim hadiah tampil dengan foto profil mereka.

### Kartu apa lagi yang ada?
**Battle result**, **Live recap**, dan **Milestone** (tonggak pengikut, atau rekor penonton puncak baru). **Animated card** membuat video pendek: balapan papan peringkat, hitungan naik diamond, dan putar ulang skor battle.

### Bagaimana cara mendapat semua yang dibutuhkan untuk satu postingan sekaligus?
Export → **End-of-live pack**. Satu folder berisi kartu rangkuman, kartu pengirim hadiah teratas, caption, dan, jika live-nya direkam, reel sorotan.

### Bagaimana cara mengubah ukuran kartu?
Settings → Capture → **Card size**: 9:16 untuk TikTok, Reels, dan Shorts, 1:1 untuk postingan feed, 16:9 untuk YouTube.

### Bagaimana cara menaruh warna dan kredit saya di semuanya?
Settings → Capture → **Brand kit**: dua warna, kredit editor Anda, dan hashtag untuk caption. Setiap akun bisa punya sendiri (Accounts → akunnya → pengaturannya sendiri). Tangkapan layar, gambar panel, dan rekaman host itu mendapat strip tipis dengan foto host, handle, dan kredit Anda.

### Apa itu panduan safe-zone TikTok?
Ia menandai di mana tombol dan caption TikTok sendiri berada pada video vertikal. Nyalakan dari menu Capture atau di pratinjau kartu. Ini hanya panduan dan tidak pernah ada di file yang disimpan. Zonanya perkiraan: TikTok tidak menerbitkan angka pasti.

### Bagaimana cara menyimpan momen yang baru saja terjadi di live?
Tekan **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Ia memotong 30 detik terakhir dari rekaman yang sedang berjalan ke `Clips/<account>`. Live-nya harus sedang direkam; aplikasi memberi tahu jika tidak. Panjangnya ada di Settings → Capture.

### Dari mana gambar pengirim hadiah berasal?
Aplikasi menyimpan gambar tiap pengirim hadiah saat hadiahnya tiba. Untuk live yang disimpan sebelum versi 1.9.0, ia mencoba tautan TikTok dari waktu itu; tautan itu kedaluwarsa setelah beberapa hari, jadi pengirim hadiah lama mungkin menampilkan inisial.

---

## 19. Analitik dan laporan

### Bagaimana tata letak halaman Analytics?
Enam lensa di bagian atas: **Overview**, **Host**, **Posts**, **Gifters**, **Audience**, dan **Reports**, masing-masing dengan tampilannya sendiri di bawahnya. Setiap tampilan berbentuk sama: pertanyaan, jawaban dalam satu atau dua kalimat, angka utama, satu grafik, lalu tabel.

### Di mana saya mulai di Analytics?
Pilih lensa. Ia terbuka pada **Summary**: jawaban utama lensa itu, satu grafik, dan setiap tampilan terdaftar beserta isinya. Tekan **See more** atau **Open** untuk membaca satu tampilan secara penuh.

### Beberapa tombol Analytics hilang di jendela kecil. Ke mana mereka?
Ke dalam **More** di ujung bar (compare, nilai diamond, Goal), tab ke **More views** di ujung baris tab, dan lensa ke **More lenses**. Tidak ada yang dihapus: lebarkan jendela dan mereka kembali ke barisnya.

### Bagaimana cara melihat satu periode, atau membandingkan dua?
Pilih periode di samping lensa (semua waktu, 7, 30, atau 90 hari terakhir, bulan ini, bulan lalu, tahun ini, atau **Custom dates…** untuk dua tanggal mana pun). **Compared with the period before** menambahkan perubahan tiap angka dibanding periode sebelumnya. Setiap tampilan di halaman mengikuti keduanya.

### Bagaimana cara melihat pemberian hadiah selama satu periode, untuk satu akun atau semuanya?
Analytics → Gifters → **Over time**. Pilih periode di bar. Anda mendapat diamond, nilai, hadiah, dan pengirim hadiah per hari, minggu, atau bulan (**Steps** mengubah pemotongan), pengirim hadiah teratas di tiap langkah, dan siapa yang memberi selama periode. **All accounts together** menjumlahkan setiap akun, dan dua tabel di bawah menyandingkan setiap akun yang Anda tambahkan. Ini menghitung hadiah yang dilihat aplikasi saat terhubung ke tiap live.

### Bagaimana cara mengatur nilai sebuah diamond?
Klik tombol nilai diamond di bar Analytics (di jendela sempit ada di bawah **More**). Atur nilai dan simbol mata uang, untuk setiap akun atau hanya yang sedang ditampilkan. Keduanya juga ada di Settings → Insights & clips. Setiap angka uang di aplikasi memakainya. Ini perkiraan: pembayaran TikTok sebenarnya bervariasi.

### Bagaimana cara mengatur target bulanan?
Analytics → **Goal**. Atur diamond dan pengikut baru untuk bulan itu. Overview → **Goals** lalu menunjukkan posisi Anda, di mana bulan akan berakhir pada laju ini, dan berapa live lagi yang dibutuhkan.

### Siapa yang harus saya coba rebut kembali?
Analytics → Gifters → **Win back**: pengirim hadiah rutin yang melewatkan tiga live terakhir atau lebih, diurutkan menurut seberapa banyak yang dulu mereka berikan. **Lifecycle** menunjukkan berapa lama pengirim hadiah bertahan dan kapan mereka cenderung berhenti.

### Kapan hadiah datang, dan berapa nilai battle?
Gifters → **Gift timing** menunjukkan bagian terbaik sebuah live dan berapa banyak yang datang saat battle atau dengan tamu di layar. Host → **Battles** membandingkan diamond per menit di dalam dan di luar battle, menurut lawan, dan mendaftar pengirim hadiah yang hanya memberi saat battle.

### Apakah penonton saya bertambah atau pergi?
Audience → **Loyalty**: dari orang yang pertama kali terlihat dalam satu minggu, berapa yang kembali di minggu-minggu berikutnya. **Funnel** menunjukkan berapa penonton yang chat, follow, dan memberi hadiah. **New followers** menunjukkan berapa orang yang follow lalu kembali.

### Apa yang harus saya ulang, dan berapa lama sebaiknya saya live?
Host → **What to repeat** meranking live Anda menurut hari, waktu, panjang, dan apakah ada battle atau tamu. **Length** menunjukkan di mana diamond per menit mulai turun.

### Apa yang dibicarakan orang di chat?
Host → **Chat topics**: kata yang paling sering dipakai (oleh setidaknya dua orang) dan pertanyaan yang diajukan, dengan apa yang naik dibanding periode sebelumnya.

### Bagaimana cara membandingkan beberapa host?
Reports → **Hosts side by side**: satu baris per host yang dipantau pada ukuran yang sama, masing-masing dengan nilai diamond-nya sendiri.

### Bagaimana cara mendapat laporan untuk dikirim?
Untuk satu periode: Reports → **Make the report** membuka laporan satu halaman untuk akun dan periode di bar; **Save as PDF** menyimpannya sebagai PDF. Laporan bulanan juga dibuat sendiri di awal setiap bulan (Settings → Goals & reports). Untuk satu live, lihat [Bagaimana cara mengirim laporan satu live kepada host?](#how-do-i-send-the-host-a-report-of-one-live)

### Apa itu peringatan tentang live yang tidak biasa?
Setelah live, aplikasi memberi tahu Anda jika live itu rekor, jauh di bawah biasanya, atau membawa kembali pengirim hadiah teratas setelah jeda. Pilih mana yang Anda terima di Settings → Notifications.

### Seberapa jauh ke belakang cakupannya, dan apa yang terlewat?
Cakupannya setiap live tersimpan dalam periode itu. Angka hanya mencakup apa yang dilihat aplikasi saat terhubung. Loyalty dan New followers membutuhkan live di setidaknya dua minggu berbeda sebelum menyimpulkan apa pun.

### Bagaimana cara berterima kasih kepada orang yang memberi di live terakhir saya?
Analytics → Gifters → **Thank-you list**. Ia mendaftar pemberi teratas, pemberi pertama kali, orang yang kembali, dan pengikut baru dari live terbaru, dengan tiga tombol **Copy**: teks pendek untuk caption, teks lebih panjang untuk komentar yang disematkan, dan @handle saja. **Supporters to thank** di Dashboard juga punya salin cepat. Aplikasi tidak memposting apa pun; Anda yang menempelkannya.

### Berapa penghasilan saya setiap bulan?
Analytics → Reports → **Income by month**: live, jam, diamond, dan perkiraan nilainya tiap bulan, dengan bagian platform dan biaya agensi jika take-home dinyalakan. Simpan sebagai spreadsheet atau halaman untuk dicetak. Ini perkiraan dari hadiah yang dilihat aplikasi, bukan pembayaran TikTok; kolom terakhir menghitung live yang hanya terlihat sebagian oleh aplikasi.

### Bisakah saya memasukkan angka saya dari TikTok Studio?
Ya, dari sebuah file. Unduh CSV atau XLSX dari halaman analitik TikTok Studio, lalu Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Periksa pratinjaunya: aplikasi ditulis tanpa contoh file TikTok, jadi ia menampilkan setiap kolom dan bertanya apa masing-masing sebelum menyimpan apa pun. Angka yang diimpor ditandai sebagai diimpor, dan **Remove imported numbers…** mengeluarkannya lagi. Lihat [panduan](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Pembantu live dan alat host

### Mengapa pengikut sebuah akun tidak tersinkron, dan bagaimana cara melihat apa yang sedang dilakukannya?
Buka akunnya → Followers. Baris di bawah hitungan menyebut apa yang terjadi: sedang membaca (dengan spinner, hitungan berjalan, dan bar kemajuan), kapan pembacaan berikutnya, atau mengapa menunggu (TikTok tidak dapat dijangkau, TikTok membatasi pembacaan daftar, pemantauan dijeda, daftar dimatikan atau privat). Daftar dibaca ulang sekali sehari secara bawaan; **Sync** membaca sekarang. Bilah samping dan header akun menampilkan hal yang sama selama pemeriksaan berjalan.

### Bagaimana cara diperingatkan saat ruangan mulai kosong?
Panel **Alerts** milik co-pilot memperingatkan saat penonton atau laju chat turun sebesar porsi tertentu dalam waktu tertentu. Settings → Live helpers → Drop alerts mengatur porsinya, waktunya, masa tenang setelah peringatan, dan apakah memantau penonton, chat, atau keduanya.

### Bagaimana saya tahu saat pendukung teratas datang?
Co-pilot memberi tahu satu kali saat seseorang di segmen yang Anda pilih bergabung atau pertama kali bicara, dengan suara opsional. Settings → Live helpers → Supporter arrives. TikTok tidak mengirim setiap join di ruangan besar, jadi kedatangan bisa muncul saat komentar atau hadiah pertama mereka.

### Apa baris di bawah bar battle?
Selisihnya, seberapa cepat tiap pihak mencetak skor, dan berapa yang Anda butuhkan per menit untuk menyamakan. Detik-detik penutup disorot. Settings → Live helpers → Battles mengatur panjang jendela itu.

### Apa yang saya dapat setelah setiap live?
Sebuah ringkasan: momen teratas, penurunan penonton terbesar, siapa pun yang baru di antara pengirim hadiah teratas Anda, dan hingga lima saran. Ringkasan disimpan di Exports dan muncul di Activity. Settings → Live helpers → After a live.

### Bagaimana cara menaruh bar target, papan peringkat, atau hadiah terbaru di OBS?
Settings → Live helpers → **Overlays for OBS**, lalu restart aplikasi. Buka `http://127.0.0.1:8765/` untuk alamatnya (bar target, papan peringkat, hadiah terbaru, polling, dan pemenang) lalu tambahkan salah satunya sebagai sumber Browser. Mereka hanya berfungsi di PC ini dan memakai warna merek Anda.

### Bagaimana cara melihat apa yang tersisa setelah platform dan agensi saya?
Settings → Goals & reports → Take-home: atur bagian platform dan biaya agensi. Analytics → Overview lalu menampilkan take-home di samping perkiraan nilai.

### Bisakah target live naik sendiri?
Ya. Settings → Goals & reports → "Raise the live goal when it is reached", dengan langkah dan batas opsional.

### Bagaimana cara mengirim pesan ke pendukung yang sudah diam?
Klik kanan mereka → **Copy a message for them**. Templat Anda sendiri diisi dan disalin; tempel di tempat Anda ingin mengirimnya. Aplikasi tidak mengirim apa pun.

### Apakah postingan mengangkat live berikutnya, dan jeda berapa yang paling baik?
Analytics → Posts → **Posts and lives** membandingkan live setelah tiap postingan dengan biasanya Anda, dan menunjukkan jeda mana antara memposting dan live yang paling baik, beserta berapa postingan yang mendasarinya.

### Bagaimana cara membandingkan diri saya dengan satu host lain?
Analytics → Reports → **Rival**. Pilih saingan di Settings → Goals & reports, atau biarkan kosong untuk host yang dipantau dengan penonton bersama terbanyak. Ia juga mendaftar pengirim hadiah mereka yang belum pernah terlihat di live Anda.

### Apa itu prakiraan?
Analytics → Overview → **Forecast** memperkirakan diamond untuk jam yang Anda rencanakan live, dari live terbaru Anda, dengan rentang yang mungkin. Ini perkiraan, bukan janji.

### Bagaimana cara menyembunyikan spam dan menandai kata di co-pilot?
Settings → Live helpers → Spam and warn words. Pesan yang terlalu sering diulang dikeluarkan dari daftar. "My warn words" adalah daftar Anda sendiri; ia tidak menyatakan apa pun tentang aturan TikTok.

### Apa itu tampilan moderator?
Co-pilot tanpa angka uang, untuk orang yang membantu di ruangan. Anda juga bisa memilih panel mana yang ditampilkannya.

### Bisakah aplikasi membacakan hadiah dengan suara saat saya live?
Ya, selama co-pilot terbuka untuk live itu. Klik tombol speaker di co-pilot. Pilih apa yang diucapkan dan hadiah terkecil yang layak dibacakan. Suara hanya terdengar di PC Anda; tidak ada yang dikirim ke live. Tutup co-pilot dan suara berhenti. PC tanpa suara terpasang memutar bunyi pendek sebagai gantinya.

### Bagaimana cara mengadakan giveaway yang adil?
Co-pilot → Giveaway. Atur aturannya, bacakan, lalu tekan Draw. Pemenang dipilih oleh sumber acak aman milik komputer. "Copy proof" memberi waktu, aturan, berapa yang ikut, dan pemenang. Undian ulang dicatat sebagai undian ulang.

### Bisakah aplikasi memposting polling atau pemenang di chat?
Tidak. Aplikasi hanya membaca live. Tab Poll menampilkan satu baris untuk diucapkan, lalu menghitung satu suara per orang dari chat, selama co-pilot terbuka dengan polling berjalan.

### Bagaimana cara diingatkan sebelum live yang saya rencanakan?
Menu co-pilot → **Before you go live…**, atau tombol **Before you go live** di halaman Live akun → Weekly plan. Tambahkan slot Anda. Peringatan datang 15 menit sebelumnya; ubah di samping "Remind me". Ia hanya datang saat aplikasi berjalan.

### Bisakah alat lain bereaksi terhadap hadiah besar?
Settings → Live helpers → Gift-tier triggers. Satu baris ditulis ke `Triggers/events.jsonl` di folder data saat hadiah mencapai sebuah tingkat, dan dikirim ke `/api/events` saat overlay menyala. Hanya di PC ini.

---

## 21. Bekerja dengan tim

### Bagaimana cara mengizinkan pembantu memakai aplikasi HP?
Settings → Phone app → **People who can connect**. Ketik nama mereka, pilih **Full access** atau **View only**, lalu tekan **Add a person**. Tautan dan kode ditampilkan satu kali: mereka memindai kodenya, atau Anda mengirim tautannya. Mereka harus berada di jaringan yang sama dengan PC. Jangan berikan kode Anda sendiri kepada siapa pun. Lihat [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Apa yang bisa dilihat pembantu view-only?
Semua yang bisa dilihat orang dengan akses penuh: live, chat, hadiah, pendukung, rekaman, analitik, dan catatan serah terima. View only membatasi apa yang bisa diubah seseorang, bukan apa yang bisa dilihatnya. Mereka tidak bisa menjeda, merekam, menambah akun, atau, kecuali Anda mengizinkan, menulis catatan.

### Siapa yang bisa membaca catatan saya tentang penonton?
Hanya Anda, di PC, sampai Anda menyalakan Settings → Phone app → **Show notes about viewers in the phone app**. Ini mati secara bawaan. Setelah menyala, semua orang yang dipasangkan dengan aplikasi HP bisa membacanya, dan yang punya akses penuh bisa menulisnya. Catatan serah terima pada sebuah akun berbeda: semua yang dipasangkan selalu bisa membacanya.

### Bagaimana cara menghentikan satu pembantu?
Settings → Phone app → People who can connect → tempat sampah di samping nama mereka. Tautan mereka berhenti berfungsi dan ponsel yang mereka buka terputus dalam hitungan detik. Tidak ada orang lain yang terpengaruh. **New link** memberi mereka tautan baru dan mengakhiri yang lama.

### Bagaimana cara mengirim host laporan satu live?
Buka live yang sudah lewat lalu tekan **Report** (atau Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML menghasilkan satu file yang terbuka di browser mana pun dan bisa dicetak ke PDF; Copy text memberi isi yang sama untuk aplikasi chat. Laporan ini menyebut nama penonton dan hadiah mereka, jadi kirim hanya kepada orang yang boleh melihatnya.

### Bisakah peringatan dikirim ke Discord atau Telegram tim saya?
Ya, dengan webhook Discord atau bot Telegram Anda sendiri: Settings → Notifications → Alerts for a team. Tempel tautan webhook Discord, atau token bot Telegram dan chat ID, nyalakan lalu kirim tes. Pilih peringatan mana yang dikirim ke sana di tabel Events.

### Apa yang dikirim peringatan Discord atau Telegram, dan siapa yang melihatnya?
Hanya teks peringatan yang Anda centang: akunnya, apa yang terjadi, dan kadang nama atau kata seorang penonton. Teks itu pergi ke Discord atau Telegram, dan semua orang di kanal atau chat itu bisa membacanya. Tidak ada yang dikirim selama kanalnya mati.

### Apakah tautan webhook Discord atau token bot Telegram saya aman di aplikasi?
Ia disimpan di file pengaturan di PC ini, diketik tersembunyi dan tidak pernah ditulis ke log. Aplikasi hanya mengirimkannya ke alamat Discord dan Telegram sendiri. Perlakukan seperti kata sandi; jika bocor, hapus webhook atau cabut tokennya.

### Apa yang sebaiknya disepakati sebuah tim?
Siapa yang boleh melihat nama dan hadiah penonton, ke mana laporan dan peringatan dikirim, dan siapa yang menghapus file setelah dipakai. Daftar singkat ada di [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
