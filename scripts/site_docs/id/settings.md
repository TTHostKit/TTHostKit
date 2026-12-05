# Referensi pengaturan

Setiap pengaturan ada di halaman **Settings** dan tersimpan saat Anda mengubahnya. Halaman ini dibuat dari `tthostkit/settings_schema.py`.

Pengaturan **per akun** bisa ditimpa untuk satu akun di **Accounts → Overrides**. **Restart** berarti perubahan berlaku setelah aplikasi dimulai ulang.

## General

| Setting | Default | Notes |
|---|---|---|
| Language | auto | Bahasa aplikasi. Tombol English di sebelahnya selalu mengembalikan ke bahasa Inggris. |
| Theme | Dark | Warna gelap atau terang. 'Follow Windows' mengikuti pengaturan Windows Anda. |
| Sidebar | Pinned open | Pinned membuat menu tetap terbuka. Auto-hide mengecilkannya menjadi ikon dan membukanya saat Anda mengarahkan penunjuk ke sana. |
| Sidebar side | Follow the language | Menempatkan menu di kiri atau kanan. 'Follow the language' menaruhnya di kanan untuk bahasa Arab dan Urdu, dan di kiri untuk bahasa lain. |
| Back and Forward bar | Aktif | Menampilkan dari mana Anda datang, dengan Back dan Forward di kanan atas. Alt+Left, Alt+Right, dan tombol samping mouse juga berfungsi. |
| Start with Windows | Aktif | Membuka TT HostKit otomatis saat Anda masuk ke Windows, sehingga Anda tidak pernah melewatkan live. |
| Start minimised to tray | Aktif | Saat mulai bersama Windows, aplikasi menunggu diam-diam di baki sistem dan tidak membuka jendela. |
| Close button hides to tray | Nonaktif | Aktif: X menyembunyikan jendela ke ikon baki dan tetap memantau. Nonaktif: X menutup aplikasi sepenuhnya. |
| Ask before quitting | Nonaktif | Menanyakan 'Are you sure?' sebelum keluar, agar Anda tidak berhenti memantau secara tidak sengaja. |
| Log level | Info | Seberapa rinci isi halaman Logs. Biarkan Info kecuali Anda sedang melaporkan masalah. |
| Browse | Aktif | Menampilkan Browse di menu. Matikan jika Anda tidak pernah melihat TikTok di dalam aplikasi; tidak ada yang dihapus. |
| Analytics | Aktif | Menampilkan Analytics di menu. Matikan jika Anda hanya merekam live; tidak ada yang dihapus. |
| Search | Aktif | Menampilkan Search di menu. Matikan jika Anda tidak pernah mencari chat dan orang; tidak ada yang dihapus. |
| Activity | Aktif | Menampilkan Activity di menu. Matikan jika Anda tidak membaca daftar kejadian; kejadiannya tetap disimpan. |
| Recordings | Aktif | Menampilkan Recordings di menu. Matikan jika Anda tidak merekam live; file yang sudah tersimpan tetap ada. |
| Live co-pilot | Aktif | Menampilkan tombol Co-pilot di Analytics dan di penampil live. Matikan jika Anda tidak pernah live sendiri; tidak ada yang dihapus. |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | Seberapa sering profil tiap orang diperiksa untuk pengikut baru serta perubahan nama, bio, dan foto. _(per akun)_ |
| Posts check interval | 1200 s | Seberapa sering mencari video dan postingan foto baru. _(per akun)_ |
| Stories check interval | 1800 s | Seberapa sering mencari story baru. Story hilang setelah 24 jam, jadi setiap 30 menit sudah cukup. _(per akun)_ |
| Follower / following list interval | 86400 s | Seberapa sering daftar pengikut dan daftar yang diikuti dibaca ulang. Daftar ini besar, jadi sekali sehari sudah wajar. _(per akun)_ |
| Live check interval | 60 s | Seberapa sering memeriksa apakah seseorang sudah live. Lebih pendek berarti peringatan lebih cepat tetapi lalu lintas lebih banyak. _(per akun)_ |
| Check more often near usual live times | Aktif | Di sekitar jam biasanya sebuah akun live, pemeriksaan berjalan dua kali lebih sering (tidak pernah di bawah 30 detik). _(per akun)_ |
| Jitter | 20 % | Menambahkan sedikit keacakan pada waktu tiap pemeriksaan agar aplikasi tidak terlihat seperti robot. |
| Stagger between accounts | 8 s | Menyebar pemeriksaan pertama saat aplikasi mulai, alih-alih memeriksa semua akun sekaligus. |
| Concurrent requests | 3 | Berapa banyak pemeriksaan yang boleh berjalan bersamaan. Lebih rendah berarti lebih ringan bagi koneksi Anda. |
| Request timeout | 30 s | Berapa lama menunggu jawaban TikTok sebelum menyerah pada pemeriksaan itu. |
| Backoff base | 60 s | Setelah pemeriksaan gagal, tunggu selama ini sebelum mencoba lagi. Waktu tunggu berlipat ganda setiap kali gagal. |
| Backoff ceiling | 600 s | Waktu tunggu terlama antar percobaan ulang saat sesuatu terus gagal. |
| Alert after consecutive failures | 5 | Memberi tahu Anda saat sebuah akun gagal diperiksa sebanyak ini berturut-turut. |
| Follower milestone step | 1000 | Memberi peringatan saat pengikut melewati angka bulat, misalnya setiap 1.000. Isi 0 untuk mematikannya. _(per akun)_ |
| Minimum gap between history points | 600 s | Seberapa sering satu titik disimpan ke grafik pengikut saat tidak ada perubahan. Perubahan selalu disimpan. |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | Aktif | Saat seseorang live, ikut masuk ke chat secara diam-diam (tanpa login) untuk mencatat komentar, hadiah, dan tamu. _(per akun)_ |
| Auto-open live viewer | Nonaktif | Membuka jendela penampil live secara otomatis begitu seseorang live. _(per akun)_ |
| Auto-record lives | Nonaktif | Merekam setiap live ke file video di PC Anda secara otomatis. _(per akun)_ |
| Viewer starts muted | Aktif | Penampil live terbuka tanpa suara. Klik ikon speaker untuk menyalakan suara. |
| Viewer volume | 60 % | Volume awal penampil live. |
| Stream quality | Best available | Kualitas video untuk menonton dan merekam. Yang lebih rendah memakai lebih sedikit internet dan ruang disk. |
| Save chat logs | Aktif | Menyimpan salinan chat, hadiah, dan tamu tiap live agar bisa dibaca nanti. _(per akun)_ |
| Log viewer joins | Nonaktif | Juga mencatat semua orang yang masuk ke live. Berguna untuk mengenali orang, tetapi membuat log jauh lebih besar. |
| Chat lines kept in viewer | 2000 | Berapa banyak pesan chat yang dipertahankan penampil di layar. Yang lebih lama bergulir hilang. |
| Reconnect attempts | 5 | Jika koneksi live terputus saat mereka masih live, coba sambungkan kembali sebanyak ini. |
| End-of-live grace | 90 s | Setelah koneksi terputus, tunggu selama ini sebelum memutuskan bahwa live benar-benar berakhir. |
| Chat keywords to alert on | auto | Kata atau nama yang dipantau di chat live, dipisahkan koma. Anda mendapat peringatan saat salah satunya diucapkan. _(per akun)_ |
| Keyword alert cooldown | 120 s | Setelah peringatan kata kunci, diam tentang kata yang sama di live yang sama selama ini. |
| ffmpeg | auto | Alat gratis yang merekam live. Biarkan kosong dan aplikasi akan menemukannya sendiri. |
| Recordings to keep per account | 0 recordings | Hanya rekaman terbaru dari tiap akun yang disimpan; yang lebih lama masuk ke Recycle Bin. 0 menyimpan semuanya. _(per akun)_ |
| Make recordings smaller | Off: keep as recorded | Setelah live berakhir, rekaman di-encode ulang agar memakai ruang lebih sedikit. Memakai prosesor PC untuk beberapa saat. _(per akun)_ |
| Custom: quality number | 29 | Untuk Custom. 18 hampir sama dengan hasil rekaman, 40 sangat kecil dan buram. 26 sampai 32 cocok untuk kebanyakan live. _(per akun)_ |
| Custom: picture size | Keep the size | Untuk Custom. Mengecilkan gambarnya sendiri, yang paling menghemat ruang. _(per akun)_ |
| Encode with | H.265: smallest | H.265 menghasilkan file terkecil. H.264 lebih besar tetapi bisa diputar di apa saja, termasuk ponsel lama dan editor. |
| Recording format | MP4 (remux after) | Jenis file rekaman. MP4 bisa diputar di mana saja. TS adalah file mentah dan paling aman jika PC mogok. |
| Maximum recording length | 6.0 h | Menghentikan rekaman setelah selama ini, agar live yang terlupa tidak memenuhi disk Anda. _(per akun)_ |
| Stop recording below free space | 5.0 GB | Menghentikan rekaman jika disk Anda hampir penuh sampai batas ini. |
| Warn when free space is below | 10.0 GB | Status rekaman memberi peringatan saat drive rekaman punya ruang kosong kurang dari ini, sebelum rekaman harus berhenti. |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | Aktif | Menunjukkan di layar siapa yang bergabung dengan host dalam live multi-tamu. _(per akun)_ |
| Alert on every guest | Nonaktif | Peringatan untuk setiap tamu. Nonaktif: peringatan hanya saat orang yang Anda pantau bergabung sebagai tamu. |
| Resolve guest names | Aktif | Memberi nama pada tamu dengan mencocokkannya dengan orang yang terlihat di chat atau di live sebelumnya. |
| Audience spotting | Aktif | Memantau chat live untuk orang yang Anda pedulikan dan memberi tahu Anda saat mereka muncul. |
| Spot watched accounts in audiences | Aktif | Juga mengenali akun di daftar Accounts Anda saat mereka muncul di live orang lain. |
| Extra people to spot | auto | @username lain yang dicari di live, dipisahkan koma. Anda tidak perlu memantau mereka. |
| Spot alert cooldown per person/room | 1800 s | Setelah mengenali seseorang, tunggu selama ini sebelum memberi peringatan tentang mereka di live yang sama lagi. |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | Aktif | Menyimpan salinan siapa yang mengikuti tiap akun dan siapa yang mereka ikuti, agar Anda bisa mencari dan melihat perubahan. _(per akun)_ |
| Cache followers | Aktif | Sertakan daftar orang yang mengikuti mereka. _(per akun)_ |
| Cache following | Aktif | Sertakan daftar orang yang mereka ikuti. _(per akun)_ |
| Most people kept per list | 20000 | Berhenti membaca daftar setelah sebanyak ini orang. Daftar yang sangat besar memakan waktu lama dan banyak permintaan. _(per akun)_ |
| Pause between pages | 1.5 s | Jeda singkat di antara tiap halaman daftar, agar TikTok tidak dibanjiri terlalu cepat. |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Kira-kira penghasilan satu diamond hadiah, dipakai untuk perkiraan pendapatan. Pembayaran sebenarnya bisa berbeda. _(per akun)_ |
| Currency symbol | $ | Simbol uang yang ditampilkan di samping perkiraan pendapatan. _(per akun)_ |
| Clip lead-in | 15 s | Berapa banyak video yang disimpan sebelum sebuah sorotan saat Anda membuat klip. |
| Clip lead-out | 20 s | Berapa banyak video yang disimpan setelah sebuah sorotan saat Anda membuat klip. |
| Clip export | Instant, lossless | Instant cepat dan menjaga kualitas penuh tetapi bisa mulai sekitar satu detik lebih awal. Frame-accurate tepat tetapi lebih lambat. |
| Chat subtitle display time | 4.0 s | Berapa lama tiap pesan chat tampil di layar pada subtitle chat yang diekspor. |
| Gone quiet after | 3 lives | Pendukung teratas ditandai 'gone quiet' setelah melewatkan sebanyak ini live Anda berturut-turut. |
| Follower attribution window | 172800 s | Pengikut baru atau yang hilang dikreditkan ke live atau postingan terakhir dalam rentang waktu ini sebelumnya. |
| Highlight reel length | 60 s | Kira-kira berapa lama highlight reel otomatis sebaiknya berdurasi. |
| Captions on reel moments | Aktif | Menampilkan keterangan singkat pada tiap momen di reel, seperti 'Gift burst'. |
| Vertical reel (9:16) | Aktif | Membuat reel tegak (9:16) untuk TikTok, Reels, dan Shorts. Nonaktif mempertahankan bentuk rekaman. |

## Goals & reports

| Setting | Default | Notes |
|---|---|---|
| Monthly diamond goal | 0 | Analytics menunjukkan laju Anda terhadap target ini. 0 = tanpa target. Tiap akun bisa punya target sendiri. _(per akun)_ |
| Monthly follower goal | 0 | Pengikut baru yang ingin diraih dalam sebulan. 0 = tanpa target. Tiap akun bisa punya target sendiri. _(per akun)_ |
| Make a monthly report | Aktif | Di awal tiap bulan, laporan satu halaman untuk bulan sebelumnya disimpan untuk setiap host yang live. |
| Tell me about unusual lives | Aktif | Setelah live: rekor, pemberi hadiah teratas yang kembali setelah jeda, atau live yang jauh di bawah biasanya. |
| Raise the live goal when it is reached | Nonaktif | Target co-pilot naik sebesar langkah di bawah setiap kali Anda mencapainya. _(per akun)_ |
| Raise it by | 25 % | Seberapa lebih tinggi target berikutnya. _(per akun)_ |
| Never raise it past | 0 | 0 = tanpa batas. _(per akun)_ |
| Show take-home money | Nonaktif | Menambahkan jumlah yang Anda terima setelah bagian platform dan biaya agensi Anda, di samping perkiraan nilai. _(per akun)_ |
| Platform's share | 0.0 % | Bagian dari nilai diamond yang diambil platform. 0 jika nilai diamond Anda sudah sama dengan yang Anda terima. _(per akun)_ |
| Agency's fee | 0.0 % | Diambil dari sisa setelah bagian platform. _(per akun)_ |
| Show the forecast | Aktif | Perkiraan diamond untuk jam yang Anda rencanakan, di Analytics → Overview. |
| Hours I plan to go live | 10.0 h | Perkiraan dibuat untuk sebanyak jam ini. _(per akun)_ |
| Base it on my last | 12 lives | Berapa banyak live terbaru yang dipakai perkiraan. |
| Ideal length: lives needed | 2 lives | Sebuah bagian live dinilai setelah setidaknya sebanyak ini live berlangsung selama itu. |
| Ideal length: tailing off means | 40 % | Lajunya dianggap menurun saat tetap di bawah bagian ini dari bagian terbaik Anda. |
| Hosts side by side: measures | auto | Biarkan kosong untuk semua. Pilih dari: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | @username host lain yang dipantau aplikasi ini. Kosong = host terpantau yang paling banyak berbagi penonton dengan Anda. _(per akun)_ |
| Posts: a live counts as following if within | 24 h | Jam antara sebuah postingan dan awal live berikutnya. |
| Posts: compare with my last | 10 lives | Biasanya Anda adalah laju tengah dari sebanyak ini live sebelumnya. |
| Posts: a gap needs at least | 2 posts | Jeda antara memposting dan live hanya disebut terbaik jika ada sebanyak ini postingan. |
| Posts: your usual needs at least | 5 posts | Sebuah postingan disebut di atas atau di bawah biasanya hanya jika setidaknya sebanyak ini postingan lain punya data pada usia yang sama. |
| Posts: a best day or hour needs at least | 3 posts | Sebuah hari atau jam hanya disebut waktu terbaik untuk memposting jika punya setidaknya sebanyak ini postingan. |
| Posts: taking off means | 3.0 times usual | Postingan terbaru dianggap melejit saat tayangannya mencapai sekian kali biasanya akun pada usia yang sama. Lebih rendah berarti peringatan lebih sering. _(per akun)_ |
| Best times: diamonds per viewer hour | Aktif | Menambahkan ukuran ini ke heatmap Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Disalin ke clipboard agar Anda kirim sendiri. Anda bisa memakai {name}, {username}, {host}, dan {days}. _(per akun)_ |

## Live helpers

| Setting | Default | Notes |
|---|---|---|
| Warn when the room is emptying | Aktif | Co-pilot memberi peringatan saat penonton atau chat turun cepat. |
| Warn at a fall of | 30 % | Seberapa besar penurunan penonton atau chat yang dihitung sebagai drop. |
| Measured over | 120 s | Rentang waktu yang dipakai untuk mengukur penurunan. |
| Then stay quiet for | 300 s | Agar satu penurunan tidak memberi peringatan berulang kali. |
| Watch | Viewers and chat | Apakah memantau jumlah penonton, laju chat, atau keduanya. |
| Tell me when a top supporter arrives | Aktif | Ditampilkan di co-pilot saat seseorang dari segmen di bawah bergabung ke live Anda. |
| Which supporters | Whale, Regular | Segmen dari Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Suara saat pendukung teratas tiba, diputar di PC ini. |
| Show the battle gap | Aktif | Di bawah bar battle: selisih, seberapa cepat tiap sisi mencetak skor, dan apa yang Anda butuhkan untuk menyamakan. |
| Highlight the last | 30 s | Detik-detik penutup battle disorot. |
| Scoring rate measured over | 30 s | Laju skor di bawah bar battle dirata-ratakan selama ini. |
| Hide repeated messages | Aktif | Pesan yang terlalu sering diulang tidak dimasukkan ke daftar co-pilot. |
| Repeated at least | 3 times | Berapa kali pesan yang sama harus muncul sebelum disembunyikan. |
| Within | 60 s | Pengulangan harus terjadi dalam rentang waktu ini. |
| My warn words | auto | Daftar Anda sendiri. Co-pilot menandai komentar yang mengandung salah satunya. Ini tidak mengatakan apa pun tentang aturan TikTok. |
| Moderator view | Nonaktif | Co-pilot tanpa angka uang, untuk orang yang membantu di ruangan. |
| Panels to show | alerts, questions, returning, first, goal | Salah satu dari: alerts, questions, returning, first, goal. |
| Digest after every live | Aktif | Momen teratas, penurunan terbesar, pemberi hadiah teratas baru, dan beberapa saran, disimpan saat live berakhir. |
| Top moments to list | 5 | Berapa banyak momen terbaik live yang dicantumkan digest. |
| Drop-offs to list | 3 | Berapa banyak penurunan penonton terbesar yang dicantumkan digest. |
| A drop-off is a fall of | 20 % | Penonton turun sebesar bagian ini dari satu menit ke menit berikutnya. |
| Top gifters to check for new faces | 5 | Digest menyebut siapa pun yang baru di antara sebanyak ini pemberi hadiah teratas. |
| Overlays for OBS | Nonaktif | Menyajikan lima halaman sumber browser hanya di PC ini: bar target, papan peringkat pengirim hadiah, hadiah terbaru, hasil polling, dan pemenang giveaway. _(restart)_ |
| Port | 8765 | Halamannya ada di http://127.0.0.1:<port>/ di PC ini. _(restart)_ |
| Leaderboard rows | 5 | Berapa banyak pengirim hadiah yang ditampilkan overlay papan peringkat. |
| Recent gifts shown | 6 | Berapa banyak hadiah terbaru yang ditampilkan overlay hadiah terbaru. |
| Gift-tier triggers | Nonaktif | Menulis satu baris ke Triggers/events.jsonl dan ke server overlay saat sebuah hadiah mencapai tingkat, untuk alat lain. |
| Tiers (diamonds) | 100, 1000, 5000 | Sebuah hadiah memicu tingkat tertinggi yang dicapainya. |
| Remind me before a planned live | 15 min | Peringatan selama ini sebelum sebuah slot di rencana mingguan Anda (co-pilot → Before you go live). 0 = tanpa pengingat. |
| Speak alerts during a live | Nonaktif | Selama co-pilot terbuka untuk sebuah live, PC mengucapkan kejadian yang dipilih di bawah. Tidak ada yang dikirim ke live itu sendiri. |
| Mute voice alerts for now | Nonaktif | Membisukan suara ucapan dan bunyi tanpa mengubah pilihan Anda. Tombol speaker di co-pilot melakukan hal yang sama. |
| A gift arrives | Say it | Yang terjadi saat hadiah dengan ukuran sama atau lebih dari yang di bawah tiba: pengirim dan nama hadiah diucapkan, atau suara pendek diputar. |
| Only gifts worth at least | 100 diamonds | Hadiah yang lebih kecil tetap senyap, agar rentetan mawar tidak menimpa suara Anda. |
| A top supporter arrives | Say it | Saat seseorang dari segmen pilihan Anda (Supporter arrives, di atas) bergabung: 'Maya is here', atau suara pendek. |
| A new follower | Nothing | Saat seseorang mengikuti selama live. Nonaktif secara bawaan: di live yang ramai itu terlalu banyak bicara. |
| A question in chat | Nothing | Saat komentar diakhiri tanda tanya, komentar itu dibacakan. Nonaktif secara bawaan. |
| Voice volume | 80 % | Seberapa keras suaranya. Bunyi memakai volume sistem Anda. |
| Voice speed | 0 | 0 adalah kecepatan normal suara. Lebih rendah lebih lambat, lebih tinggi lebih cepat. |
| Voice | auto | Nama suara yang terpasang. Kosong = bawaan sistem Anda. Pilih dari daftar di Voice alerts milik co-pilot. |
| Pause between lines | 1.5 s | Keheningan setelah tiap baris yang diucapkan, agar peringatan tidak pernah bertabrakan. |
| Lines that may wait | 5 | Saat lebih banyak baris dari ini menunggu, yang paling lama dibuang, agar badai hadiah tidak berbicara berlama-lama. |

## Live co-pilot

| Setting | Default | Notes |
|---|---|---|
| Goal | Diamonds | Apa yang dihitung bar kemajuan di jendela co-pilot selama live. |
| Goal target | 1000 | Angka yang ingin Anda capai dalam satu live. 0 menyembunyikan bar target. |
| Question stays open for | 180 s | Berapa lama pertanyaan yang belum dijawab tetap di co-pilot sebelum hilang. |
| Window opacity | 92 % | Seberapa tembus pandang jendela co-pilot, agar bisa Anda biarkan di atas aplikasi lain. |
| Text size | 13 px | Ukuran teks di jendela co-pilot. |
| Open when my account goes live | Nonaktif | Membuka co-pilot otomatis saat akun di bawah ini live. |
| My account | auto | @username Anda sendiri. Co-pilot memperlakukan akun ini sebagai host. |

## Weekly digest

| Setting | Default | Notes |
|---|---|---|
| Make a weekly digest | Aktif | Seminggu sekali, membuat ringkasan satu halaman tentang pertumbuhan, live terbaik, pendukung teratas, dan waktu terbaik. |
| Day | Monday | Hari apa digest mingguan dibuat. |
| Time | 09:00 | Jam berapa digest mingguan dibuat. |
| Send headline to phone | Aktif | Juga mengirim angka utama ke ponsel Anda, jika peringatan ponsel aktif. |
| Open the digest when it is ready | Nonaktif | Membuka halaman digest di browser Anda begitu selesai dibuat. |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | Aktif | Memantau video dan postingan foto baru. _(per akun)_ |
| Auto-download new posts | Aktif | Menyimpan setiap postingan baru ke PC Anda begitu muncul. _(per akun)_ |
| Download existing posts at first check | Nonaktif | Juga menyimpan postingan yang sudah ada saat Anda menambahkan akun. _(per akun)_ |
| Track stories | Aktif | Memantau story baru. _(per akun)_ |
| Auto-download stories | Aktif | Menyimpan story ke PC Anda sebelum hilang setelah 24 jam. _(per akun)_ |
| Posts examined per check | 30 | Berapa banyak postingan terbaru yang dilihat pada setiap pemeriksaan. 30 sudah cukup kecuali seseorang sering memposting. |
| yt-dlp format | bv*+ba/b | Lanjutan: kualitas video mana yang dipilih pengunduh. Biarkan apa adanya kecuali Anda tahu perlu mengubahnya. |
| gallery-dl fallback for photo posts | Aktif | Memakai alat unduh kedua untuk slideshow foto saat yang pertama tidak bisa. |
| Download timeout | 600 s | Menyerah pada satu unduhan jika memakan waktu lebih lama dari ini. |
| Download sub-folder | {handle} | Cara unduhan dipilah ke folder, misalnya satu folder per akun. |
| Latest posts shown for an account | 12 posts | Berapa banyak postingan yang ditampilkan Overview sebuah akun pada awalnya. More menambah jumlah yang sama lagi. Tiap akun bisa punya sendiri. _(per akun)_ |
| Track post performance | Aktif | Mencatat tayangan dan suka tiap postingan terbaru dari waktu ke waktu, agar Anda bisa melihat seberapa cepat tumbuh. _(per akun)_ |
| Sample views and likes every | 3600 s | Seberapa sering tayangan dan suka dicatat. Datanya dibaca saat pemeriksaan postingan yang normal. _(per akun)_ |
| Track each post for | 14 days | Postingan yang lebih lama dari ini tidak lagi dicuplik. |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Alerts on | Aktif | Nonaktif: tanpa pop-up dan tanpa peringatan ponsel. Tiap akun bisa dimatikan sendiri; aktivitasnya tetap dicatat. _(per akun)_ |
| Windows toasts | Aktif | Menampilkan notifikasi pop-up di PC ini. |
| Toast sound | Aktif | Memutar suara bersama tiap pop-up. |
| Which sound | Windows default | Suara yang diputar sebuah peringatan. Tiap akun bisa punya sendiri, jadi Anda tahu siapa tanpa melihat. _(per akun)_ |
| My own sound file | auto | File .wav yang diputar saat 'My own sound file' dipilih. Tiap akun bisa punya sendiri. _(per akun)_ |
| ntfy push to phone | Nonaktif | Mengirim peringatan ke ponsel Anda dengan aplikasi ntfy yang gratis. Pindai kode QR di atas untuk menyiapkannya. |
| ntfy server | https://ntfy.sh | Layanan ntfy yang dipakai. Biarkan ntfy.sh kecuali Anda menjalankan server sendiri. |
| ntfy topic | auto | Nama channel pribadi Anda untuk peringatan ponsel. Siapa pun yang tahu bisa membacanya, jadi rahasiakan. |
| ntfy access token | auto | Hanya perlu jika Anda menjalankan server ntfy sendiri yang dilindungi kata sandi. |
| Attach cover/avatar images | Aktif | Menambahkan foto profil atau sampul video ke peringatan ponsel. |
| Discord alerts for a team | Nonaktif | Mengirim peringatan yang dicentang di bawah Events ke channel Discord. Semua orang di channel itu bisa membacanya. |
| Discord webhook link | auto | Tempel tautan webhook dari pengaturan channel (Integrations, Webhooks). Rahasiakan: tautan itu membuat siapa pun bisa memposting di sana. |
| Telegram alerts for a team | Nonaktif | Mengirim peringatan yang dicentang di bawah Events ke chat Telegram lewat bot Anda sendiri. Semua orang di chat itu bisa membacanya. |
| Telegram bot token | auto | Token yang diberikan BotFather untuk bot Anda. Rahasiakan: token itu membuat siapa pun bisa mengirim sebagai bot. |
| Telegram chat ID | auto | Nomor chat atau grup tempat bot memposting (nomor grup diawali -), atau @channelname publik. |
| Do not disturb | Nonaktif | Membisukan setiap peringatan. Semuanya tetap dicatat di Activity. |
| Quiet hours | Nonaktif | Mengaktifkan jam tenang, misalnya semalaman. |
| Quiet from | 23:00 | Kapan jam tenang dimulai. |
| Quiet until | 07:30 | Kapan jam tenang berakhir. |
| During quiet hours | Deliver silently | Yang terjadi selama jam tenang: peringatan datang tanpa suara, ditahan, atau hanya live yang lolos. |
| Toast 'Mute' button duration | 60 min | Berapa lama tombol Mute pada pop-up membisukan peringatan. |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Akun mulai live | Aktif | Aktif | 4 |
| Live berakhir | Nonaktif | Nonaktif | 2 |
| Postingan baru | Aktif | Aktif | 3 |
| Sebuah postingan melejit | Aktif | Aktif | 3 |
| Story baru | Aktif | Aktif | 3 |
| Tamu bergabung ke host yang dipantau | Aktif | Nonaktif | 3 |
| Akun yang dipantau menjadi tamu di tempat lain | Aktif | Aktif | 4 |
| Orang yang dipantau terlihat di audiens sebuah live | Aktif | Aktif | 3 |
| Kata kunci diucapkan di chat live | Aktif | Nonaktif | 3 |
| Nama panggilan berubah | Aktif | Aktif | 3 |
| Bio berubah | Aktif | Nonaktif | 2 |
| Avatar berubah | Aktif | Nonaktif | 2 |
| Tonggak pengikut | Aktif | Nonaktif | 2 |
| Rekaman selesai | Aktif | Nonaktif | 2 |
| Postingan terunduh | Nonaktif | Nonaktif | 1 |
| Error berulang / akun tidak terjangkau | Aktif | Nonaktif | 3 |
| Pembaruan TT HostKit tersedia | Aktif | Nonaktif | 2 |
| Weekly digest siap | Aktif | Aktif | 3 |
| Live rekor (diamond atau penonton terbanyak sejauh ini) | Aktif | Aktif | 3 |
| Pemberi hadiah teratas kembali setelah jeda | Aktif | Nonaktif | 3 |
| Live jauh di bawah biasanya | Nonaktif | Nonaktif | 2 |
| Laporan bulanan siap | Aktif | Nonaktif | 2 |
| Digest setelah live siap | Aktif | Nonaktif | 2 |
| Sebuah live tidak terekam, atau hanya sebagian | Aktif | Aktif | 4 |
| Live yang direncanakan akan segera mulai | Aktif | Aktif | 4 |

## Phone app

| Setting | Default | Notes |
|---|---|---|
| Phone app | Nonaktif | Menyajikan TT HostKit seukuran ponsel ke ponsel yang Anda pasangkan dengan memindai kode. Hanya di Wi-Fi Anda sendiri; nonaktif secara bawaan. |
| Let the phone make changes | Aktif | Aktif: ponsel yang terpasang bisa menjeda, memeriksa, merekam, dan menambah akun. Nonaktif: ponsel hanya bisa melihat. Ponsel tidak pernah bisa menghapus. |
| Port | 8787 | Port tempat aplikasi ponsel disajikan. Windows mungkin meminta sekali untuk mengizinkannya di jaringan privat: jawab ya. |
| Pairing key | auto | Rahasia di dalam kode pemasangan. Siapa pun di Wi-Fi Anda yang memilikinya bisa membuka aplikasi ponsel, jadi rahasiakan. |
| Show notes about viewers in the phone app | Nonaktif | Aktif: catatan tentang penonton tampil di aplikasi ponsel untuk semua yang terpasang. Nonaktif: catatan hanya ada di PC ini. |
| View-only people may write notes | Nonaktif | Aktif: orang yang hanya bisa melihat juga bisa menulis catatan penonton dan catatan serah terima. Mereka tetap tidak bisa mengubah hal lain. |

## Capture

| Setting | Default | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Berfungsi di setiap jendela aplikasi. Kosong = tanpa pintasan. |
| Copy each screenshot to the clipboard | Aktif | Siap ditempel ke chat atau editor. |
| Screenshots folder | auto | Kosong = <data>/Screenshots. Satu folder per akun di dalamnya. |
| Record shortcut | Ctrl+Shift+R | Memulai dan menghentikan rekaman jendela yang ada di depan. Kosong = tanpa pintasan. |
| Record sound | Aktif | Apa yang diputar PC (live atau putar ulang seperti yang Anda dengar) masuk ke rekaman. |
| Recording shape | As the window | Bentuk tetap memuat jendela di dalam bingkai itu. |
| Save the last | 30 s | Berapa banyak live yang dipotong pintasan 'Save the last seconds' dari rekaman yang sedang berjalan. |
| Save the last seconds shortcut | Ctrl+Shift+L | Kosong = tanpa pintasan. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Bentuk kartu bagikan dan kartu animasi. |
| Show the TikTok safe-zone guide | Nonaktif | Menandai letak tombol dan caption bawaan TikTok, di mode presentasi dan pada pratinjau kartu. Tidak pernah ada di file yang disimpan. |
| Presentation mode shortcut | Ctrl+Shift+P | Kosong = tanpa pintasan. Esc selalu keluar dari mode presentasi. |
| Text size in presentation mode | 125 % | Teks lebih besar lebih mudah dibaca di ponsel. 100 % adalah ukuran normal. |
| Stamp captures with the brand | Aktif | Menambahkan strip tipis berisi foto host, handle, dan kredit Anda di bawah screenshot, gambar panel, dan rekaman host itu. _(per akun)_ |
| Brand colour | #7C6CFF | Warna dalam bentuk #RRGGBB. Dipakai pada kartu dan cap. _(per akun)_ |
| Second brand colour | #22D3EE | Warna dalam bentuk #RRGGBB. _(per akun)_ |
| Editor's credit | auto | Misalnya: Edit by @yourname. Ditampilkan kecil pada kartu dan cap. _(per akun)_ |
| Hashtags for captions | #tiktoklive #live | Ditambahkan ke setiap caption yang disusun. _(per akun)_ |

## TikTok account

| Setting | Default | Notes |
|---|---|---|
| Use my sign-in for checks | Nonaktif | Membuat pemeriksaan dan unduhan melihat apa yang bisa dilihat akun Anda. Nonaktif paling aman: TikTok bisa membatasi akun yang dipakai oleh alat. |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | Biarkan kosong jika VPN Anda mencakup seluruh PC. Isi hanya jika Anda memakai aplikasi proxy. _(restart)_ |
| Browser impersonation | Chrome | Browser mana yang ditiru aplikasi saat berbicara dengan TikTok. Chrome bekerja paling baik. |
| Pause checks while offline | Aktif | Jika TikTok tidak bisa dijangkau (misalnya VPN mati), jeda pemeriksaan alih-alih menumpuk error. |
| Offline retry | 20 s | Saat offline, seberapa sering menguji apakah TikTok sudah bisa dijangkau lagi. |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | Folder utama untuk data aplikasi. Biarkan kosong untuk lokasi standar Windows. _(restart)_ |
| Downloads folder | auto | Tempat postingan dan story yang disimpan. Biarkan kosong untuk menyimpannya di folder data. _(restart)_ |
| Recordings folder | auto | Tempat live yang direkam. Pilih drive besar jika Anda banyak merekam. _(restart)_ |
| Chat logs folder | auto | Tempat chat live yang disimpan. _(restart)_ |
| Keep logs for | 14 days | File log lama dihapus setelah sekian hari ini. |
| Keep cache for | 30 days | File sementara (gambar, pratinjau) dibersihkan setelah sekian hari ini. |
| Keep activity for | 365 days | Entri di Activity yang lebih lama dari ini dihapus. |
| Clean up automatically | Nonaktif | Menerapkan aturan di bawah sendiri beberapa kali sehari. Nonaktif: tidak ada yang di bawah dihapus sampai Anda membersihkan sendiri. |
| Keep recordings for | 0 days | Rekaman yang lebih lama dari ini masuk ke Recycle Bin. 0 menyimpannya selamanya. |
| Most space for recordings | 0 GB | Saat rekaman memakai ruang lebih dari ini, yang paling lama dihapus lebih dulu. 0 berarti tanpa batas. |
| Keep saved posts for | 0 days | Postingan dan story tersimpan yang lebih lama dari ini masuk ke Recycle Bin. 0 menyimpannya selamanya. |
| Keep chat and gifts of lives for | 0 days | Live yang lebih lama kehilangan chat dan hadiahnya, sehingga hilang dari Replay, Search, dan Insights. 0 menyimpannya selamanya. |
| Keep clips for | 0 days | Klip dan highlight reel yang lebih lama dari ini masuk ke Recycle Bin. 0 menyimpannya selamanya. |
| Keep exports for | 0 days | File ekspor yang lebih lama dari ini masuk ke Recycle Bin. 0 menyimpannya selamanya. |
| Keep screenshots and app recordings for | 0 days | Screenshot, rekaman aplikasi, dan kartu yang lebih lama dari ini masuk ke Recycle Bin. 0 menyimpannya selamanya. |
| Keep follower history for | 0 days | Titik grafik pengikut yang lebih lama dari ini dihapus. 0 menyimpan seluruh riwayat. |
| Keep post view samples for | 0 days | Data tayangan postingan yang lebih lama dari ini dihapus. 0 menyimpan semuanya. |
| Keep "no longer listed" followers for | 0 days | Orang yang keluar dari daftar pengikut dilupakan setelah selama ini. 0 menyimpannya selamanya. |
| Keep remembered viewers for | 0 days | Penonton yang tidak terlihat di live selama ini dilupakan. 0 menyimpannya selamanya. |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | Aktif | Memeriksa versi TT HostKit yang lebih baru sekali sehari. |
| Install app updates automatically | Nonaktif | Memasang versi baru sendiri. Nonaktif: Anda ditanya dulu. Tidak pernah memperbarui di tengah rekaman. |
| Include pre-releases | Nonaktif | Juga menawarkan versi uji sebelum selesai. Biarkan nonaktif demi stabilitas. |
| Auto-update tools | Aktif | Menjaga alat unduh tetap terbaru. TikTok sering berubah, jadi ini menjaga semuanya tetap berfungsi. |
| Check every | 24 h | Seberapa sering memeriksa pembaruan. |
| Update yt-dlp | Aktif | Menjaga pengunduh video tetap terbaru. |
| Update gallery-dl | Aktif | Menjaga pengunduh foto tetap terbaru. |
| Update TikTokLive | Within 7.x only | Menjaga alat chat live tetap terbaru. 'Within 7.x' menghindari perubahan besar yang bisa merusak fitur. |
