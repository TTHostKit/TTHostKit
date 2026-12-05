# Penyelesaian masalah

## Mula di sini: tiga semakan yang menyelesaikan kebanyakan masalah

1. **Lihat Logs.** About → **Open logs** (atau Ctrl+Shift+G) menyatakan apa yang gagal dan sebabnya, dalam kata-kata biasa. Fail berada di `<data folder>\Logs`.
2. **Semak bahagian bawah bar sisi.** Ia menyatakan sama ada aplikasi sedang memantau, dijeda, luar talian, atau dihadkan oleh TikTok.
3. **Semak versi.** **About** menunjukkannya dan mempunyai butang kemas kini. Banyak kerosakan sudah dibaiki dalam versi terbaharu.

Cari masalah anda di bawah mengikut tempat ia berlaku. Setiap baris menyatakan apa yang anda lihat, sebabnya, dan apa yang perlu dilakukan.

- [Memasang dan memulakan](#installing-and-starting)
- [Bahasa](#language)
- [Menyambung ke TikTok](#connecting-to-tiktok)
- [Makluman pada PC](#alerts-on-the-pc)
- [Makluman pada telefon anda](#alerts-on-your-phone)
- [Apl telefon](#the-phone-app)
- [Perakaman](#recording)
- [Menonton dan main semula](#watching-and-replay)
- [Orang, senarai dan angka](#people-lists-and-numbers)
- [Storan](#storage)
- [Mengemas kini](#updating)
- [Pada Mac](#on-a-mac)
- [Tetapkan semula tetapan](#reset-the-settings)
- [Laporkan masalah](#report-a-problem)

## Memasang dan memulakan

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Kotak biru: **Windows protected your PC** | Pemasang tidak ditandatangani dengan sijil berbayar, jadi Windows memberi amaran tentangnya seperti mana-mana program baharu daripada pembangun kecil | Klik **More info**, kemudian **Run anyway**. Anda boleh menyemak fail dahulu: lihat "Check your download" pada [halaman muat turun](https://tthostkit.github.io/download.html). |
| Baris PowerShell memuat turun segala-galanya, kemudian tiada apa disediakan | Salinan lama baris pemasangan tidak dapat menjalankan penyediaannya pada PC dengan dasar skrip lalai Windows | Jalankan baris yang sama sekali lagi: ia kini memulakan penyediaan dengan cara yang dibenarkan oleh dasar itu, dan menyatakan dengan jelas jika sesuatu langkah gagal. |
| Pemasangan seolah-olah tersekat selama beberapa minit | Pemasangan pertama memuat turun bahagian yang aplikasi gunakan untuk berjalan | Biarkan. Ia memerlukan internet dan biasanya mengambil masa beberapa minit. |
| Aplikasi tidak mahu bermula | Failnya atau pakejnya rosak | Jalankan pemasang sekali lagi; ia membaiki aplikasi dan mengekalkan data dan tetapan anda. Kemudian lihat `Logs\tthostkit.log`. |
| Ikon Desktop tidak berbuat apa-apa, atau ada dua | Desktop anda dikongsi antara PC melalui OneDrive, dan ikon dibuat pada PC lain | Gunakan ikon bernama **TT HostKit (this PC's name)**, atau entri menu Start. Dari versi 2.0.6 pemasang memberi setiap PC ikonnya sendiri. |
| Aplikasi dibuka tetapi tiada akaun atau data | Ia membaca folder data yang lain | Settings → Storage → **Data folder**: kosong bermaksud lalai. Halakan semula ke folder yang mengandungi data anda dan mulakan semula. |
| Halaman yang saya gunakan hilang daripada menu | Ia disembunyikan dengan **Show these areas** | Settings → Essentials → **Show these areas**: hidupkannya semula. Tiada apa dipadam. |
| Logs tiada dalam menu | Ia berpindah ke About | About → **Open logs**, atau Ctrl+Shift+G. |
| Ctrl+nombor membuka halaman yang berbeza daripada sebelum ini | Nombor mengikut menu, yang kini bertambah dengan Recordings | Ctrl+1 hingga Ctrl+9 ialah Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 ialah About. |
| Tetingkap ditutup tetapi aplikasi masih berjalan | Itu ialah tetapan **Close button hides to tray** | Klik kanan ikon dulang sistem → **Quit**, atau matikan tetapan itu dalam Settings → General. |

## Bahasa

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Aplikasi dalam bahasa yang tidak dapat saya baca | Bahasa dipilih secara tersilap, atau aplikasi mengambil bahasa PC | Klik kanan ikon dulang sistem → entri dengan glob yang berakhir dengan "· Language" → **English**, yang pertama dalam senarai. Atau buka Settings → General: butang bertanda **English** di sebelah tetapan pertama sentiasa ditulis dalam bahasa Inggeris. Aplikasi berubah serta-merta. |
| Huruf dipaparkan sebagai kotak kosong | PC tiada fon untuk tulisan itu. Windows 11 mempunyai satu untuk setiap bahasa aplikasi; Windows yang lebih lama mungkin tidak | Kembali ke English seperti dalam baris di atas. Menambah bahasa dalam Windows Settings → Time & language mungkin memasang fonnya; kemudian pilihnya semula. Sila [laporkannya](#report-a-problem) dengan bahasa dan versi Windows anda. |
| Sebahagian teks masih dalam bahasa Inggeris | Sembang, nama dan nama hadiah dipaparkan seperti yang dihantar TikTok; beberapa butang sistem (Yes, No, Cancel) dan kata kunci yang ditaip kekal dalam bahasa Inggeris; bantuan dan laman web hanya dalam bahasa Inggeris | Dijangka. Satu ayat penuh aplikasi yang dibiarkan dalam bahasa Inggeris ialah terjemahan yang tiada: [laporkannya](#report-a-problem). Lihat [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Terjemahan salah atau kedengaran janggal | Terjemahan dibuat oleh mesin dan belum dibaca oleh penutur asli | [Laporkannya](#report-a-problem), atau betulkan sendiri: lihat [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Tetingkap kekal dalam bahasa lama selepas saya mengubahnya | Tetingkap yang dibuka sendiri (main semula, co-pilot, pemapar live) mengekalkan teksnya | Tutup tetingkap itu dan buka semula. |
| Makluman lama dalam Activity dalam bahasa lain | Makluman disimpan dalam bahasa ia dibuat | Dijangka. Makluman baharu menggunakan bahasa baharu. |
| Apl telefon dalam bahasa yang berbeza daripada PC | Bahasa dipilih pada telefon itu | Pada telefon: More → Language → **Same as the PC**. |
| Tetapan mengabaikan perkataan yang saya taip | Apabila tetapan menyenaraikan kata kunci untuk ditaip, ia hanya memahami perkataan bahasa Inggeris yang ditunjukkan | Taip perkataan bahasa Inggeris yang ditunjukkan dalam bantuan satu baris tetapan itu. |

## Menyambung ke TikTok

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Bar sisi menyatakan **Offline - TikTok unreachable** | VPN dimatikan, atau TikTok disekat pada rangkaian anda | Sambungkan VPN, atau tetapkan proksi dalam Settings → Network. Semakan disambung semula sendiri. |
| Akaun menunjukkan **Issue** | Nama pengguna salah, akaun dipadam atau diharamkan, atau sekatan sementara | Buka akaun untuk membaca isu terakhir, kemudian tekan **Check now**. Jika nama pengguna berubah, tambah akaun semula di bawah nama barunya. |
| Setiap akaun gagal dalam semakan profil atau siarannya | TikTok mengubah laman webnya | About → **Update download tools**, kemudian mulakan semula. Jika berterusan, [laporkannya](#report-a-problem). |
| Bar sisi atau akaun menyatakan **TikTok is limiting checks** | TikTok menjawab tanpa data buat masa ini, biasanya selepas banyak permintaan daripada sambungan anda | Tiada apa untuk dilakukan: semakan itu berehat selama 15 minit, kemudian lebih lama, dan disambung semula sendiri. Rehat diingati jika anda memulakan semula aplikasi, jadi memulakan semula tidak memendekkannya. Live, sembang dan rakaman biasanya terus berfungsi. Jika ia terus berlaku, naikkan selang dalam Settings → Monitoring. |
| Terlalu banyak permintaan, atau halaman semakan bot | Selang terlalu pendek untuk bilangan akaun | Naikkan selang dalam Settings → Monitoring. |
| **Add account** menyatakan "Not a username" | Hanya @username dan pautan tiktok.com/@name diterima | Tampal nama pengguna (huruf, digit, _ dan ., 2 hingga 24 aksara) atau pautan profil. Pautan ke satu video atau pautan kongsi tidak boleh. |
| Akaun menyatakan ia **is private now** | Pemiliknya menjadikannya peribadi | Tiada apa boleh dibaca semasa ia peribadi. Aplikasi terus menyemak senyap-senyap dan menyambung semula jika ia menjadi awam semula. |

## Makluman pada PC

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Tiada pop timbul langsung | Do Not Disturb atau Focus Windows dihidupkan, atau pop timbul dimatikan untuk aplikasi ini | Windows Settings → System → Notifications → **TT HostKit**: On. Dalam aplikasi, semak Settings → Notifications dan bahawa **Quiet** di bahagian bawah bar sisi tidak dihidupkan. |
| Tiada pop timbul untuk satu akaun | Makluman dimatikan untuk akaun itu | Buka akaun → tetapannya → **Alerts on**. |
| Pop timbul sampai tetapi tiada bunyi | **Toast sound** dimatikan, atau bunyi ditetapkan kepada tiada | Settings → Notifications → **Toast sound** dan **Which sound**. |
| Fail bunyi saya sendiri tidak dimainkan | Fail dialihkan atau bukan .wav | Pilihnya semula dalam Settings → Notifications → **My own sound file**. Fail yang hilang kembali kepada bunyi Windows. |
| Tiada apa sampai pada waktu malam | Quiet hours | Settings → Notifications → **Quiet**. |
| Makluman suara tidak menyebut apa-apa | Co-pilot ditutup, makluman suara dimatikan atau dibisukan, atau PC tiada suara dipasang | Makluman suara hanya berfungsi semasa co-pilot dibuka untuk live itu. Klik butang pembesar suara dalam co-pilot. Jika tiada suara dipasang, pilih bunyi, atau tambah suara dalam tetapan pertuturan Windows. |
| Tiada apa sampai dalam Discord atau Telegram | Saluran dimatikan, pautan atau token salah, atau makluman itu tidak ditandakan | Settings → Notifications → **Alerts for a team** → **Send a test message**. Kemudian tandakan makluman dalam lajur Discord atau Telegram jadual Events, di bawah Advanced. Do not disturb, quiet hours dan "Alerts on" sesebuah akaun turut menahan ini. |

## Makluman pada telefon anda

Panduan penuh, dengan penyediaan, ialah [TT HostKit pada telefon anda](phone.md#part-1-phone-alerts).

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Ujian tidak pernah sampai | Telefon tidak melanggan saluran ini | Settings → Notifications: imbas kod sekali lagi dalam aplikasi ntfy, hidupkan **ntfy push to phone**, tekan **Send test to phone**. |
| Ujian sampai, makluman sebenar tidak | Suis telefon bagi peristiwa itu dimatikan | Settings → Notifications: hidupkan lajur telefon untuk peristiwa yang anda mahu. |
| Makluman sampai lewat pada Android | Telefon menidurkan ntfy untuk menjimatkan bateri | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Makluman berhenti selepas **New topic** | Telefon masih mendengar saluran lama | Imbas kod yang baharu. |

## Apl telefon

Panduan penuh, dengan pemasangan, ialah [TT HostKit pada telefon anda](phone.md#part-2-the-phone-app).

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Halaman tidak pernah dimuatkan pada telefon | Rangkaian berbeza, firewall, atau VPN | Wi-Fi yang sama dengan PC (bukan data mudah alih, bukan rangkaian tetamu). Benarkan **Python** pada rangkaian **Private** dalam Windows Firewall. Jika PC menggunakan VPN, hidupkan "allow local network access"nya. |
| **Pair this phone** muncul | Telefon ini tiada kunci, atau kunci diubah | Imbas kod dalam Settings → Phone app. |
| Ia berfungsi semalam, tidak hari ini | PC tidur, aplikasi ditutup, atau alamat PC berubah | Bangunkan PC, buka aplikasi, imbas kod sekali lagi. |
| Settings menyatakan ia **could not start on this port** | Program lain menggunakan port itu | Settings → Phone app → **Port**: cuba 8788. |
| Pembantu melihat **View only** dan tiada butang | Mereka ditambah dengan akses lihat sahaja | Settings → Phone app → People who can connect → **Full access** di sebelah nama mereka. |
| Nota tentang penonton tidak dipaparkan pada telefon | Ia kekal pada PC sehingga anda berkongsinya | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Semua yang dipasangkan kemudian boleh membacanya. |
| **Send to phone** menyatakan "Not ready to send" | Apl telefon dimatikan atau tidak berjalan | Settings → Phone app: hidupkannya dan pasangkan telefon sekali. |
| Rakaman tidak dimainkan pada telefon | Ia bukan MP4, atau telefon tidak dapat menyahkodnya | Settings → Live → **Recording format** → MP4 untuk rakaman akan datang. Mainkan yang ini pada PC. |

## Perakaman

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Perakaman tidak bermula | ffmpeg tiada | Jalankan `winget install Gyan.FFmpeg` dalam PowerShell, atau tetapkan lokasinya dalam Settings → Live. Pada Mac: `brew install ffmpeg`. |
| Perakaman tidak bermula dalam salinan Microsoft Store | Salinan Store tidak pernah memasang ffmpeg sendiri | Jalankan `winget install Gyan.FFmpeg` sekali dalam PowerShell, kemudian mulakan aplikasi semula. |
| Live tidak dirakam sendiri | Auto-record dimatikan | Settings → Live → **Auto-record lives**, atau hidupkannya untuk satu akaun dalam tetapan akaun itu. Recordings → **Status and missed lives** menyatakan akaun mana yang dirakam dan sebab yang lain tidak. |
| Saya tidak tahu sama ada sesebuah live dirakam | Aplikasi menyimpan senarai | Recordings → **Status and missed lives** menyenaraikan setiap live yang tidak dirakam atau hanya sebahagian, dengan sebabnya, dan masa aplikasi tidak dapat menyemak. |
| "May have been missed" disenaraikan, tetapi tiada sesiapa live | Aplikasi hanya tahu ia tidak dapat menyemak selama dua puluh minit atau lebih | Tiada apa untuk dilakukan. Ia memberitahu anda bila aplikasi tidak memantau, bukan bahawa live berlaku. |
| Rakaman berhenti selepas beberapa jam | Panjang rakaman maksimum dicapai | Settings → Live → **Maximum recording length**. Ia boleh ditetapkan bagi setiap akaun. |
| Rakaman lama hilang | **Recordings to keep per account** ditetapkan, atau peraturan pembersihan membuangnya | Settings → Live: 0 menyimpan semuanya. About → Manage data menunjukkan peraturan pembersihan. Tandakan rakaman **Keep for ever** pada halaman Recordings dan tiada apa membuangnya. |
| **Clip with captions…** tiada, atau menyatakan ffmpeg tidak boleh melakukannya | Live itu tiada rakaman, atau ffmpeg ini tiada penapis sari kata | Klip memerlukan rakaman bagi bahagian itu. Pasang ffmpeg penuh: `winget install Gyan.FFmpeg`. |
| Rakaman sangat besar | Ia disimpan tepat seperti yang TikTok hantar | Settings → Live → **Make recordings smaller**. Aplikasi mengecilkan setiap satu selepas live. |
| Live tidak dirakam dan Logs menunjukkan ralat daripada versi lama | Salinan yang dipasang sudah ketinggalan | About → kemas kini, atau jalankan pemasang terbaharu. |

## Menonton dan main semula

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Pemapar menunjukkan **Can't play this stream** | Alamat strim tamat tempoh, atau live sudah tamat | Tutup pemapar dan buka semula. |
| Main semula ada sembang tetapi tiada video | Live itu, atau bahagian itu, tidak dirakam | Hidupkan auto-record untuk menyimpan video pada masa depan. Sembang, hadiah dan angka disimpan untuk setiap live yang disertai aplikasi (Settings → Live → **Auto-connect to live chat**). |
| Tetamu dipaparkan sebagai **Guest #123456** | TikTok memberi tetamu sebagai nombor sahaja | Nama diisi sebaik sahaja mereka bersembang, menyukai atau meraih kedudukan, dan seterusnya dalam setiap live. |
| Bar battle menunjukkan **Host 1234**, bukan nama | Aplikasi menyertai di tengah battle; TikTok menamakan hos apabila battle bermula | Nama muncul apabila battle seterusnya bermula dan diingati untuk live itu. |
| Tiada skor battle atau permainan dalam main semula live lama | Skor tidak disimpan sebelum versi 1.4.0 (battle) dan 1.5.0 (mata berbilang tetamu) | Live yang disimpan sejak itu mempunyainya. |
| Tetingkap berkelip kali pertama Browse dibuka | Versi lama | Kemas kini: ini dibaiki dalam 2.0.3. |

## Orang, senarai dan angka

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Senarai pengikut lebih pendek daripada bilangan pada profil | TikTok hanya memberi sebahagian senarai yang besar, kira-kira 10,000 orang | Dijangka. Aplikasi menyimpan semua orang yang telah diberikan kepadanya dan tidak menandakan sesiapa sebagai sudah pergi kecuali hampir seluruh senarai kembali. |
| Senarai berhenti pada 100 baris | Senarai panjang dimuatkan 100 pada satu masa | Tekan **Show more** di bawah senarai. |
| Angka wang kelihatan salah | Nilai satu diamond ialah anggaran yang boleh anda tetapkan | Settings → Insights & clips → **Value of one diamond** dan **Currency symbol**. Setiap akaun boleh mempunyai miliknya sendiri. |
| Paparan analitik menyatakan tiada apa untuk ditunjukkan | Tiada live dalam tempoh yang dipilih | Pilih tempoh yang lebih panjang di bahagian atas Analytics. |
| Butang atau tab Analytics tiada | Tetingkap sempit | Ia berada di bawah **More**, **More views** atau **More lenses** di hujung setiap baris. |
| Fail TikTok Studio mengimport angka yang salah | Aplikasi tersilap meneka lajur; nama lajur TikTok berbeza-beza | **Remove imported numbers…**, import semula, dan tetapkan setiap lajur sendiri dalam pratonton. |
| Panel dihimpit menjadi jalur nipis | Pembahagi lama yang disimpan | Seret jurang antara panel. Dari 2.2.0 panel yang dihimpit tidak lagi diingati. |

## Storan

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Cakera semakin penuh | Rakaman bertambah | About → **Manage data**: buang rakaman yang lebih lama daripada beberapa hari, atau hadkan jumlah saiznya. Lihat juga **Make recordings smaller** dan **Recordings to keep per account**. |
| Saya membuang akaun tetapi failnya kekal | Kotak **Also remove its library** dibiarkan tidak ditandakan semasa ia dibuang | Fail berada dalam folder data di bawah Recordings, Downloads dan ChatLogs, dalam folder dengan nama akaun itu. Padam folder itu, atau tambah akaun semula dan buang dengan kotak ditandakan. |
| Mesej menyatakan **database was restored from a backup** | Fail yang menyimpan senarai (akaun, live, aktiviti) rosak, contohnya akibat kuasa terputus atau cakera penuh | Tiada apa untuk dilakukan. Salinan harian terbaharu diletakkan sebagai gantinya dan fail yang rosak disimpan di sebelahnya. Rakaman dan fail sembang adalah berasingan dan tidak terjejas; apa-apa yang disenaraikan selepas salinan hari itu tiada dalam senarai. |
| Saya mahu salinan pangkalan data yang lebih lama | Aplikasi menyimpan satu sehari selama seminggu | Tutup aplikasi. Dalam folder data, `Backups` mengandungi satu fail untuk setiap hari, dengan tarikh dalam namanya (`tthostkit-<date>.sqlite3`; salinan yang dibuat sebelum versi 2.2 bermula dengan nama lama dan berfungsi sama). Salin yang anda mahu ke atas `tthostkit.sqlite3` dalam folder data, kemudian mulakan aplikasi. |
| `Backups` mengandungi sepasang fail berakhir `-wal` dan `-shm` yang tidak saya buat | Salinan aplikasi lain, yang dimulakan semasa ia melihat folder data kosong, meninggalkan fail sampingannya di sebelah pangkalan data anda | Tiada apa untuk dilakukan. Dari versi 2.2.1 aplikasi memindahkan fail sampingan sedemikian ke dalam `Backups` dan membuka pangkalan data anda tanpanya, kerana membuka kedua-duanya bersama boleh mengosongkannya. Tiada apa dipadam, dan fail sampingan pangkalan data anda sendiri dibiarkan. |
| Pangkalan data dipanggil `tthostkit.sqlite3` dan log `tthostkit.log`, bukan nama lama | Versi 2.2 menamakannya semula | Aplikasi menamakan semula fail lama pada permulaan pertamanya selepas kemas kini. Jika fail sedang digunakan ketika itu, ia mencuba lagi pada permulaan seterusnya; tiada apa hilang sementara itu. |
| Saya mahu segala-galanya pada pemacu lain | Folder data boleh dialihkan | Tutup aplikasi, alihkan folder, kemudian tetapkan Settings → Storage → **Data folder** kepada tempat barunya. |
| Saya mahu segala-galanya pada PC lain | Ada alat untuknya | Settings → Storage → **Move to another PC**. Ia menyalin sekali dan menggantikan senarai pada PC lain; ia tidak menggabungkan. |
| Selepas mengimport fail daripada PC lain, senarai lama hilang | Mengimport menggantikan akaun, live, siaran, aktiviti dan orang | Pangkalan data sebelumnya berada dalam `Backups` folder data, dengan "replaced" dalam namanya. Tutup aplikasi dan salin ke atas `tthostkit.sqlite3` untuk kembali. Rakaman dan fail sembang tidak disentuh. |

## Mengemas kini

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Butang kemas kini gagal | Muat turun terganggu atau tidak sepadan dengan checksumnya, atau satu pakej tidak dapat dipasang | Tiada apa hilang: kemas kini yang gagal meletakkan semula versi lama. Cuba lagi, atau jalankan pemasang terbaharu. |
| "This release is not signed with the project's key; nothing was installed" | Aplikasi menyemak tandatangan setiap kemas kini dan yang ini tiada, atau yang salah | Tiada apa dipasang dan tiada apa hilang. Cuba lagi kemudian. Jika ia kekal, jangan pasang keluaran itu dengan tangan: [laporkannya](#report-a-problem). |
| Aplikasi kembali ke versi lama selepas mengemas kini | Versi baharu tidak dapat bermula pada PC ini, jadi aplikasi membatalkan kemas kini | Ia tidak akan memasang versi itu lagi sendiri selama seminggu. Lihat Logs untuk sebabnya dan [laporkannya](#report-a-problem); **Install and restart** pada halaman About mencuba lagi apabila anda memilihnya. |
| Aplikasi masih menunjukkan versi lama | Ia belum dimulakan semula | Klik kanan ikon dulang sistem → **Quit**, kemudian buka aplikasi semula. |

## Pada Mac

Versi Mac ialah beta yang belum dicuba pada Mac sebenar. Lihat [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| "No Mac download for this chip yet" | Keluaran itu tiada fail Mac | Gunakan keluaran terbaharu; fail Mac disertakan dari 2.0.6. |
| Aplikasi tidak dibuka pada Mac Apple-silicon | Binaan ini untuk Intel dan memerlukan Rosetta | Dalam Terminal: `softwareupdate --install-rosetta` |
| Perakaman tidak bermula | ffmpeg tidak dipasang | Dalam Terminal: `brew install ffmpeg` (Homebrew ada di brew.sh). |
| Merakam aplikasi gagal, atau gambar hitam | Mac belum dibenarkan merakam skrin | System Settings → Privacy & Security → Screen Recording → benarkan TT HostKit, kemudian mulakan semula. |
| .dmg yang dimuat turun disekat | Ia tidak ditandatangani | Pasang dengan baris Terminal sebaliknya. |
| Aplikasi tertutup sendiri semasa keluar daripada mod pembentangan | Dibaiki dalam 2.2.3 | Kemas kini kepada versi terbaharu. Ini hanya dilihat dalam semakan Mac automatik. |

## Tetapkan semula tetapan

Tutup aplikasi, namakan semula `%APPDATA%\TTHostKit\settings.json` (pada Mac: `~/Library/Application Support/TTHostKit/settings.json`), dan mulakan aplikasi semula. Akaun, rakaman dan sejarah anda tidak berada dalam fail itu dan tidak disentuh.

## Laporkan masalah

[Buka isu](https://github.com/tthostkit/tthostkit/issues/new/choose) dan sertakan:

1. versi aplikasi, daripada **About**;
2. Windows atau Mac, dan versinya;
3. apa yang anda lakukan, apa yang anda jangka, dan apa yang berlaku sebaliknya;
4. 50 baris terakhir `Logs\tthostkit.log`. Buang mana-mana nama pengguna yang anda tidak mahu awam.
