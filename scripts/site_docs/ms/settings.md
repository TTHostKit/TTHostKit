# Rujukan tetapan

Setiap tetapan berada di halaman **Settings** dan disimpan sebaik sahaja anda mengubahnya. Halaman ini dijana daripada `tthostkit/settings_schema.py`.

Tetapan **setiap akaun** boleh diganti untuk satu akaun di bawah **Accounts → Overrides**. **Mulakan semula** bermaksud perubahan berkuat kuasa selepas aplikasi dimulakan semula.

## General

| Tetapan | Lalai | Catatan |
|---|---|---|
| Language | auto | Bahasa aplikasi. Butang English di sebelahnya sentiasa bertukar kembali ke bahasa Inggeris. |
| Theme | Dark | Warna gelap atau cerah. 'Follow Windows' mengikut tetapan Windows anda. |
| Sidebar | Pinned open | Pinned mengekalkan menu terbuka. Auto-hide mengecilkannya kepada ikon dan membukanya apabila anda menuding ke situ. |
| Sidebar side | Follow the language | Meletakkan menu di kiri atau kanan. 'Follow the language' meletakkannya di kanan untuk bahasa Arab dan Urdu, dan di kiri untuk yang lain. |
| Back and Forward bar | On | Menunjukkan dari mana anda datang, dengan Back dan Forward di bahagian atas kanan. Alt+Left, Alt+Right dan butang sisi tetikus juga berfungsi. |
| Start with Windows | On | Membuka TT HostKit secara automatik apabila anda log masuk ke Windows, supaya anda tidak terlepas live. |
| Start minimised to tray | On | Apabila ia bermula bersama Windows, ia menunggu senyap-senyap di dulang sistem dan tidak membuka tetingkap. |
| Close button hides to tray | Off | On: X menyembunyikan tetingkap ke ikon dulang sistem dan terus memantau. Off: X menutup aplikasi sepenuhnya. |
| Ask before quitting | Off | Bertanya 'Are you sure?' sebelum keluar, supaya anda tidak berhenti memantau secara tidak sengaja. |
| Log level | Info | Berapa banyak butiran masuk ke halaman Logs. Biarkan pada Info kecuali anda melaporkan masalah. |
| Browse | On | Memaparkan Browse dalam menu. Matikan jika anda tidak pernah melihat TikTok dalam aplikasi; tiada apa dipadam. |
| Analytics | On | Memaparkan Analytics dalam menu. Matikan jika anda hanya merakam live; tiada apa dipadam. |
| Search | On | Memaparkan Search dalam menu. Matikan jika anda tidak pernah mencari sembang dan orang; tiada apa dipadam. |
| Activity | On | Memaparkan Activity dalam menu. Matikan jika anda tidak membaca senarai peristiwa; ia masih disimpan. |
| Recordings | On | Memaparkan Recordings dalam menu. Matikan jika anda tidak merakam live; fail yang sudah disimpan kekal. |
| Live co-pilot | On | Memaparkan butang Co-pilot pada Analytics dan dalam pemapar live. Matikan jika anda tidak pernah membuat live sendiri; tiada apa dipadam. |

## Monitoring

| Tetapan | Lalai | Catatan |
|---|---|---|
| Profile check interval | 900 s | Kekerapan menyemak profil setiap orang untuk pengikut baharu serta perubahan nama, bio dan gambar. _(setiap akaun)_ |
| Posts check interval | 1200 s | Kekerapan mencari video dan siaran foto baharu. _(setiap akaun)_ |
| Stories check interval | 1800 s | Kekerapan mencari cerita baharu. Cerita hilang selepas 24 jam, jadi setiap 30 minit sudah memadai. _(setiap akaun)_ |
| Follower / following list interval | 86400 s | Kekerapan membaca semula senarai pengikut dan yang diikuti. Senarai ini besar, jadi sekali sehari adalah munasabah. _(setiap akaun)_ |
| Live check interval | 60 s | Kekerapan menyemak sama ada seseorang sudah live. Lebih pendek bermaksud makluman lebih cepat tetapi lebih banyak trafik. _(setiap akaun)_ |
| Check more often near usual live times | On | Pada waktu biasa sesebuah akaun live, semakan berjalan dua kali lebih kerap (tidak pernah kurang daripada 30 saat). _(setiap akaun)_ |
| Jitter | 20 % | Menambah sedikit rawak pada setiap masa semakan supaya aplikasi kurang bertingkah laku seperti robot. |
| Stagger between accounts | 8 s | Menyebarkan semakan pertama apabila aplikasi bermula, bukannya menyemak semua orang serentak. |
| Concurrent requests | 3 | Berapa banyak semakan boleh berjalan pada masa yang sama. Lebih rendah lebih lembut kepada sambungan anda. |
| Request timeout | 30 s | Berapa lama menunggu TikTok menjawab sebelum melepaskan semakan itu. |
| Backoff base | 60 s | Selepas semakan gagal, tunggu selama ini sebelum mencuba lagi. Masa menunggu berganda setiap kali ia gagal. |
| Backoff ceiling | 600 s | Masa menunggu terpanjang antara percubaan semula apabila sesuatu terus gagal. |
| Alert after consecutive failures | 5 | Memberitahu anda apabila sesebuah akaun gagal sebanyak ini semakan berturut-turut. |
| Follower milestone step | 1000 | Memberi makluman apabila pengikut melepasi nombor bulat, contohnya setiap 1,000. Tetapkan 0 untuk mematikannya. _(setiap akaun)_ |
| Minimum gap between history points | 600 s | Kekerapan satu titik disimpan pada carta pengikut apabila tiada yang berubah. Perubahan sentiasa disimpan. |

## Live

| Tetapan | Lalai | Catatan |
|---|---|---|
| Auto-connect to live chat | On | Apabila seseorang live, sertai sembang secara senyap (tanpa log masuk) untuk mencatat komen, hadiah dan tetamu. _(setiap akaun)_ |
| Auto-open live viewer | Off | Membuka tetingkap pemapar live secara automatik sebaik sahaja seseorang live. _(setiap akaun)_ |
| Auto-record lives | Off | Merakam setiap live ke fail video di PC anda secara automatik. _(setiap akaun)_ |
| Viewer starts muted | On | Pemapar live dibuka tanpa bunyi. Klik pembesar suara untuk menyahbisu. |
| Viewer volume | 60 % | Kelantangan permulaan untuk pemapar live. |
| Stream quality | Best available | Kualiti video untuk menonton dan merakam. Lebih rendah menggunakan kurang internet dan ruang cakera. |
| Save chat logs | On | Menyimpan salinan sembang, hadiah dan tetamu setiap live supaya anda boleh membacanya kemudian. _(setiap akaun)_ |
| Log viewer joins | Off | Turut mencatat semua orang yang masuk ke live. Berguna untuk mengesan orang, tetapi menjadikan log jauh lebih besar. |
| Chat lines kept in viewer | 2000 | Berapa banyak mesej sembang yang pemapar kekalkan pada skrin. Yang lebih lama bergulir pergi. |
| Reconnect attempts | 5 | Jika sambungan live terputus semasa mereka masih live, cuba sambung semula sebanyak ini kali. |
| End-of-live grace | 90 s | Selepas sambungan terputus, tunggu selama ini sebelum memutuskan bahawa live benar-benar sudah tamat. |
| Chat keywords to alert on | auto | Perkataan atau nama untuk didengar dalam sembang live, dipisahkan dengan koma. Anda mendapat makluman apabila salah satu disebut. _(setiap akaun)_ |
| Keyword alert cooldown | 120 s | Selepas makluman kata kunci, diam tentang perkataan yang sama dalam live yang sama selama ini. |
| ffmpeg | auto | Alat percuma yang merakam live. Biarkan kosong dan aplikasi akan mencarinya untuk anda. |
| Recordings to keep per account | 0 recordings | Hanya rakaman terbaharu setiap akaun disimpan; yang lebih lama masuk ke Tong Kitar Semula. 0 menyimpan semuanya. _(setiap akaun)_ |
| Make recordings smaller | Off: keep as recorded | Selepas live tamat, mengekod semula rakaman supaya ia mengambil kurang ruang. Menggunakan pemproses PC untuk seketika. _(setiap akaun)_ |
| Custom: quality number | 29 | Untuk Custom. 18 hampir sama seperti yang dirakam, 40 sangat kecil dan lembut. 26 hingga 32 sesuai untuk kebanyakan live. _(setiap akaun)_ |
| Custom: picture size | Keep the size | Untuk Custom. Mengecilkan gambar itu sendiri, yang menjimatkan ruang paling banyak. _(setiap akaun)_ |
| Encode with | H.265: smallest | H.265 menghasilkan fail terkecil. H.264 lebih besar tetapi boleh dimainkan pada apa-apa sahaja, termasuk telefon lama dan editor. |
| Recording format | MP4 (remux after) | Jenis fail untuk rakaman. MP4 boleh dimainkan di mana-mana. TS ialah fail mentah dan paling selamat jika PC ranap. |
| Maximum recording length | 6.0 h | Menghentikan rakaman selepas tempoh ini, supaya live yang terlupa tidak memenuhkan cakera anda. _(setiap akaun)_ |
| Stop recording below free space | 5.0 GB | Menghentikan rakaman jika cakera anda menghampiri penuh sehingga tahap ini. |
| Warn when free space is below | 10.0 GB | Status rakaman memberi amaran apabila pemacu rakaman mempunyai ruang kosong kurang daripada ini, sebelum rakaman terpaksa berhenti. |

## Guests & audience

| Tetapan | Lalai | Catatan |
|---|---|---|
| Detect guests in watched rooms | On | Menunjukkan siapa yang menyertai hos pada skrin dalam live berbilang tetamu. _(setiap akaun)_ |
| Alert on every guest | Off | Makluman untuk setiap tetamu. Off: beri makluman hanya apabila seseorang yang anda pantau menyertai sebagai tetamu. |
| Resolve guest names | On | Memberi nama kepada tetamu dengan memadankannya dengan orang yang dilihat dalam sembang atau dalam live terdahulu. |
| Audience spotting | On | Memerhati sembang live untuk orang yang anda ambil berat dan memberitahu anda apabila mereka muncul. |
| Spot watched accounts in audiences | On | Turut mengesan akaun dalam senarai Accounts anda apabila mereka muncul dalam live orang lain. |
| Extra people to spot | auto | @username lain untuk dicari dalam live, dipisahkan dengan koma. Anda tidak perlu memantau mereka. |
| Spot alert cooldown per person/room | 1800 s | Selepas mengesan seseorang, tunggu selama ini sebelum memberi makluman tentang mereka dalam live yang sama lagi. |

## Followers & following

| Tetapan | Lalai | Catatan |
|---|---|---|
| Cache follower and following lists | On | Menyimpan salinan siapa yang mengikuti setiap akaun dan siapa yang diikutinya, supaya anda boleh mencari dan melihat perubahan. _(setiap akaun)_ |
| Cache followers | On | Sertakan senarai orang yang mengikuti mereka. _(setiap akaun)_ |
| Cache following | On | Sertakan senarai orang yang mereka ikuti. _(setiap akaun)_ |
| Most people kept per list | 20000 | Berhenti membaca senarai selepas sebanyak ini orang. Senarai yang sangat besar mengambil masa lama dan banyak permintaan. _(setiap akaun)_ |
| Pause between pages | 1.5 s | Jeda singkat antara setiap halaman senarai, supaya TikTok tidak dihubungi terlalu laju. |

## Insights & clips

| Tetapan | Lalai | Catatan |
|---|---|---|
| Value of one diamond | 0.005 | Kira-kira apa yang diperoleh satu diamond hadiah, digunakan untuk anggaran pendapatan. Bayaran sebenar berbeza. _(setiap akaun)_ |
| Currency symbol | $ | Simbol wang yang dipaparkan di sebelah anggaran pendapatan. _(setiap akaun)_ |
| Clip lead-in | 15 s | Berapa banyak video disimpan sebelum sesuatu sorotan apabila anda membuat klip. |
| Clip lead-out | 20 s | Berapa banyak video disimpan selepas sesuatu sorotan apabila anda membuat klip. |
| Clip export | Instant, lossless | Instant adalah pantas dan mengekalkan kualiti penuh tetapi mungkin bermula satu saat lebih awal. Frame-accurate adalah tepat tetapi lebih perlahan. |
| Chat subtitle display time | 4.0 s | Berapa lama setiap mesej sembang kekal pada skrin dalam sari kata sembang yang dieksport. |
| Gone quiet after | 3 lives | Penyokong teratas ditandakan sebagai 'gone quiet' selepas terlepas sebanyak ini live anda berturut-turut. |
| Follower attribution window | 172800 s | Pengikut baharu atau yang hilang dikreditkan kepada live atau siaran terakhir dalam tempoh ini sebelum itu. |
| Highlight reel length | 60 s | Kira-kira berapa panjang reel sorotan automatik. |
| Captions on reel moments | On | Memaparkan kapsyen pendek pada setiap detik dalam reel, seperti 'Gift burst'. |
| Vertical reel (9:16) | On | Menjadikan reel menegak (9:16) untuk TikTok, Reels dan Shorts. Off mengekalkan bentuk rakaman. |

## Goals & reports

| Tetapan | Lalai | Catatan |
|---|---|---|
| Monthly diamond goal | 0 | Analytics menunjukkan kadar anda berbanding sasaran ini. 0 = tiada sasaran. Setiap akaun boleh mempunyai sasarannya sendiri. _(setiap akaun)_ |
| Monthly follower goal | 0 | Pengikut baharu yang ingin diperoleh dalam sebulan. 0 = tiada sasaran. Setiap akaun boleh mempunyai sasarannya sendiri. _(setiap akaun)_ |
| Make a monthly report | On | Awal setiap bulan, laporan satu halaman bulan sebelumnya disimpan untuk setiap hos yang pernah live. |
| Tell me about unusual lives | On | Selepas live: rekod, pemberi hadiah teratas yang kembali selepas jurang, atau live yang jauh di bawah kebiasaan anda. |
| Raise the live goal when it is reached | Off | Sasaran co-pilot dinaikkan sebanyak langkah di bawah setiap kali anda mencapainya. _(setiap akaun)_ |
| Raise it by | 25 % | Berapa tinggi sasaran seterusnya. _(setiap akaun)_ |
| Never raise it past | 0 | 0 = tiada had. _(setiap akaun)_ |
| Show take-home money | Off | Menambah apa yang anda simpan selepas bahagian platform dan yuran agensi anda, di sebelah nilai anggaran. _(setiap akaun)_ |
| Platform's share | 0.0 % | Bahagian nilai diamond yang disimpan platform. 0 jika nilai diamond anda sudah menjadi apa yang anda terima. _(setiap akaun)_ |
| Agency's fee | 0.0 % | Diambil daripada baki selepas bahagian platform. _(setiap akaun)_ |
| Show the forecast | On | Anggaran diamond untuk jam yang anda rancang, di Analytics → Overview. |
| Hours I plan to go live | 10.0 h | Ramalan ini untuk sebanyak jam ini. _(setiap akaun)_ |
| Base it on my last | 12 lives | Berapa banyak live terkini yang digunakan oleh anggaran. |
| Ideal length: lives needed | 2 lives | Sesuatu bahagian live dinilai apabila sekurang-kurangnya sebanyak ini live berlangsung selama itu. |
| Ideal length: tailing off means | 40 % | Kadar dianggap sudah menurun apabila ia kekal di bawah bahagian ini daripada bahagian terbaik anda. |
| Hosts side by side: measures | auto | Biarkan kosong untuk semua. Pilih daripada: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | @username hos lain yang dipantau aplikasi ini. Kosong = hos yang dipantau yang berkongsi paling ramai penonton dengan anda. _(setiap akaun)_ |
| Posts: a live counts as following if within | 24 h | Jam antara sesuatu siaran dan permulaan live seterusnya. |
| Posts: compare with my last | 10 lives | Kebiasaan anda ialah kadar tengah bagi sebanyak ini live sebelum itu. |
| Posts: a gap needs at least | 2 posts | Jurang antara menyiarkan dan live hanya dipanggil terbaik apabila ada sekurang-kurangnya sebanyak ini siaran. |
| Posts: your usual needs at least | 5 posts | Sesuatu siaran dipanggil di atas atau di bawah kebiasaan anda hanya apabila sekurang-kurangnya sebanyak ini siaran lain mempunyai bacaan pada usia yang sama. |
| Posts: a best day or hour needs at least | 3 posts | Sesuatu hari atau jam hanya dinamakan masa terbaik untuk menyiarkan apabila ia mempunyai sekurang-kurangnya sebanyak ini siaran. |
| Posts: taking off means | 3.0 times usual | Siaran terkini sedang meletup apabila tontonannya mencapai sebanyak ini kali ganda kebiasaan akaun itu pada usia yang sama. Lebih rendah memberi makluman lebih kerap. _(setiap akaun)_ |
| Best times: diamonds per viewer hour | On | Menambah ukuran ini pada peta haba Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Disalin ke papan keratan untuk anda hantar sendiri. Anda boleh menggunakan {name}, {username}, {host} dan {days}. _(setiap akaun)_ |

## Live helpers

| Tetapan | Lalai | Catatan |
|---|---|---|
| Warn when the room is emptying | On | Co-pilot memberi amaran apabila penonton atau sembang jatuh dengan cepat. |
| Warn at a fall of | 30 % | Seberapa besar penurunan penonton atau sembang dikira sebagai kejatuhan. |
| Measured over | 120 s | Tempoh masa penurunan itu diukur. |
| Then stay quiet for | 300 s | Supaya satu kemerosotan tidak memberi amaran berulang kali. |
| Watch | Viewers and chat | Sama ada memantau bilangan penonton, kadar sembang, atau kedua-duanya. |
| Tell me when a top supporter arrives | On | Dipaparkan pada co-pilot apabila seseorang dalam segmen di bawah menyertai live anda. |
| Which supporters | Whale, Regular | Segmen daripada Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Bunyi apabila penyokong teratas tiba, dimainkan pada PC ini. |
| Show the battle gap | On | Di bawah bar battle: jurang, seberapa laju setiap pihak menjaringkan skor, dan apa yang anda perlukan untuk seri. |
| Highlight the last | 30 s | Saat-saat penutup sesebuah battle diserlahkan. |
| Scoring rate measured over | 30 s | Kadar skor di bawah bar battle dipuratakan sepanjang tempoh ini. |
| Hide repeated messages | On | Mesej yang diulang terlalu kerap dikeluarkan daripada senarai co-pilot. |
| Repeated at least | 3 times | Berapa kali mesej yang sama mesti muncul sebelum ia disembunyikan. |
| Within | 60 s | Ulangan mesti berlaku dalam tempoh ini. |
| My warn words | auto | Senarai anda sendiri. Co-pilot menandakan komen yang mengandungi salah satunya. Ia tidak menyatakan apa-apa tentang peraturan TikTok. |
| Moderator view | Off | Co-pilot tanpa angka wang, untuk seseorang yang membantu dalam bilik. |
| Panels to show | alerts, questions, returning, first, goal | Mana-mana daripada: alerts, questions, returning, first, goal. |
| Digest after every live | On | Detik terbaik, kejatuhan terbesar, pemberi hadiah teratas baharu dan beberapa cadangan, disimpan apabila live tamat. |
| Top moments to list | 5 | Berapa banyak detik terbaik live yang disenaraikan oleh digest. |
| Drop-offs to list | 3 | Berapa banyak kejatuhan penonton terbesar yang disenaraikan oleh digest. |
| A drop-off is a fall of | 20 % | Penonton jatuh sebanyak bahagian ini dari satu minit ke minit berikutnya. |
| Top gifters to check for new faces | 5 | Digest menamakan sesiapa yang baharu antara sebanyak ini pemberi hadiah teratas. |
| Overlays for OBS | Off | Menyediakan lima halaman sumber pelayar pada PC ini sahaja: bar sasaran, papan pendahulu pemberi hadiah, hadiah terkini, keputusan undian dan pemenang pemberian percuma. _(mulakan semula)_ |
| Port | 8765 | Halaman berada di http://127.0.0.1:<port>/ pada PC ini. _(mulakan semula)_ |
| Leaderboard rows | 5 | Berapa banyak pemberi hadiah yang ditunjukkan overlay papan pendahulu. |
| Recent gifts shown | 6 | Berapa banyak hadiah terkini yang ditunjukkan overlay hadiah terkini. |
| Gift-tier triggers | Off | Menulis satu baris ke Triggers/events.jsonl dan ke pelayan overlay apabila sesuatu hadiah mencapai tahap, untuk alat lain. |
| Tiers (diamonds) | 100, 1000, 5000 | Satu hadiah mencetuskan tahap tertinggi yang dicapainya. |
| Remind me before a planned live | 15 min | Makluman selama ini sebelum slot dalam pelan mingguan anda (co-pilot → Before you go live). 0 = tiada peringatan. |
| Speak alerts during a live | Off | Semasa co-pilot dibuka untuk sesebuah live, PC menyebut peristiwa yang dipilih di bawah. Tiada apa dihantar ke live itu sendiri. |
| Mute voice alerts for now | Off | Mendiamkan pertuturan dan bunyi tanpa mengubah pilihan anda. Butang pembesar suara pada co-pilot melakukan perkara yang sama. |
| A gift arrives | Say it | Apa yang berlaku apabila hadiah pada saiz di bawah atau lebih besar tiba: penghantar dan namanya disebut, atau bunyi pendek dimainkan. |
| Only gifts worth at least | 100 diamonds | Hadiah yang lebih kecil kekal senyap, supaya aliran bunga ros tidak bercakap menimpa suara anda. |
| A top supporter arrives | Say it | Apabila seseorang daripada segmen pilihan anda (Supporter arrives, di atas) menyertai: 'Maya is here', atau bunyi pendek. |
| A new follower | Nothing | Apabila seseorang mengikuti semasa live. Off secara lalai: dalam live yang sibuk, itu terlalu banyak bercakap. |
| A question in chat | Nothing | Apabila komen berakhir dengan tanda soal, ia dibacakan. Off secara lalai. |
| Voice volume | 80 % | Seberapa kuat suara itu. Bunyi menggunakan kelantangan sistem anda. |
| Voice speed | 0 | 0 ialah kelajuan biasa suara. Lebih rendah lebih perlahan, lebih tinggi lebih laju. |
| Voice | auto | Nama suara yang dipasang. Kosong = lalai sistem anda. Pilih daripada senarai dalam Voice alerts pada co-pilot. |
| Pause between lines | 1.5 s | Kesenyapan yang ditinggalkan selepas setiap baris yang dituturkan, supaya makluman tidak pernah bercampur. |
| Lines that may wait | 5 | Apabila lebih banyak baris daripada ini sedang menunggu, yang paling lama digugurkan, supaya ribut hadiah tidak bercakap selama beberapa minit. |

## Live co-pilot

| Tetapan | Lalai | Catatan |
|---|---|---|
| Goal | Diamonds | Apa yang dikira oleh bar kemajuan dalam tetingkap co-pilot semasa live. |
| Goal target | 1000 | Nombor yang anda mahu capai dalam satu live. 0 menyembunyikan bar sasaran. |
| Question stays open for | 180 s | Berapa lama soalan yang belum dijawab kekal pada co-pilot sebelum ia hilang. |
| Window opacity | 92 % | Seberapa lut sinar tetingkap co-pilot, supaya anda boleh meletakkannya di atas aplikasi lain. |
| Text size | 13 px | Saiz teks dalam tetingkap co-pilot. |
| Open when my account goes live | Off | Membuka co-pilot secara automatik apabila akaun di bawah live. |
| My account | auto | @username anda sendiri. Co-pilot menganggap akaun ini sebagai hos. |

## Weekly digest

| Tetapan | Lalai | Catatan |
|---|---|---|
| Make a weekly digest | On | Sekali seminggu, membuat ringkasan satu halaman tentang pertumbuhan, live terbaik, penyokong teratas dan masa terbaik. |
| Day | Monday | Hari digest mingguan dibuat. |
| Time | 09:00 | Pukul berapa digest mingguan dibuat. |
| Send headline to phone | On | Turut menghantar angka utama ke telefon anda, jika makluman telefon dihidupkan. |
| Open the digest when it is ready | Off | Membuka halaman digest dalam pelayar anda sebaik sahaja ia dibuat. |

## Posts

| Tetapan | Lalai | Catatan |
|---|---|---|
| Track posts | On | Pantau video dan siaran foto baharu. _(setiap akaun)_ |
| Auto-download new posts | On | Menyimpan setiap siaran baharu ke PC anda sebaik sahaja ia muncul. _(setiap akaun)_ |
| Download existing posts at first check | Off | Turut menyimpan siaran yang sudah ada apabila anda menambah akaun. _(setiap akaun)_ |
| Track stories | On | Pantau cerita baharu. _(setiap akaun)_ |
| Auto-download stories | On | Menyimpan cerita ke PC anda sebelum ia hilang selepas 24 jam. _(setiap akaun)_ |
| Posts examined per check | 30 | Berapa banyak siaran terbaharu yang dilihat pada setiap semakan. 30 sudah memadai kecuali seseorang menyiarkan dengan sangat kerap. |
| yt-dlp format | bv*+ba/b | Lanjutan: kualiti video yang dipilih oleh pemuat turun. Biarkan seperti sedia ada kecuali anda tahu anda perlu mengubahnya. |
| gallery-dl fallback for photo posts | On | Menggunakan alat muat turun kedua untuk tayangan slaid foto apabila yang pertama tidak boleh. |
| Download timeout | 600 s | Melepaskan satu muat turun jika ia mengambil masa lebih lama daripada ini. |
| Download sub-folder | {handle} | Cara muat turun disusun ke dalam folder, contohnya satu folder untuk setiap akaun. |
| Latest posts shown for an account | 12 posts | Berapa banyak siaran yang ditunjukkan oleh Overview sesebuah akaun pada mulanya. More menambah bilangan yang sama lagi. Setiap akaun boleh mempunyai bilangannya sendiri. _(setiap akaun)_ |
| Track post performance | On | Merekod tontonan dan suka setiap siaran terkini dari semasa ke semasa, supaya anda dapat melihat seberapa laju ia berkembang. _(setiap akaun)_ |
| Sample views and likes every | 3600 s | Kekerapan tontonan dan suka dicatat. Ia dibaca semasa semakan siaran biasa. _(setiap akaun)_ |
| Track each post for | 14 days | Siaran yang lebih lama daripada ini tidak lagi disampel. |

## Notifications

| Tetapan | Lalai | Catatan |
|---|---|---|
| Alerts on | On | Off: tiada pop timbul dan tiada makluman telefon. Setiap akaun boleh dimatikan sendiri; aktivitinya masih direkodkan. _(setiap akaun)_ |
| Windows toasts | On | Memaparkan pemberitahuan pop timbul pada PC ini. |
| Toast sound | On | Memainkan bunyi bersama setiap pop timbul. |
| Which sound | Windows default | Bunyi yang dimainkan oleh makluman. Setiap akaun boleh mempunyai bunyinya sendiri, supaya anda tahu siapa tanpa melihat. _(setiap akaun)_ |
| My own sound file | auto | Fail .wav untuk dimainkan apabila 'My own sound file' dipilih. Setiap akaun boleh mempunyai failnya sendiri. _(setiap akaun)_ |
| ntfy push to phone | Off | Menghantar makluman ke telefon anda dengan aplikasi ntfy yang percuma. Imbas kod QR di atas untuk menyediakannya. |
| ntfy server | https://ntfy.sh | Perkhidmatan ntfy yang digunakan. Biarkan sebagai ntfy.sh kecuali anda menjalankan sendiri. |
| ntfy topic | auto | Nama saluran peribadi anda untuk makluman telefon. Sesiapa yang tahu nama itu boleh membacanya, jadi rahsiakan. |
| ntfy access token | auto | Hanya diperlukan jika anda menjalankan pelayan ntfy sendiri yang dilindungi kata laluan. |
| Attach cover/avatar images | On | Menambah gambar profil atau muka depan video pada makluman telefon. |
| Discord alerts for a team | Off | Menghantar makluman yang ditandakan di bawah Events ke saluran Discord. Semua orang dalam saluran itu boleh membacanya. |
| Discord webhook link | auto | Tampal pautan webhook daripada tetapan saluran (Integrations, Webhooks). Rahsiakan: ia membolehkan sesiapa menyiarkan di situ. |
| Telegram alerts for a team | Off | Menghantar makluman yang ditandakan di bawah Events ke sembang Telegram melalui bot anda sendiri. Semua orang dalam sembang itu boleh membacanya. |
| Telegram bot token | auto | Token yang BotFather berikan untuk bot anda. Rahsiakan: ia membolehkan sesiapa menghantar sebagai bot itu. |
| Telegram chat ID | auto | Nombor sembang atau kumpulan tempat bot menyiarkan (nombor kumpulan bermula dengan -), atau @channelname awam. |
| Do not disturb | Off | Mendiamkan setiap makluman. Semuanya masih direkodkan dalam Activity. |
| Quiet hours | Off | Menghidupkan waktu senyap, contohnya semalaman. |
| Quiet from | 23:00 | Bila waktu senyap bermula. |
| Quiet until | 07:30 | Bila waktu senyap berakhir. |
| During quiet hours | Deliver silently | Apa yang berlaku semasa waktu senyap: makluman tiba secara senyap, ditahan, atau hanya live yang dibenarkan masuk. |
| Toast 'Mute' button duration | 60 min | Berapa lama butang Mute pada pop timbul mendiamkan makluman. |

### Pemberitahuan setiap peristiwa

| Peristiwa | Windows toast | Telefon (ntfy) | Keutamaan ntfy |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| Tetapan | Lalai | Catatan |
|---|---|---|
| Phone app | Off | Menyediakan TT HostKit bersaiz telefon kepada telefon yang anda pasangkan dengan mengimbas kod. Hanya pada Wi-Fi anda sendiri; dimatikan secara lalai. |
| Let the phone make changes | On | On: telefon yang dipasangkan boleh menjeda, menyemak, merakam dan menambah akaun. Off: ia hanya boleh melihat. Ia tidak boleh memadam. |
| Port | 8787 | Port tempat apl telefon disediakan. Windows mungkin meminta sekali untuk membenarkannya pada rangkaian peribadi: jawab ya. |
| Pairing key | auto | Rahsia di dalam kod pemasangan. Sesiapa pada Wi-Fi anda yang memilikinya boleh membuka apl telefon, jadi rahsiakan. |
| Show notes about viewers in the phone app | Off | On: nota tentang penonton dipaparkan dalam apl telefon kepada semua yang dipasangkan. Off: ia hanya ada pada PC ini. |
| View-only people may write notes | Off | On: orang yang hanya boleh melihat juga boleh menulis nota penonton dan nota serah tugas. Mereka masih tidak boleh mengubah apa-apa yang lain. |

## Capture

| Tetapan | Lalai | Catatan |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Berfungsi dalam setiap tetingkap aplikasi. Kosong = tiada pintasan. |
| Copy each screenshot to the clipboard | On | Sedia untuk ditampal ke dalam sembang atau editor. |
| Screenshots folder | auto | Kosong = <data>/Screenshots. Satu folder untuk setiap akaun di dalamnya. |
| Record shortcut | Ctrl+Shift+R | Memulakan dan menghentikan rakaman tetingkap di hadapan. Kosong = tiada pintasan. |
| Record sound | On | Apa yang dimainkan oleh PC (live atau main semula seperti yang anda dengar) masuk ke dalam rakaman. |
| Recording shape | As the window | Bentuk tetap memuatkan tetingkap di dalam bingkai itu. |
| Save the last | 30 s | Berapa banyak live yang dipotong oleh pintasan 'Save the last seconds' daripada rakaman yang sedang berjalan. |
| Save the last seconds shortcut | Ctrl+Shift+L | Kosong = tiada pintasan. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Bentuk kad kongsi dan kad beranimasi. |
| Show the TikTok safe-zone guide | Off | Menandakan di mana butang dan kapsyen TikTok sendiri berada, dalam mod pembentangan dan pada pratonton kad. Tidak pernah dalam fail yang disimpan. |
| Presentation mode shortcut | Ctrl+Shift+P | Kosong = tiada pintasan. Esc sentiasa keluar daripada mod pembentangan. |
| Text size in presentation mode | 125 % | Teks lebih besar lebih mudah dibaca pada telefon. 100 % ialah saiz biasa. |
| Stamp captures with the brand | On | Menambah jalur nipis dengan gambar hos, handle dan kredit anda di bawah tangkapan skrin, gambar panel dan rakaman hos itu. _(setiap akaun)_ |
| Brand colour | #7C6CFF | Warna dalam bentuk #RRGGBB. Digunakan pada kad dan cop. _(setiap akaun)_ |
| Second brand colour | #22D3EE | Warna dalam bentuk #RRGGBB. _(setiap akaun)_ |
| Editor's credit | auto | Contohnya: Edit by @yourname. Dipaparkan kecil pada kad dan cop. _(setiap akaun)_ |
| Hashtags for captions | #tiktoklive #live | Ditambah pada setiap kapsyen yang dirangka. _(setiap akaun)_ |

## TikTok account

| Tetapan | Lalai | Catatan |
|---|---|---|
| Use my sign-in for checks | Off | Membolehkan semakan dan muat turun melihat apa yang akaun anda boleh lihat. Off adalah paling selamat: TikTok mungkin menghadkan akaun yang digunakan oleh alat. |

## Network

| Tetapan | Lalai | Catatan |
|---|---|---|
| Proxy | auto | Biarkan kosong jika VPN anda meliputi seluruh PC. Isi hanya jika anda menggunakan aplikasi proksi. _(mulakan semula)_ |
| Browser impersonation | Chrome | Pelayar yang aplikasi berpura-pura menjadi apabila ia berhubung dengan TikTok. Chrome berfungsi paling baik. |
| Pause checks while offline | On | Jika TikTok tidak dapat dicapai (contohnya VPN dimatikan), jeda semakan dan bukannya mengumpul ralat. |
| Offline retry | 20 s | Semasa luar talian, kekerapan menguji sama ada TikTok boleh dicapai semula. |

## Storage

| Tetapan | Lalai | Catatan |
|---|---|---|
| Data folder | auto | Folder utama untuk data aplikasi. Biarkan kosong untuk lokasi Windows piawai. _(mulakan semula)_ |
| Downloads folder | auto | Tempat siaran dan cerita yang disimpan diletakkan. Biarkan kosong untuk menyimpannya dalam folder data. _(mulakan semula)_ |
| Recordings folder | auto | Tempat live yang dirakam diletakkan. Pilih pemacu besar jika anda banyak merakam. _(mulakan semula)_ |
| Chat logs folder | auto | Tempat sembang live yang disimpan diletakkan. _(mulakan semula)_ |
| Keep logs for | 14 days | Fail log lama dipadam selepas sebanyak hari ini. |
| Keep cache for | 30 days | Fail sementara (gambar, pratonton) dibersihkan selepas sebanyak hari ini. |
| Keep activity for | 365 days | Entri dalam Activity yang lebih lama daripada ini dibuang. |
| Clean up automatically | Off | Menggunakan peraturan di bawah dengan sendirinya beberapa kali sehari. Off: tiada apa di bawah dibuang sehingga anda membersihkan dengan tangan. |
| Keep recordings for | 0 days | Rakaman yang lebih lama daripada ini masuk ke Tong Kitar Semula. 0 menyimpannya selama-lamanya. |
| Most space for recordings | 0 GB | Apabila rakaman mengambil ruang lebih daripada ini, yang paling lama dibuang dahulu. 0 bermaksud tiada had. |
| Keep saved posts for | 0 days | Siaran dan cerita yang disimpan dan lebih lama daripada ini masuk ke Tong Kitar Semula. 0 menyimpannya selama-lamanya. |
| Keep chat and gifts of lives for | 0 days | Live yang lebih lama kehilangan sembang dan hadiahnya, jadi ia keluar daripada Replay, Search dan Insights. 0 menyimpannya selama-lamanya. |
| Keep clips for | 0 days | Klip dan reel sorotan yang lebih lama daripada ini masuk ke Tong Kitar Semula. 0 menyimpannya selama-lamanya. |
| Keep exports for | 0 days | Fail yang dieksport dan lebih lama daripada ini masuk ke Tong Kitar Semula. 0 menyimpannya selama-lamanya. |
| Keep screenshots and app recordings for | 0 days | Tangkapan skrin, rakaman aplikasi dan kad yang lebih lama daripada ini masuk ke Tong Kitar Semula. 0 menyimpannya selama-lamanya. |
| Keep follower history for | 0 days | Titik carta pengikut yang lebih lama daripada ini dibuang. 0 menyimpan seluruh sejarah. |
| Keep post view samples for | 0 days | Bacaan tontonan siaran yang lebih lama daripada ini dibuang. 0 menyimpan semuanya. |
| Keep "no longer listed" followers for | 0 days | Orang yang keluar daripada senarai pengikut dilupakan selepas tempoh ini. 0 menyimpannya selama-lamanya. |
| Keep remembered viewers for | 0 days | Penonton yang tidak dilihat dalam sesebuah live selama ini dilupakan. 0 menyimpannya selama-lamanya. |

## Updates

| Tetapan | Lalai | Catatan |
|---|---|---|
| Check GitHub for app updates | On | Menyemak versi TT HostKit yang lebih baharu sekali sehari. |
| Install app updates automatically | Off | Memasang versi baharu dengan sendirinya. Off: anda ditanya dahulu. Ia tidak pernah mengemas kini semasa rakaman. |
| Include pre-releases | Off | Turut menawarkan versi ujian sebelum siap. Biarkan Off untuk kestabilan. |
| Auto-update tools | On | Memastikan alat muat turun sentiasa terkini. TikTok kerap berubah, jadi ini memastikan semuanya berfungsi. |
| Check every | 24 h | Kekerapan menyemak kemas kini. |
| Update yt-dlp | On | Memastikan pemuat turun video sentiasa terkini. |
| Update gallery-dl | On | Memastikan pemuat turun foto sentiasa terkini. |
| Update TikTokLive | Within 7.x only | Memastikan alat sembang live sentiasa terkini. 'Within 7.x' mengelakkan perubahan besar yang boleh merosakkan ciri. |
