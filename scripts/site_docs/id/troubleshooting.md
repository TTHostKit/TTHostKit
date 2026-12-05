# Pemecahan masalah

## Mulai di sini: tiga pemeriksaan yang menyelesaikan sebagian besar masalah

1. **Lihat Logs.** About → **Open logs** (atau Ctrl+Shift+G) menjelaskan apa yang gagal dan mengapa, dengan kata-kata sederhana. File-nya ada di `<data folder>\Logs`.
2. **Periksa bagian bawah sidebar.** Di sana tertulis apakah aplikasi sedang memantau, dijeda, offline, atau dibatasi oleh TikTok.
3. **Periksa versinya.** **About** menampilkannya dan punya tombol pembaruan. Banyak gangguan sudah diperbaiki di versi terbaru.

Temukan masalah Anda di bawah menurut tempat terjadinya. Setiap baris menyebutkan apa yang Anda lihat, penyebabnya, dan yang harus dilakukan.

- [Memasang dan memulai](#installing-and-starting)
- [Bahasa](#language)
- [Terhubung ke TikTok](#connecting-to-tiktok)
- [Peringatan di PC](#alerts-on-the-pc)
- [Peringatan di ponsel Anda](#alerts-on-your-phone)
- [Aplikasi ponsel](#the-phone-app)
- [Merekam](#recording)
- [Menonton dan putar ulang](#watching-and-replay)
- [Orang, daftar, dan angka](#people-lists-and-numbers)
- [Penyimpanan](#storage)
- [Memperbarui](#updating)
- [Di Mac](#on-a-mac)
- [Mengatur ulang pengaturan](#reset-the-settings)
- [Melaporkan masalah](#report-a-problem)

## Memasang dan memulai

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Kotak biru: **Windows protected your PC** | Installer tidak ditandatangani dengan sertifikat berbayar, jadi Windows memperingatkannya seperti program baru dari pengembang kecil | Klik **More info**, lalu **Run anyway**. Anda bisa memeriksa filenya dulu: lihat "Check your download" di [halaman unduh](https://tthostkit.github.io/download.html). |
| Baris PowerShell mengunduh semuanya, lalu tidak ada yang terpasang | Salinan lama baris pemasangan tidak bisa menjalankan penyiapannya di PC dengan kebijakan skrip bawaan Windows | Jalankan baris yang sama lagi: kini penyiapan dimulai dengan cara yang diizinkan kebijakan itu, dan memberi tahu dengan jelas jika sebuah langkah gagal. |
| Pemasangan tampak macet selama beberapa menit | Pemasangan pertama mengunduh bagian-bagian yang dipakai aplikasi | Biarkan saja. Perlu internet dan biasanya memakan waktu beberapa menit. |
| Aplikasi tidak mau mulai | File atau paketnya rusak | Jalankan installer lagi; ia memperbaiki aplikasi dan menjaga data serta pengaturan Anda. Lalu lihat `Logs\tthostkit.log`. |
| Ikon Desktop tidak berbuat apa-apa, atau ada dua | Desktop Anda dibagi antar PC lewat OneDrive, dan ikonnya dibuat di PC lain | Pakai ikon bernama **TT HostKit (this PC's name)**, atau entri di menu Start. Sejak versi 2.0.6 installer memberi tiap PC ikonnya sendiri. |
| Aplikasi terbuka tetapi tidak menampilkan akun atau data | Aplikasi membaca folder data yang berbeda | Settings → Storage → **Data folder**: kosong berarti bawaan. Arahkan kembali ke folder yang berisi data Anda lalu restart. |
| Halaman yang biasa saya pakai hilang dari menu | Disembunyikan dengan **Show these areas** | Settings → Essentials → **Show these areas**: nyalakan lagi. Tidak ada yang dihapus. |
| Logs tidak ada di menu | Pindah ke About | About → **Open logs**, atau Ctrl+Shift+G. |
| Ctrl+angka membuka halaman yang berbeda dari sebelumnya | Angkanya mengikuti menu, yang kini punya Recordings | Ctrl+1 sampai Ctrl+9 adalah Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 adalah About. |
| Jendela tertutup tetapi aplikasi masih berjalan | Itu pengaturan **Close button hides to tray** | Klik kanan ikon baki → **Quit**, atau matikan pengaturannya di Settings → General. |

## Bahasa

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Aplikasi memakai bahasa yang tidak bisa saya baca | Bahasa dipilih secara keliru, atau aplikasi mengambil bahasa PC | Klik kanan ikon baki → entri dengan ikon globe yang berakhiran "· Language" → **English**, yang pertama di daftar. Atau buka Settings → General: tombol bertanda **English** di samping pengaturan pertama selalu ditulis dalam bahasa Inggris. Aplikasi berubah seketika. |
| Huruf tampil sebagai kotak kosong | PC tidak punya font untuk aksara itu. Windows 11 punya satu untuk setiap bahasa aplikasi; Windows yang lebih lama mungkin tidak | Kembali ke English seperti di baris di atas. Menambahkan bahasa di Windows Settings → Time & language mungkin memasang fontnya; lalu pilih lagi. Mohon [laporkan](#report-a-problem) dengan bahasa dan versi Windows Anda. |
| Sebagian teks masih berbahasa Inggris | Chat, nama, dan nama hadiah ditampilkan sebagaimana dikirim TikTok; beberapa tombol sistem (Yes, No, Cancel) dan kata kunci yang diketik tetap dalam bahasa Inggris; bantuan dan situs web hanya dalam bahasa Inggris | Memang demikian. Satu kalimat utuh dari aplikasi yang tetap berbahasa Inggris adalah terjemahan yang hilang: [laporkan](#report-a-problem). Lihat [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Terjemahan salah atau terbaca janggal | Terjemahannya dibuat oleh mesin dan belum dibaca oleh penutur asli | [Laporkan](#report-a-problem), atau perbaiki sendiri: lihat [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Sebuah jendela tetap dalam bahasa lama setelah saya mengubahnya | Jendela yang terbuka sendiri (putar ulang, co-pilot, penampil live) mempertahankan teksnya | Tutup jendela itu lalu buka lagi. |
| Peringatan lama di Activity dalam bahasa lain | Peringatan disimpan dalam bahasa saat dibuat | Memang demikian. Peringatan baru memakai bahasa yang baru. |
| Aplikasi ponsel berbahasa berbeda dari PC | Bahasa dipilih di ponsel itu | Di ponsel: More → Language → **Same as the PC**. |
| Sebuah pengaturan mengabaikan kata yang saya ketik | Di pengaturan yang mencantumkan kata kunci untuk diketik, hanya kata bahasa Inggris yang ditampilkan yang dipahami | Ketik kata bahasa Inggris yang ditampilkan di bantuan satu baris pengaturan itu. |

## Terhubung ke TikTok

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Sidebar menampilkan **Offline - TikTok unreachable** | VPN mati, atau TikTok diblokir di jaringan Anda | Sambungkan VPN, atau atur proxy di Settings → Network. Pemeriksaan berlanjut sendiri. |
| Sebuah akun menampilkan **Issue** | Username salah, akun dihapus atau dibanned, atau blokir sementara | Buka akun untuk membaca masalah terakhir, lalu tekan **Check now**. Jika username berubah, tambahkan akun lagi dengan nama barunya. |
| Setiap akun gagal pada pemeriksaan profil atau postingan | TikTok mengubah situs webnya | About → **Update download tools**, lalu restart. Jika berlanjut, [laporkan](#report-a-problem). |
| Sidebar atau sebuah akun menampilkan **TikTok is limiting checks** | TikTok untuk sementara menjawab tanpa data, biasanya setelah banyak permintaan dari koneksi Anda | Tidak perlu berbuat apa-apa: pemeriksaan itu beristirahat 15 menit, lalu lebih lama, dan berlanjut sendiri. Istirahat itu diingat jika Anda me-restart aplikasi, jadi restart tidak mempersingkatnya. Live, chat, dan perekaman biasanya tetap berfungsi. Jika terus terjadi, naikkan interval di Settings → Monitoring. |
| Terlalu banyak permintaan, atau halaman pemeriksaan bot | Interval terlalu pendek untuk jumlah akun | Naikkan interval di Settings → Monitoring. |
| **Add account** menyatakan "Not a username" | Hanya @username dan tautan tiktok.com/@name yang diterima | Tempel username (huruf, angka, _ dan ., 2 sampai 24 karakter) atau tautan profil. Tautan ke satu video atau tautan bagikan tidak bisa. |
| Sebuah akun menyatakan **is private now** | Pemiliknya membuatnya privat | Tidak ada yang bisa dibaca selama privat. Aplikasi terus memeriksa diam-diam dan melanjutkan jika akun menjadi publik lagi. |

## Peringatan di PC

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Tidak ada pop-up sama sekali | Do Not Disturb atau Focus Windows aktif, atau pop-up dimatikan untuk aplikasi ini | Windows Settings → System → Notifications → **TT HostKit**: On. Di aplikasi, periksa Settings → Notifications dan bahwa **Quiet** di bagian bawah sidebar tidak menyala. |
| Tidak ada pop-up untuk satu akun | Peringatan dimatikan untuk akun itu | Buka akun → pengaturannya → **Alerts on**. |
| Pop-up datang tetapi tanpa suara | **Toast sound** mati, atau suaranya diatur ke none | Settings → Notifications → **Toast sound** dan **Which sound**. |
| File suara saya sendiri tidak diputar | File dipindahkan atau bukan .wav | Pilih lagi di Settings → Notifications → **My own sound file**. File yang hilang kembali ke suara Windows. |
| Tidak ada yang datang di malam hari | Quiet hours | Settings → Notifications → **Quiet**. |
| Peringatan suara tidak mengucapkan apa-apa | Co-pilot ditutup, peringatan suara mati atau dibisukan, atau PC tidak punya suara terpasang | Peringatan suara hanya berfungsi saat co-pilot terbuka untuk live itu. Klik tombol speaker di co-pilot. Tanpa suara terpasang, pilih bunyi, atau tambahkan suara di pengaturan ucapan Windows. |
| Tidak ada yang datang di Discord atau Telegram | Channel mati, tautan atau tokennya salah, atau peringatan itu tidak dicentang | Settings → Notifications → **Alerts for a team** → **Send a test message**. Lalu centang peringatan di kolom Discord atau Telegram pada tabel Events, di bawah Advanced. Do not disturb, quiet hours, dan "Alerts on" sebuah akun juga menahannya. |

## Peringatan di ponsel Anda

Panduan lengkap, dengan penyiapan, ada di [TT HostKit di ponsel Anda](phone.md#part-1-phone-alerts).

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Tes tidak pernah sampai | Ponsel tidak berlangganan channel ini | Settings → Notifications: pindai kode lagi di aplikasi ntfy, nyalakan **ntfy push to phone**, tekan **Send test to phone**. |
| Tes sampai, peringatan sungguhan tidak | Sakelar ponsel untuk peristiwa itu mati | Settings → Notifications: nyalakan kolom ponsel untuk peristiwa yang Anda inginkan. |
| Peringatan terlambat di Android | Ponsel menidurkan ntfy untuk menghemat baterai | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Peringatan berhenti setelah **New topic** | Ponsel masih mendengarkan channel lama | Pindai kode yang baru. |

## Aplikasi ponsel

Panduan lengkap, dengan pemasangan, ada di [TT HostKit di ponsel Anda](phone.md#part-2-the-phone-app).

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Halaman tidak pernah dimuat di ponsel | Jaringan berbeda, firewall, atau VPN | Wi-Fi yang sama dengan PC (bukan data seluler, bukan jaringan tamu). Izinkan **Python** di jaringan **Private** pada Windows Firewall. Jika PC memakai VPN, nyalakan "allow local network access" miliknya. |
| **Pair this phone** muncul | Ponsel ini tidak punya kunci, atau kuncinya diubah | Pindai kode di Settings → Phone app. |
| Kemarin berfungsi, hari ini tidak | PC tertidur, aplikasi ditutup, atau alamat PC berubah | Bangunkan PC, buka aplikasi, pindai kode lagi. |
| Settings menyatakan **could not start on this port** | Program lain memakai port itu | Settings → Phone app → **Port**: coba 8788. |
| Pembantu melihat **View only** dan tanpa tombol | Mereka ditambahkan dengan akses hanya lihat | Settings → Phone app → People who can connect → **Full access** di samping nama mereka. |
| Catatan tentang penonton tidak tampil di ponsel | Catatan tetap di PC sampai Anda membagikannya | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Semua yang terpasang kemudian bisa membacanya. |
| **Send to phone** menyatakan "Not ready to send" | Aplikasi ponsel dimatikan atau tidak berjalan | Settings → Phone app: nyalakan dan pasangkan ponsel sekali. |
| Rekaman tidak diputar di ponsel | Bukan MP4, atau ponsel tidak bisa mendekodenya | Settings → Live → **Recording format** → MP4 untuk rekaman berikutnya. Putar yang ini di PC. |

## Merekam

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Rekaman tidak mulai | ffmpeg tidak ada | Jalankan `winget install Gyan.FFmpeg` di PowerShell, atau atur path-nya di Settings → Live. Di Mac: `brew install ffmpeg`. |
| Rekaman tidak mulai di salinan Microsoft Store | Salinan Store tidak pernah memasang ffmpeg sendiri | Jalankan `winget install Gyan.FFmpeg` sekali di PowerShell, lalu mulai aplikasi lagi. |
| Live tidak terekam sendiri | Auto-record mati | Settings → Live → **Auto-record lives**, atau nyalakan untuk satu akun di pengaturan akun itu. Recordings → **Status and missed lives** menyebutkan akun mana yang direkam dan mengapa yang lain tidak. |
| Saya tidak tahu apakah sebuah live terekam | Aplikasi menyimpan daftar | Recordings → **Status and missed lives** mencantumkan setiap live yang tidak terekam atau hanya sebagian, dengan alasannya, dan waktu saat aplikasi tidak bisa memeriksa. |
| "May have been missed" tercantum, tetapi tidak ada yang live | Aplikasi hanya tahu bahwa ia tidak bisa memeriksa selama dua puluh menit atau lebih | Tidak perlu berbuat apa-apa. Ini memberi tahu kapan aplikasi tidak memantau, bukan bahwa sebuah live terjadi. |
| Rekaman berhenti setelah beberapa jam | Batas panjang rekaman maksimum tercapai | Settings → Live → **Maximum recording length**. Bisa diatur per akun. |
| Rekaman lama hilang | **Recordings to keep per account** diatur, atau aturan pembersihan menghapusnya | Settings → Live: 0 menyimpan semuanya. About → Manage data menampilkan aturan pembersihan. Tandai rekaman **Keep for ever** di halaman Recordings dan tidak ada yang menghapusnya. |
| **Clip with captions…** tidak ada, atau menyatakan ffmpeg tidak bisa | Live tidak punya rekaman, atau ffmpeg ini tidak punya filter subtitle | Klip memerlukan rekaman dari bagian itu. Pasang ffmpeg lengkap: `winget install Gyan.FFmpeg`. |
| Rekaman sangat besar | Disimpan persis seperti yang dikirim TikTok | Settings → Live → **Make recordings smaller**. Aplikasi mengecilkan tiap rekaman setelah live. |
| Sebuah live tidak terekam dan Logs menampilkan error dari versi lama | Salinan yang terpasang sudah usang | About → perbarui, atau jalankan installer terbaru. |

## Menonton dan putar ulang

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Penampil menampilkan **Can't play this stream** | Alamat stream kedaluwarsa, atau live berakhir | Tutup penampil lalu buka lagi. |
| Putar ulang punya chat tetapi tanpa video | Live itu, atau bagian darinya, tidak direkam | Nyalakan auto-record untuk menyimpan videonya di masa depan. Chat, hadiah, dan angka disimpan untuk setiap live yang diikuti aplikasi (Settings → Live → **Auto-connect to live chat**). |
| Seorang tamu tampil sebagai **Guest #123456** | TikTok memberi tamu hanya berupa angka | Namanya terisi setelah mereka chat, menyukai, atau masuk peringkat, dan sejak itu di setiap live. |
| Bar battle menampilkan **Host 1234**, bukan nama | Aplikasi bergabung di tengah battle; TikTok memberi nama host saat battle dimulai | Nama muncul saat battle berikutnya dimulai dan diingat untuk live itu. |
| Tidak ada skor battle atau game di putar ulang live lama | Skor tidak disimpan sebelum versi 1.4.0 (battle) dan 1.5.0 (poin multi-tamu) | Live yang disimpan sejak itu punya skornya. |
| Jendela berkedip saat Browse pertama kali dibuka | Versi lama | Perbarui: ini diperbaiki di 2.0.3. |

## Orang, daftar, dan angka

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Daftar pengikut lebih pendek dari jumlah di profil | TikTok hanya memberikan sebagian daftar besar, sekitar 10.000 orang | Memang demikian. Aplikasi menyimpan semua orang yang sudah diberikan dan tidak menandai siapa pun sebagai pergi kecuali hampir seluruh daftar kembali. |
| Daftar berhenti di 100 baris | Daftar panjang dimuat 100 sekaligus | Tekan **Show more** di bawah daftar. |
| Angka uang terlihat salah | Nilai satu diamond adalah perkiraan yang bisa Anda atur | Settings → Insights & clips → **Value of one diamond** dan **Currency symbol**. Tiap akun bisa punya sendiri. |
| Tampilan analitik menyatakan tidak ada yang bisa ditampilkan | Tidak ada live pada periode yang dipilih | Pilih periode lebih panjang di bagian atas Analytics. |
| Tombol atau tab Analytics tidak ada | Jendela sempit | Letaknya di bawah **More**, **More views**, atau **More lenses** di ujung tiap baris. |
| File TikTok Studio mengimpor angka yang salah | Aplikasi salah menebak kolom; nama kolom TikTok bervariasi | **Remove imported numbers…**, impor lagi, dan atur tiap kolom sendiri di pratinjau. |
| Sebuah panel terhimpit menjadi sehelai | Pembagi tersimpan yang lama | Seret celah di antara panel. Sejak 2.2.0 panel yang terhimpit tidak lagi diingat. |

## Penyimpanan

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Disk makin penuh | Rekaman menumpuk | About → **Manage data**: hapus rekaman yang lebih lama dari sekian hari, atau batasi total ukurannya. Lihat juga **Make recordings smaller** dan **Recordings to keep per account**. |
| Saya menghapus akun tetapi filenya masih ada | Kotak **Also remove its library** tidak dicentang saat dihapus | File ada di folder data di bawah Recordings, Downloads, dan ChatLogs, di folder bernama akun itu. Hapus folder-folder itu, atau tambahkan akun lagi dan hapus dengan kotak dicentang. |
| Sebuah pesan menyatakan **database was restored from a backup** | File yang menyimpan daftar (akun, live, aktivitas) rusak, misalnya karena listrik padam atau disk penuh | Tidak perlu berbuat apa-apa. Salinan harian terbaru ditaruh sebagai penggantinya dan file yang rusak disimpan di sampingnya. Rekaman dan file chat terpisah dan tidak terpengaruh; apa pun yang tercatat setelah salinan hari itu hilang dari daftar. |
| Saya ingin salinan database yang lebih lama | Aplikasi menyimpan satu per hari selama seminggu | Tutup aplikasi. Di folder data, `Backups` berisi satu file untuk tiap hari, dengan tanggal di namanya (`tthostkit-<date>.sqlite3`; salinan yang dibuat sebelum versi 2.2 diawali nama yang lebih lama dan berfungsi sama). Salin yang Anda inginkan menimpa `tthostkit.sqlite3` di folder data, lalu mulai aplikasi. |
| `Backups` berisi sepasang file berakhiran `-wal` dan `-shm` yang tidak saya buat | Salinan aplikasi lain, yang dimulai saat melihat folder data kosong, meninggalkan file sampingnya di samping database Anda | Tidak perlu berbuat apa-apa. Sejak versi 2.2.1 aplikasi memindahkan file samping seperti itu ke `Backups` dan membuka database Anda tanpa file itu, karena membuka keduanya bersamaan bisa mengosongkannya. Tidak ada yang dihapus, dan file samping milik database Anda dibiarkan. |
| Database bernama `tthostkit.sqlite3` dan log `tthostkit.log`, bukan nama lama | Versi 2.2 mengganti namanya | Aplikasi mengganti nama file lama saat pertama mulai setelah pembaruan. Jika file sedang dipakai saat itu, ia mencoba lagi di start berikutnya; tidak ada yang hilang sementara itu. |
| Saya ingin semuanya di drive lain | Folder data bisa dipindahkan | Tutup aplikasi, pindahkan foldernya, lalu atur Settings → Storage → **Data folder** ke tempat barunya. |
| Saya ingin semuanya di PC lain | Ada alat untuk itu | Settings → Storage → **Move to another PC**. Ini menyalin sekali dan mengganti daftar di PC lain; tidak menggabungkan. |
| Setelah mengimpor file dari PC lain, daftar lama hilang | Mengimpor mengganti akun, live, postingan, aktivitas, dan orang | Database sebelumnya ada di `Backups` folder data, dengan "replaced" di namanya. Tutup aplikasi dan salin menimpa `tthostkit.sqlite3` untuk kembali. Rekaman dan file chat tidak tersentuh. |

## Memperbarui

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Tombol pembaruan gagal | Unduhan terputus atau tidak cocok dengan checksum-nya, atau sebuah paket tidak bisa dipasang | Tidak ada yang hilang: pembaruan yang gagal mengembalikan versi lama. Coba lagi, atau jalankan installer terbaru. |
| "This release is not signed with the project's key; nothing was installed" | Aplikasi memeriksa tanda tangan tiap pembaruan dan yang ini tidak punya, atau salah | Tidak ada yang terpasang dan tidak ada yang hilang. Coba lagi nanti. Jika tetap begitu, jangan pasang rilis itu secara manual: [laporkan](#report-a-problem). |
| Aplikasi kembali ke versi lama setelah memperbarui | Versi baru tidak bisa mulai di PC ini, jadi aplikasi membatalkan pembaruan | Aplikasi tidak akan memasang versi itu lagi sendiri selama seminggu. Lihat Logs untuk alasannya dan [laporkan](#report-a-problem); **Install and restart** di halaman About mencoba lagi saat Anda memilihnya. |
| Aplikasi masih menampilkan versi lama | Belum di-restart | Klik kanan ikon baki → **Quit**, lalu buka aplikasi lagi. |

## Di Mac

Versi Mac adalah beta yang belum dicoba di Mac sungguhan. Lihat [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| "No Mac download for this chip yet" | Rilis itu tidak punya file Mac | Pakai rilis terbaru; file Mac disertakan sejak 2.0.6. |
| Aplikasi tidak terbuka di Mac Apple-silicon | Build-nya untuk Intel dan memerlukan Rosetta | Di Terminal: `softwareupdate --install-rosetta` |
| Rekaman tidak mulai | ffmpeg tidak terpasang | Di Terminal: `brew install ffmpeg` (Homebrew ada di brew.sh). |
| Merekam aplikasi gagal, atau gambarnya hitam | Mac belum diizinkan merekam layar | System Settings → Privacy & Security → Screen Recording → izinkan TT HostKit, lalu mulai lagi. |
| File .dmg yang diunduh diblokir | Tidak ditandatangani | Pasang dengan baris Terminal sebagai gantinya. |
| Aplikasi menutup sendiri saat keluar dari mode presentasi | Diperbaiki di 2.2.3 | Perbarui ke versi terbaru. Ini hanya terlihat pada pemeriksaan Mac otomatis. |

## Mengatur ulang pengaturan

Tutup aplikasi, ganti nama `%APPDATA%\TTHostKit\settings.json` (di Mac: `~/Library/Application Support/TTHostKit/settings.json`), lalu mulai aplikasi lagi. Akun, rekaman, dan riwayat Anda tidak ada di file itu dan tidak tersentuh.

## Melaporkan masalah

[Buka issue](https://github.com/tthostkit/tthostkit/issues/new/choose) dan sertakan:

1. versi aplikasi, dari **About**;
2. Windows atau Mac, dan versinya;
3. apa yang Anda lakukan, apa yang Anda harapkan, dan apa yang terjadi;
4. 50 baris terakhir `Logs\tthostkit.log`. Hapus username yang tidak ingin Anda publikasikan.
