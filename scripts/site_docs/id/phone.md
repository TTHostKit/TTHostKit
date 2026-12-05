# TT HostKit di ponsel Anda

Ada dua hal yang terpisah, dan Anda bisa memakai salah satunya atau keduanya. [Bagian 3](#part-3-privacy-when-a-team-uses-it) untuk saat orang lain membantu live Anda: siapa bisa melihat apa, dan praktik yang baik untuk tim.

| | Peringatan ponsel | Aplikasi ponsel |
|---|---|---|
| Apa itu | Pesan di ponsel Anda saat sesuatu terjadi | Pendamping aplikasi di PC Anda: TT HostKit itu sendiri, seukuran ponsel, di browser apa pun |
| Dipakai untuk | "Nova is LIVE", postingan baru, rekaman selesai | Mencari data, memutar ulang live dengan chat-nya, pengirim hadiah, analitik, memulai rekaman |
| Berfungsi di mana | Di mana saja ponsel Anda punya internet | Di rumah, di Wi-Fi yang sama dengan PC Anda |
| Perlu di ponsel | Aplikasi **ntfy** yang gratis | Tidak perlu memasang apa pun: cukup browser. Tablet atau komputer lain juga bisa |
| Perlu di PC | TT HostKit berjalan | TT HostKit berjalan |
| Diatur di | Settings → **Notifications** | Settings → **Phone app** |

PC mengerjakan semua tugas di kedua kasus. Jika PC mati atau tidur, atau TT HostKit ditutup, tidak ada yang diperiksa dan keduanya tidak punya apa pun untuk ditampilkan.

---

## Bagian 1. Peringatan ponsel

Peringatan dikirim lewat **ntfy**, layanan notifikasi gratis. PC Anda memposting setiap peringatan ke channel pribadi, dan aplikasi ntfy di ponsel Anda menampilkannya.

### Menyiapkannya

1. Di ponsel Anda, pasang **ntfy** dari Play Store (Android) atau App Store (iPhone).
2. Di PC Anda, buka TT HostKit → **Settings** → **Notifications**. Sebuah kode tampil di bagian atas.
3. Di aplikasi ntfy, ketuk **+** lalu pindai kodenya. Jika kamera ponsel Anda malah membuka halaman web, ketuk **Subscribe** di halaman itu.
4. Kembali di PC, nyalakan **ntfy push to phone**.
5. Tekan **Send test to phone**. Ponsel Anda seharusnya bergetar dalam beberapa detik.

### Lihat tanpa ponsel

Settings → Notifications → **See it on a phone** menampilkan layar kunci ponsel dengan contoh peringatan yang akan dikirim oleh sakelar Anda, dengan kata-kata aplikasi sendiri. Tidak ada yang dikirim. Tampilan persisnya bergantung pada ponsel; **Send test to phone** memeriksa ponsel yang sebenarnya.

### Pilih apa yang sampai ke ponsel Anda

- **Peristiwa mana.** Settings → Notifications punya satu baris untuk setiap jenis peristiwa, dengan satu sakelar untuk PC dan satu untuk ponsel.
- **Akun mana.** Buka sebuah akun → pengaturannya sendiri → **Alerts on**, untuk membisukan satu akun tanpa menyentuh yang lain.
- **Kapan.** **Quiet hours** menahan peringatan semalaman; **Do not disturb** menahan semuanya sampai Anda mematikannya.
- **Seberapa keras.** Setiap peristiwa punya prioritas dari 1 sampai 5. Aplikasi ntfy bisa memperlakukan prioritas tinggi secara berbeda, misalnya membiarkannya menembus mode jangan ganggu di ponsel Anda.

### Jaga kerahasiaannya

Nama channel panjang dan acak, dan berfungsi seperti kata sandi: **siapa pun yang tahu bisa membaca peringatan Anda**. Jangan posting tangkapan layar kodenya. Jika kode itu mungkin bocor, tekan **New topic** di Settings → Notifications lalu pindai kode yang baru.

Peringatan melewati layanan ntfy.sh di internet. Isinya adalah yang Anda lihat di peringatan: nama akun dan apa yang terjadi. Jika Anda tidak ingin memakai layanan publik, ntfy bisa dijalankan di server Anda sendiri; isi alamatnya di **ntfy server**.

### Peringatan ponsel: saat ada yang salah

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Tes tidak pernah sampai | Ponsel tidak berlangganan channel ini | Pindai kode lagi di aplikasi ntfy, dan periksa bahwa channel di daftar aplikasi sama dengan tautan yang tampil di PC. |
| Tes sampai, peringatan sungguhan tidak | Sakelar ponsel untuk peristiwa itu mati, atau peringatan akun mati | Settings → Notifications: nyalakan kolom ponsel untuk peristiwa yang Anda inginkan. Periksa **Alerts on** milik akun itu. |
| Tidak ada yang sampai pada jam tertentu | Quiet hours atau Do not disturb di TT HostKit | Settings → Notifications → **Quiet**. **Quiet** di bagian bawah sidebar menunjukkan apakah Do not disturb aktif. |
| Peringatan terlambat di Android | Ponsel menghemat baterai dengan menidurkan ntfy | Android Settings → Apps → ntfy → Battery → **Unrestricted**. Di ntfy, pengaturan channel juga bisa memakai "instant delivery". |
| Peringatan datang tanpa suara | Pengaturan notifikasi ponsel untuk ntfy | Phone Settings → Notifications → ntfy: izinkan suara. Di ntfy, periksa channel tidak dibisukan. |
| Tidak ada sama sekali, dan PC menampilkan "ntfy failed" di Logs | PC tidak bisa menjangkau server ntfy | Periksa internet PC. Jika Anda memakai VPN atau proxy, periksa apakah ntfy.sh diizinkan. |
| Peringatan berhenti setelah "New topic" | Ponsel masih mendengarkan channel lama | Pindai kode yang baru. Hapus channel lama di aplikasi ntfy. |

---

## Bagian 2. Aplikasi ponsel

Nyalakan dan ponsel Anda bisa membuka TT HostKit di browsernya: tanpa toko aplikasi, tanpa memasang apa pun, dan tidak ada yang dikirim ke internet. Ponsel Anda hanya berbicara dengan PC Anda sendiri.

Ini adalah **pendamping** aplikasi di PC Anda, bukan aplikasi terpisah dengan datanya sendiri. PC tetap yang memantau, merekam, dan menyimpan; pendamping adalah jendela ke sana. Karena ini halaman web yang disajikan PC Anda, **browser modern apa pun di jaringan rumah Anda bisa membukanya**: ponsel, tablet, laptop, atau PC lain.

### Yang bisa Anda lakukan di dalamnya

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | Isinya |
|---|---|
| **Home** | Siapa yang live sekarang, dengan jam berjalan. Tombol Check all, Pause, dan Quiet. Lalu bagian yang sama dengan Dashboard di PC, dalam urutan yang Anda pilih di sana dengan **Customise**: terekam dan terlewat, live terakhir dibanding biasanya, minggu ini, pendukung yang perlu diberi terima kasih, ruang tersisa, tren pengikut, aktivitas terbaru. |
| **Accounts** | Setiap akun yang Anda pantau. Buka satu untuk melihat tren pengikut, live, postingan terbaru, dan tiga sakelarnya: pantau, peringatan, rekam setiap live. Tambah akun dengan **+**. |
| **Replays** | Setiap live yang tersimpan. Buka satu untuk **memutar rekaman dengan chat, hadiah, dan battle bergulir selaras**. Ketuk baris chat, sorotan, atau tamu mana pun untuk melompatkan video ke sana. |
| **Insights** | Analitik dari PC: ringkasan, target, pemberian hadiah, pendukung, siapa yang perlu direbut kembali, waktu hadiah, battle, apa yang berhasil, durasi terbaik, performa tiap postingan, pertumbuhan postingan, waktu terbaik untuk memposting, daftar terima kasih, pendapatan per bulan, angka yang diimpor dari TikTok Studio, dan lainnya, untuk periode apa pun. |
| **More** | Semua aktivitas dengan pencarian, pencarian di seluruh akun dan orang, penyimpanan terpakai, gelap atau terang, bahasa, dan "Forget this phone". |

**Bahasa.** Aplikasi ponsel memakai bahasa aplikasi di PC, dan berubah bersamanya: pilih di PC pada Settings → General → **Language**. Agar satu ponsel memakai bahasa lain, buka **More → Language** di ponsel itu dan pilih satu; **Same as the PC** mengembalikannya. Hanya ponsel itu yang berubah, dan pilihannya disimpan di sana. Angka dan laporan yang dihitung di PC tetap dalam bahasa PC. English ada di urutan pertama dalam daftar dan selalu ditulis "English". Bahasa Arab dan Urdu ditata dari kanan ke kiri. Terjemahannya dibuat oleh mesin dan belum dibaca oleh penutur asli; chat, nama, dan nama hadiah ditampilkan sebagaimana dikirim TikTok.

Saat sebuah akun live, mengetuknya di Home membuka **live room**-nya: penonton, diamond, suka, dan hadiah saat berubah, pengirim hadiah teratas sejauh ini, chat saat masuk, serta tombol **Record** dan **Mark moment**.

### Yang Anda butuhkan

- TT HostKit 2.1 atau lebih baru, terbuka di PC Anda. Tautan untuk tiap pembantu, akses hanya lihat, dan catatan bersama memerlukan 2.2.
- Ponsel dan PC di **Wi-Fi atau jaringan rumah yang sama**.
- Browser modern apa pun: Chrome di Android, Safari di iPhone atau iPad, atau Edge, Chrome, atau Safari di komputer lain.

### Pasangkan ponsel Anda

1. Di PC: **Settings** → **Phone app** → nyalakan **Phone app**.
2. Jika Windows menampilkan kotak biru **Windows Defender Firewall**, centang **Private networks** dan tekan **Allow access**. Inilah yang membuat ponsel Anda bisa menjangkau PC; biarkan "Public networks" tidak dicentang.
3. Sebuah kode muncul di bagian atas halaman itu. Arahkan **kamera** ponsel Anda ke sana lalu ketuk tautan yang muncul.
4. TT HostKit terbuka di browser ponsel. Ponsel itu kini terpasang dan tetap terpasang.

Setiap ponsel dipasangkan sekali. Untuk memasangkan ponsel lain atau tablet, pindai kode yang sama di sana.

### Buka di tablet atau komputer lain

Tablet dipasangkan seperti ponsel: pindai kode dengan kameranya. Komputer tidak punya kamera untuk diarahkan, jadi pakai tautannya.

1. Di PC yang menjalankan TT HostKit: Settings → Phone app → **Copy link**.
2. Kirim tautan itu ke diri Anda sendiri, misalnya lewat email atau catatan yang hanya bisa Anda baca.
3. Di komputer lain, buka tautan itu di browsernya. Kini sudah terpasang, sama seperti ponsel.

Komputer lain itu harus berada di jaringan yang sama. Tautan itu memuat kunci pemasangan, jadi kirim hanya ke perangkat Anda sendiri. Di layar lebar, pendamping tetap berupa kolom rapi di tengah jendela.

### Coba dulu di PC

Settings → Phone app → **Try it on this PC** membuka aplikasi ponsel di jendela seukuran ponsel di komputer, dengan data Anda sendiri. Tidak perlu ponsel, jadi ini cara cepat untuk melihat fungsinya, dan untuk membedakan kerusakan di aplikasi dari kerusakan di jaringan: jika berfungsi di sini tetapi tidak di ponsel, penyebabnya Wi-Fi, firewall, atau VPN (lihat tabel di bawah).

Jendela ini memakai Edge atau Chrome jika terpasang, jika tidak browser biasa Anda.

### Taruh di layar utama

Setelah itu aplikasi terbuka layar penuh dari sebuah ikon, seperti aplikasi lain.

- **Android (Chrome):** ketuk **⋮** di kanan atas → **Add to Home screen**.
- **iPhone (Safari):** ketuk tombol **Share** → **Add to Home Screen**.

### Hanya lihat, atau lihat dan kendalikan

Settings → Phone app → **Let the phone make changes** (di bawah **Advanced** pada halaman itu).

- **Aktif:** ponsel bisa menjeda dan melanjutkan pemeriksaan, memeriksa sekarang, membisukan peringatan, memulai dan menghentikan rekaman, menandai momen, menambah akun, dan membalik tiga sakelar sebuah akun.
- **Nonaktif:** ponsel hanya bisa melihat.

Dalam kedua kasus, ponsel **tidak bisa menghapus apa pun**, tidak bisa mengubah pengaturan lain aplikasi, dan tidak bisa melihat file Anda: ponsel hanya diberi gambar dan video yang disimpan TT HostKit sendiri.

### Kirim satu rekaman ke ponsel

Di halaman **Recordings** di PC, tekan tiga titik pada sebuah rekaman → **Send to phone…** lalu pindai kodenya dengan ponsel terpasang di Wi-Fi yang sama. Rekaman diputar di sana, dan browser ponsel bisa menyimpannya. Kode itu tidak memuat kunci: ponsel yang belum terpasang diminta memasangkan diri dulu. Hanya rekaman dan klip yang bisa dikirim dengan cara ini.

### Bagikan ke pembantu: satu tautan untuk tiap orang

Kode di bagian atas Settings → Phone app adalah **milik Anda**. Jika orang lain membantu live Anda, jangan berikan kode Anda: beri masing-masing tautan sendiri, dengan nama mereka. Dengan begitu Anda bisa melihat siapa yang terhubung, membiarkan sebagian hanya melihat, dan menghentikan satu orang tanpa mengganggu yang lain.

![Settings, Phone app: orang yang bisa terhubung, masing-masing dengan aksesnya sendiri](images/dark_phone_people.png)

![Aplikasi ponsel untuk pembantu yang hanya bisa melihat](images/phone_view_only.png)

**Tambah seseorang**

1. Di PC: Settings → Phone app → **People who can connect**.
2. Ketik nama mereka, pilih **Full access** atau **View only**, lalu tekan **Add a person**.
3. Sebuah kode dan tautan muncul, **sekali saja**. Mereka memindai kodenya dengan ponsel, atau Anda mengirimkan tautannya. Mereka harus berada di Wi-Fi yang sama dengan PC.

Aplikasi hanya menyimpan bentuk teracak dari kunci tiap orang, sehingga tautan tidak bisa ditampilkan untuk kedua kalinya. Jika hilang, tekan **New link** di samping nama mereka; tautan lama berhenti berfungsi seketika.

**Yang bisa dilakukan tiap jenis orang**

| | Anda (kode Anda sendiri) | Full access | View only |
|---|---|---|---|
| Melihat siapa yang live, putar ulang, chat, pengirim hadiah, pendukung, analitik, aktivitas | Ya | Ya | Ya |
| Membaca catatan serah terima pada sebuah akun | Ya | Ya | Ya |
| Membaca catatan tentang penonton | Hanya jika Anda menyalakannya | Hanya jika Anda menyalakannya | Hanya jika Anda menyalakannya |
| Menjeda, memeriksa sekarang, membisukan peringatan, merekam, menandai momen, menambah akun, membalik sakelar akun | Ya | Ya | **Tidak** |
| Menulis catatan serah terima, dan catatan tentang penonton setelah dibagikan | Ya | Ya | Tidak, kecuali Anda mengizinkan |
| Menghapus apa pun, mengubah pengaturan lain, melihat file Anda, menambah atau menghapus orang | Tidak. Itu dilakukan di PC | Tidak | Tidak |

Orang dengan akses hanya lihat melihat **View only** di bagian atas setiap layar, dan tombol yang mengubah sesuatu tidak ada. Aturan ini dijaga oleh PC, bukan oleh halaman: perubahan yang dikirim dari ponsel hanya lihat ditolak apa pun yang ditampilkan ponsel itu. Mematikan **Let the phone make changes** menghentikan setiap perubahan dari setiap ponsel, termasuk ponsel Anda, dan itu mencakup menulis catatan. Ponsel Anda kemudian menyatakan di bawah **More** bahwa perubahan dari ponsel dimatikan di PC.

Layar tiap orang menyebutkan siapa mereka: **More** → **Signed in as Maya · view only**.

**Ubah atau hapus seseorang**

- **Ubah aksesnya:** pilih Full access atau View only di samping nama mereka. Berlaku pada ketukan mereka berikutnya.
- **Beri tautan baru:** **New link**. Tautan yang mereka punya berhenti berfungsi seketika.
- **Hapus mereka:** ikon tempat sampah di samping nama mereka, lalu **Remove**. Tautan mereka berhenti berfungsi dan ponsel yang sedang mereka buka diputus dalam hitungan detik. Catatan yang mereka tulis tetap disimpan, dengan nama mereka. Tidak ada orang lain yang terpengaruh.

**New key** (di samping kode Anda sendiri) hanya mengubah kode Anda sendiri. Ini tidak menghapus orang di daftar: hapus mereka di sana.

Daftar menunjukkan kapan tiap orang terakhir terhubung. Arahkan penunjuk ke baris itu untuk melihat alamat di jaringan Anda tempat mereka terhubung.

### Catatan yang dibagikan tim Anda

Ada dua jenis catatan, dan keduanya dibagikan dengan cara berbeda.

- **Catatan serah terima** untuk tim. Semua yang terpasang bisa membacanya, selalu.
- **Catatan tentang penonton** tetap di PC. Tidak ada ponsel yang bisa membaca atau menulisnya sampai Anda menyalakan **Show notes about viewers in the phone app**. Ini nonaktif secara bawaan, agar catatan yang Anda tulis untuk mata Anda sendiri tidak terlihat oleh pembantu secara tidak sengaja.

**Catatan tentang penonton.** Setelah Anda menyalakannya, buka seorang pendukung di aplikasi ponsel (sebuah akun → **Supporters** → seseorang) untuk membaca catatan tentang mereka, dan menulisnya jika Anda boleh: ulang tahun, apa yang mereka suka, apa yang dijanjikan. Ini catatan yang sama dengan yang ditampilkan aplikasi di PC saat Anda membuka pendukung itu, dan PC menyebutkan jenisnya: "Private note (only on this PC)" atau catatan yang bisa dibaca orang yang terpasang. Di bawahnya tertera siapa yang terakhir mengubahnya dan kapan, misalnya "Last edited by Maya, 2 h ago", dan **History** mencantumkan setiap versi sebelumnya. Pensil kecil di samping nama di daftar Supporters berarti orang itu punya catatan.

Jika dua orang mengubah catatan yang sama pada saat yang sama, penyimpanan yang terakhir yang ditampilkan. Teks sebelumnya **tidak hilang**: ada di History, dan orang yang menyimpan kedua diberi tahu bahwa catatan berubah saat mereka menulis. Di PC aplikasi bertanya dulu: jika seseorang mengubah catatan tentang penonton saat Anda membukanya, aplikasi menampilkan catatan mereka dan catatan Anda dan tidak ada yang disimpan sampai Anda memilih **Keep theirs**, **Keep mine**, atau **Go back** untuk melanjutkan mengedit.

**Catatan serah terima pada sebuah akun.** Catatan singkat "untuk siapa pun yang bertugas berikutnya", di bagian atas layar akun itu: apa yang direncanakan, apa yang perlu diwaspadai. Semua yang terpasang bisa membacanya, apa pun yang dikatakan sakelar catatan penonton. Di PC, catatan ini ada di bagian atas Overview akun. Ia punya baris "last edited by" dan History yang sama.

Catatan berupa teks biasa, hingga 2.000 karakter untuk penonton dan 500 untuk catatan serah terima.

Dua sakelar di Settings → Phone app → **Notes** (di bawah **Advanced** pada halaman itu):

- **Show notes about viewers in the phone app.** Nonaktif secara bawaan: catatan tentang penonton tetap di PC, dan tidak ada ponsel terpasang yang bisa membaca atau menulisnya. Nyalakan dan semua yang terpasang bisa membacanya di halaman pendukung. Baca catatan Anda dulu: apa pun yang ditulis hanya untuk mata Anda akan terlihat oleh pembantu Anda.
- **View-only people may write notes.** Nonaktif secara bawaan. Nyalakan agar orang yang hanya bisa melihat dapat menulis catatan serah terima dan, saat dibagikan, catatan tentang penonton. Mereka tetap tidak bisa mengubah hal lain.

### Siapa bisa melihat apa

Dikatakan terus terang, agar tidak ada kejutan:

- **Siapa pun yang Anda pasangkan**, dengan kode Anda atau tautan mereka sendiri, melihat yang disimpan aplikasi tentang akun yang Anda pantau: live, chat, hadiah, pendukung, rekaman, postingan, analitik, aktivitas, berapa ruang disk terpakai, dan catatan serah terima. View only membatasi apa yang bisa **diubah** seseorang, bukan apa yang bisa **dilihat**.
- **Catatan tentang penonton** tidak dilihat siapa pun di ponsel sampai Anda menyalakan "Show notes about viewers in the phone app". Setelah menyala, semua yang terpasang melihatnya.
- **Nama seseorang** ditampilkan di samping catatan yang mereka tulis, kepada semua yang terpasang.
- **Anda**, di PC, melihat nama tiap orang, aksesnya, kapan terakhir terhubung, dan alamat di jaringan Anda tempat mereka terhubung. Tidak ada hal lain tentang ponsel mereka yang dicatat.
- **Tidak ada orang di luar jaringan Anda** yang melihat apa pun. Aplikasi ponsel hanya menjawab perangkat di jaringan yang sama dengan PC, dan tidak ada isinya yang dikirim ke internet. Pembantu di rumah lain tidak bisa memakainya; untuk mereka, pakai peringatan ponsel atau peringatan tim di Settings → Notifications.
- **Menghapus seseorang** atas permintaan (datanya, dari PC) juga menghapus catatan tentang mereka dan setiap versi sebelumnya.

### Bagaimana ini dijaga tetap aman

- Ini **nonaktif** sampai Anda menyalakannya.
- Ini hanya menjawab perangkat di jaringan PC ini sendiri. Pemanggil dari internet, atau dari sisi lain VPN, ditolak apa pun kunci yang dipegangnya.
- Tidak ada yang terbuka tanpa **kunci pemasangan**, yang ada di dalam kode yang Anda pindai. Perlakukan foto kode itu seperti kata sandi.
- Kuncinya jauh terlalu panjang untuk ditebak. Setelah sepuluh kunci salah dari satu alamat di jaringan Anda dalam sepuluh menit, alamat itu diminta menunggu sepuluh menit; kunci yang benar tetap berfungsi seketika, jadi tidak ada yang bisa mengunci Anda di luar.
- Untuk melepas pasangan satu ponsel: di ponsel itu, **More** → **Forget this phone**.
- Untuk melepas pasangan semua ponsel yang memakai **kode Anda sendiri** sekaligus: di PC, Settings → Phone app → **New key**. Ponsel yang sedang terhubung saat itu diputus dalam hitungan detik. Lalu pindai kode baru di ponsel yang masih Anda inginkan.
- Untuk menghentikan orang yang Anda tambahkan: Settings → Phone app → **People who can connect** → ikon tempat sampah di samping nama mereka. Mereka diputus dalam hitungan detik. Kunci tiap orang adalah milik mereka sendiri, dan hanya bentuk teracaknya yang disimpan di PC.
- Untuk menghentikan semua orang sekaligus: matikan **Phone app**.

Satu hal yang perlu diketahui: di dalam jaringan rumah Anda, koneksinya tidak dienkripsi, sama seperti printer atau TV pintar. Pakai di jaringan yang Anda percaya. Jangan menyalakannya saat PC berada di Wi-Fi publik seperti kafe atau hotel.

### Aplikasi ponsel: saat ada yang salah

| Yang Anda lihat | Penyebab | Yang harus dilakukan |
|---|---|---|
| Halaman tidak pernah dimuat ("site can't be reached") | Ponsel dan PC tidak berada di jaringan yang sama | Pindahkan ponsel ke Wi-Fi yang sama dengan PC. Data seluler tidak akan berfungsi. Jaringan Wi-Fi **tamu** biasanya tidak bisa menjangkau perangkat lain: pakai yang utama. |
| Tidak pernah dimuat, dan keduanya di Wi-Fi yang sama | Windows Firewall memblokirnya | Di PC: Start → ketik **Allow an app through Windows Firewall** → Change settings → cari **Python** (TT HostKit berjalan di atasnya) → centang **Private** → OK. Lalu coba lagi. |
| Tidak pernah dimuat, dan firewall sudah mengizinkan | VPN di PC memutusnya dari jaringan rumah | Di aplikasi VPN, nyalakan "allow local network access" (mungkin bernama LAN access atau split tunnelling). Tanpa itu, VPN menyembunyikan PC dari ponsel Anda. |
| Tadinya berfungsi, sekarang tidak dimuat | PC tertidur, TT HostKit ditutup, atau router memberi PC alamat baru | Bangunkan PC dan buka TT HostKit. Jika masih gagal, pindai kode lagi: alamat di dalamnya selalu yang terbaru. |
| Halaman "Pair this phone" muncul | Ponsel ini tidak punya kunci, atau kuncinya diubah dengan **New key** | Pindai kode di Settings → Phone app lagi. |
| "That code is no longer valid" | Kode dipindai dari foto lama atau tautan lama | Pindai kode sebagaimana yang ada di layar PC sekarang. |
| "Too many wrong tries" | Sepuluh kunci salah datang dari ponsel ini, biasanya dari tautan lama | Pindai kode sebagaimana yang ada di layar PC sekarang. Kunci yang benar langsung berfungsi. |
| Settings menyatakan "could not start on this port" | Program lain memakai nomor port itu | Settings → Phone app → **Port**: coba 8788 atau 8790. Kodenya diperbarui sendiri; pindai lagi. |
| Tidak ada kode yang tampil | Aplikasi ponsel dimatikan | Nyalakan **Phone app** di halaman itu. |
| Putar ulang menampilkan chat tetapi "No recording for this live" | Live itu tidak direkam | Nyalakan **Record every live** untuk akun itu. Chat, hadiah, dan angka disimpan untuk setiap live yang diikuti aplikasi (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Disimpan sebagai MKV, yang tidak diputar ponsel | Settings → Live → **Recording format** → MP4. Rekaman yang dibuat sejak itu bisa diputar di ponsel. |
| Video hitam atau tidak mau mulai, di ponsel lama | Rekaman memakai format video lebih baru yang tidak bisa didekode ponsel | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, untuk rekaman yang dibuat sejak itu. Putar yang ini di PC. |
| Tombol seperti Record tidak ada | Kontrol dimatikan | Settings → Phone app → Advanced → **Let the phone make changes**. |
| "View only" ada di bagian atas, dan tombol tidak ada | Ponsel ini dipasangkan dengan tautan hanya lihat | Pemilik mengubahnya di PC: Settings → Phone app → People who can connect → **Full access** di samping nama Anda. |
| Pembantu tiba-tiba melihat "Pair this phone" | Mereka dihapus, atau diberi tautan baru | Kirimkan tautan baru, atau tambahkan lagi di People who can connect. |
| Tidak ada catatan di halaman pendukung | Catatan tentang penonton tetap di PC sampai Anda membagikannya | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Semua yang terpasang kemudian bisa membacanya. |
| "Too many wrong tries" hanya di ponsel pembantu | Ponsel itu terus membuka tautan lama | Beri mereka **New link**. Orang lain tidak terpengaruh: hitungannya disimpan untuk tiap alamat di jaringan Anda. |
| Live room menyatakan "not connected to this live's chat" | Aplikasi belum masuk ke ruang itu | Settings → Live → **Auto-connect to live chat**, atau buka live itu di penampil di PC. |
| Aplikasi ponsel memakai bahasa yang tidak bisa saya baca | Bahasa PC diubah, atau bahasa dipilih di ponsel ini | Di ponsel: **More** (tab terakhir) → buka daftar tarik-turun di layar itu → **English**. Letaknya dekat bagian atas daftar dan selalu ditulis "English". Untuk mengubah PC dan semua ponsel yang mengikutinya, lihat [Pemecahan masalah](troubleshooting.md#language). |
| Angka terlihat lama | Halaman berada di latar belakang | Buka lagi; halaman menyegarkan diri sendiri. Tarik ke bawah atau buka ulang tab jika tidak. |
| Tidak berfungsi saat jauh dari rumah | Memang dirancang begitu | Aplikasi ponsel untuk jaringan rumah Anda. Saat jauh dari rumah, pakai peringatan ponsel (Bagian 1). |

Masih buntu? Lihat [Pemecahan masalah](troubleshooting.md), atau [buka issue](https://github.com/tthostkit/tthostkit/issues/new/choose) berisi yang sudah Anda coba.

---

## Bagian 3. Privasi saat tim memakainya

TT HostKit menyimpan apa yang dilakukan orang lain di live publik: nama mereka, komentar mereka, hadiah mereka, dan rekaman tempat mereka muncul. Sendirian, itu tetap di PC Anda. Dengan tim, sebagian sampai ke orang lain. Bagian ini menjelaskan persisnya apa, dan cara menjaganya tetap rapi.

### Semua cara sesuatu sampai ke orang lain

| Yang Anda nyalakan atau lakukan | Apa yang keluar dari PC | Siapa yang kemudian bisa melihatnya | Cara menghentikannya |
|---|---|---|---|
| Aplikasi ponsel, dengan kode Anda sendiri | Tidak ada yang ke internet. Perangkat di jaringan Anda yang memegang kunci Anda bisa membaca yang disimpan aplikasi | Anda, di perangkat Anda sendiri | **New key** (hanya mengubah kode Anda sendiri; pembantu tetap punya tautan mereka), atau matikan aplikasi ponsel |
| Tautan untuk pembantu (full access atau view only) | Sama, untuk perangkat orang itu | Orang itu: live, chat, hadiah, pendukung, rekaman, postingan, analitik, aktivitas, catatan serah terima | Ikon tempat sampah di samping nama mereka |
| **Show notes about viewers in the phone app** (nonaktif secara bawaan) | Catatan Anda tentang penonton, ke perangkat yang terpasang | Semua yang terpasang, dengan nama penulis tiap catatan | Matikan lagi |
| Peringatan ponsel (ntfy) | Teks tiap peringatan, lewat layanan ntfy | Siapa pun yang tahu nama channel Anda | **New topic** |
| **Alerts for a team** (Discord atau Telegram) | Teks tiap peringatan yang Anda centang, dan tautannya jika ada. Tanpa gambar, tanpa file | Semua orang di channel atau chat itu, serta Discord atau Telegram sendiri | Matikan channelnya; hapus webhook atau cabut token bot |
| **Report** sebuah live, daftar terima kasih, daftar yang diekspor | File atau teks yang Anda kirim sendiri | Siapa pun yang Anda kirimi, dan siapa pun yang mereka teruskan | Tidak bisa ditarik kembali setelah terkirim |
| **Send to phone…** | Satu rekaman, ke ponsel terpasang di jaringan Anda | Orang yang memegang ponsel itu, yang bisa menyimpan filenya | Tidak bisa ditarik kembali setelah disimpan |
| **Move to another PC** | Satu file zip berisi database dan yang Anda centang | Siapa pun yang memegang file itu. Tidak ada kata sandinya | Hapus file setelah pemindahan |

Tidak ada yang di tabel ini aktif sampai Anda menyalakannya atau melakukannya. Aplikasi tidak punya server sendiri, dan tidak ada telemetri.

### Arti dan bukan arti view only

**View only** menghentikan seseorang mengubah hal: mereka tidak bisa menjeda, merekam, menandai momen, menambah akun, atau, kecuali Anda mengizinkan, menulis catatan. Ini tidak menyembunyikan apa pun. Pembantu hanya lihat membaca chat, hadiah, pendukung, dan analitik yang sama dengan Anda, termasuk angka uang. Jika seseorang tidak boleh melihatnya, jangan pasangkan; kirimi mereka laporan atau pakai peringatan tim.

### Yang bisa Anda, sebagai pemilik, lihat tentang pembantu

Nama tiap orang, aksesnya, kapan terakhir terhubung, dan alamat di jaringan Anda tempat mereka terhubung. Tidak ada hal lain tentang ponsel mereka yang dicatat. Nama mereka ditampilkan di samping catatan yang mereka tulis, kepada semua yang terpasang, dan tetap ada di catatan itu setelah Anda menghapus mereka.

### Apa disimpan di mana

- **Kunci pemasangan.** Aplikasi hanya menyimpan bentuk teracak dari kunci tiap pembantu, sehingga tautan tidak bisa ditampilkan dua kali. Kunci pemasangan Anda sendiri, serta kunci Discord dan Telegram, disimpan apa adanya di file pengaturan di PC: siapa pun yang bisa membuka akun Windows Anda bisa membacanya.
- **Di jaringan Anda** koneksi aplikasi ponsel tidak dienkripsi. Pakai di jaringan yang Anda percaya.
- **File untuk PC lain** tidak memuat daftar pembantu maupun kunci pemasangan apa pun. Mengimpor file membiarkan pemasangan di PC itu seperti semula, jadi di PC baru Anda menyalakan aplikasi ponsel dan menambahkan pembantu Anda lagi.

### Saat penonton meminta dihapus

Di PC, klik kanan orang itu → **Erase this person's data…**. Ini menghapus yang disimpan aplikasi tentang mereka, termasuk catatan Anda tentang mereka dan setiap versi sebelumnya, dan bisa mencegah mereka disimpan lagi. Ini tidak bisa menjangkau yang sudah keluar dari PC: laporan yang sudah dikirim ke seseorang, pesan Discord atau Telegram, rekaman yang disimpan di ponsel pembantu, file yang dibuat untuk PC lain. Minta orang yang memegangnya untuk menghapusnya. Rekaman, klip, dan screenshot yang menampilkan orang itu juga tidak berubah; hapus filenya jika harus dihilangkan. Detailnya ada di [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Praktik yang baik untuk tim

1. **Satu tautan per orang.** Jangan pernah membagikan kode Anda sendiri atau tautan satu pembantu ke orang kedua. Dengan begitu menghapus satu orang tidak mengganggu yang lain, dan setiap catatan membawa nama yang benar.
2. **Mulai dengan View only.** Beri Full access kepada orang yang benar-benar perlu menjeda, merekam, atau menambah akun.
3. **Baca catatan Anda sebelum membagikannya.** Nyalakan catatan tentang penonton hanya jika semua isinya pantas dibaca seluruh tim. Tulis catatan seolah penonton suatu hari mungkin meminta melihatnya.
4. **Hapus orang saat mereka keluar dari tim,** pada hari yang sama. Lihat "last connected" sesekali; hapus siapa pun yang tidak Anda kenal dan tekan **New key** untuk kode Anda sendiri.
5. **Simpan peringatan tim di channel privat.** Pakai channel Discord atau chat Telegram yang hanya berisi tim, dan centang hanya peringatan yang dibutuhkan tim. Peringatan bisa memuat nama atau kata penonton.
6. **Perlakukan tautan, kode, dan kunci seperti kata sandi.** Kirim tautan pemasangan langsung ke orangnya, jangan di grup. Jangan posting tangkapan layar halaman Phone app atau Notifications.
7. **Kirim laporan hanya ke host dan orang yang disebut host.** Laporan mencantumkan penonton dan apa yang diberikan masing-masing.
8. **Hapus yang hanya dibutuhkan sekali:** file yang dibuat untuk PC lain, rekaman yang dikirim ke ponsel, daftar yang diekspor.
9. **Rekaman orang lain adalah tanggung jawab Anda.** Boleh tidaknya Anda merekam, menyimpan, atau memposting live orang lain bergantung pada hukum di tempat Anda dan hak mereka. Sepakati di tim siapa boleh memposting apa, dan hapus rekaman saat orang di dalamnya memintanya.
10. **Hanya di jaringan yang Anda percaya.** Matikan aplikasi ponsel saat PC berada di Wi-Fi publik.
