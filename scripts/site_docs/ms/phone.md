# TT HostKit pada telefon anda

Ada dua perkara yang berasingan, dan anda boleh menggunakan salah satu atau kedua-duanya. [Bahagian 3](#part-3-privacy-when-a-team-uses-it) adalah untuk apabila orang lain membantu dengan live anda: siapa boleh lihat apa, dan amalan baik untuk pasukan.

| | Makluman telefon | Apl telefon |
|---|---|---|
| Apa itu | Mesej pada telefon anda sebaik sahaja sesuatu berlaku | Teman kepada aplikasi pada PC anda: TT HostKit sendiri, bersaiz telefon, dalam mana-mana pelayar |
| Gunakan untuk | "Nova is LIVE", siaran baharu, rakaman selesai | Mencari maklumat, memainkan semula live dengan sembangnya, pemberi hadiah, analitik, memulakan rakaman |
| Berfungsi di mana | Di mana-mana telefon anda ada internet | Di rumah, pada Wi-Fi yang sama dengan PC anda |
| Diperlukan pada telefon | Aplikasi **ntfy** percuma | Tiada apa untuk dipasang: hanya pelayar. Tablet atau komputer lain pun boleh |
| Diperlukan pada PC | TT HostKit sedang berjalan | TT HostKit sedang berjalan |
| Disediakan di | Settings → **Notifications** | Settings → **Phone app** |

PC melakukan semua kerja dalam kedua-dua kes. Jika PC dimatikan atau tidur, atau TT HostKit ditutup, tiada apa disemak dan tiada satu pun daripadanya mempunyai apa-apa untuk ditunjukkan.

---

## Bahagian 1. Makluman telefon

Makluman dihantar melalui **ntfy**, perkhidmatan pemberitahuan percuma. PC anda menyiarkan setiap makluman ke saluran peribadi, dan aplikasi ntfy pada telefon anda memaparkannya.

### Sediakannya

1. Pada telefon anda, pasang **ntfy** daripada Play Store (Android) atau App Store (iPhone).
2. Pada PC anda, buka TT HostKit → **Settings** → **Notifications**. Satu kod dipaparkan di bahagian atas.
3. Dalam aplikasi ntfy, ketik **+** dan imbas kod itu. Jika kamera telefon anda membuka laman web, ketik **Subscribe** pada laman itu.
4. Kembali pada PC, hidupkan **ntfy push to phone**.
5. Tekan **Send test to phone**. Telefon anda sepatutnya bergetar dalam beberapa saat.

### Lihat tanpa telefon

Settings → Notifications → **See it on a phone** menunjukkan skrin kunci telefon dengan contoh makluman yang akan dihantar oleh suis anda, dalam kata-kata aplikasi sendiri. Tiada apa dihantar. Rupa sebenar bergantung pada telefon; **Send test to phone** menyemak telefon sebenar.

### Pilih apa yang sampai ke telefon anda

- **Peristiwa mana.** Settings → Notifications mempunyai satu baris untuk setiap jenis peristiwa, dengan satu suis untuk PC dan satu untuk telefon.
- **Akaun mana.** Buka akaun → tetapannya sendiri → **Alerts on**, untuk mendiamkan satu akaun tanpa menyentuh yang lain.
- **Bila.** **Quiet hours** menahan makluman semalaman; **Do not disturb** menahan semuanya sehingga anda mematikannya.
- **Seberapa kuat.** Setiap peristiwa mempunyai keutamaan dari 1 hingga 5. Aplikasi ntfy boleh melayan keutamaan tinggi secara berbeza, contohnya membenarkannya melepasi jangan ganggu telefon anda sendiri.

### Rahsiakannya

Nama saluran itu panjang dan rawak, dan ia berfungsi seperti kata laluan: **sesiapa yang tahu nama itu boleh membaca makluman anda**. Jangan siarkan tangkapan skrin kod itu. Jika ia mungkin telah bocor, tekan **New topic** dalam Settings → Notifications dan imbas kod yang baharu.

Makluman melalui perkhidmatan ntfy.sh di internet. Ia mengandungi apa yang anda lihat dalam makluman: nama akaun dan apa yang berlaku. Jika anda lebih suka tidak menggunakan perkhidmatan awam, ntfy boleh dijalankan pada pelayan anda sendiri; letakkan alamatnya dalam **ntfy server**.

### Makluman telefon: apabila ada yang tidak kena

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Ujian tidak pernah sampai | Telefon tidak melanggan saluran ini | Imbas kod itu sekali lagi dalam aplikasi ntfy, dan semak saluran dalam senarai aplikasi sepadan dengan pautan yang ditunjukkan pada PC. |
| Ujian sampai, makluman sebenar tidak | Suis telefon bagi peristiwa itu dimatikan, atau makluman akaun dimatikan | Settings → Notifications: hidupkan lajur telefon untuk peristiwa yang anda mahu. Semak **Alerts on** akaun itu sendiri. |
| Tiada apa sampai pada masa tertentu | Quiet hours atau Do not disturb dalam TT HostKit | Settings → Notifications → **Quiet**. **Quiet** di bahagian bawah bar sisi menunjukkan sama ada Do not disturb dihidupkan. |
| Makluman sampai lewat pada Android | Telefon menjimatkan bateri dengan menidurkan ntfy | Android Settings → Apps → ntfy → Battery → **Unrestricted**. Dalam ntfy, tetapan saluran juga boleh menggunakan "instant delivery". |
| Makluman sampai tanpa bunyi | Tetapan pemberitahuan telefon untuk ntfy | Phone Settings → Notifications → ntfy: benarkan bunyi. Dalam ntfy, semak saluran tidak dibisukan. |
| Tiada apa langsung, dan PC menunjukkan "ntfy failed" dalam Logs | PC tidak dapat mencapai pelayan ntfy | Semak internet PC. Jika anda menggunakan VPN atau proksi, semak ia membenarkan ntfy.sh. |
| Makluman berhenti selepas "New topic" | Telefon masih mendengar saluran lama | Imbas kod yang baharu. Buang saluran lama dalam aplikasi ntfy. |

---

## Bahagian 2. Apl telefon

Hidupkannya dan telefon anda boleh membuka TT HostKit dalam pelayarnya: tanpa kedai aplikasi, tiada apa untuk dipasang, dan tiada apa dihantar ke internet. Telefon anda hanya bercakap dengan PC anda sendiri.

Ia adalah **teman** kepada aplikasi pada PC anda, bukan aplikasi berasingan dengan datanya sendiri. PC masih melakukan pemantauan, perakaman dan penyimpanan; teman ini hanyalah tetingkap kepadanya. Oleh kerana ia ialah halaman web yang disediakan oleh PC anda, **mana-mana pelayar moden pada rangkaian rumah anda boleh membukanya**: telefon, tablet, komputer riba atau PC lain.

### Apa yang boleh anda lakukan di dalamnya

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | Apa yang ada |
|---|---|
| **Home** | Siapa yang sedang live, dengan jam yang berjalan. Butang Check all, Pause dan Quiet. Kemudian bahagian yang sama seperti Dashboard pada PC, dalam susunan yang anda pilih di sana dengan **Customise**: dirakam dan terlepas, live terakhir berbanding kebiasaan, minggu ini, penyokong untuk diucapkan terima kasih, ruang yang tinggal, aliran pengikut, aktiviti terkini. |
| **Accounts** | Setiap akaun yang anda pantau. Buka satu untuk aliran pengikutnya, live, siaran terkini dan tiga suisnya: pantau, makluman, rakam setiap live. Tambah akaun dengan **+**. |
| **Replays** | Setiap live yang disimpan. Buka satu untuk **memainkan rakaman dengan sembang, hadiah dan battle bergulir seiring**. Ketik mana-mana baris sembang, sorotan atau tetamu untuk melompat video ke situ. |
| **Insights** | Analitik daripada PC: gambaran keseluruhan, sasaran, pemberian hadiah, penyokong, siapa untuk dipujuk kembali, masa hadiah, battle, apa yang berkesan, tempoh terbaik, prestasi setiap siaran, pertumbuhan siaran, masa terbaik untuk menyiarkan, senarai terima kasih, pendapatan mengikut bulan, angka yang diimport daripada TikTok Studio dan banyak lagi, untuk mana-mana tempoh. |
| **More** | Semua aktiviti dengan carian, carian merentas akaun dan orang, storan yang digunakan, gelap atau cerah, bahasa, dan "Forget this phone". |

**Bahasa.** Apl telefon menggunakan bahasa aplikasi pada PC, dan berubah bersamanya: pilihnya pada PC di bawah Settings → General → **Language**. Untuk satu telefon menggunakan bahasa lain, buka **More → Language** pada telefon itu dan pilih satu; **Same as the PC** kembali semula. Hanya telefon itu yang berubah, dan pilihan itu disimpan padanya. Angka dan laporan yang dikira pada PC kekal dalam bahasa PC. English berada di bahagian pertama senarai dan sentiasa ditulis "English". Bahasa Arab dan Urdu disusun dari kanan ke kiri. Terjemahan dibuat oleh mesin dan belum dibaca oleh penutur asli; sembang, nama dan nama hadiah dipaparkan seperti yang dihantar oleh TikTok.

Apabila sesebuah akaun live, mengetiknya pada Home membuka **live room**nya: penonton, diamond, suka dan hadiah semasa ia berubah, pemberi hadiah teratas setakat ini, sembang semasa ia tiba, dan butang untuk **Record** dan **Mark moment**.

### Apa yang anda perlukan

- TT HostKit 2.1 atau lebih baharu, dibuka pada PC anda. Pautan untuk setiap pembantu, akses lihat sahaja dan nota yang dikongsi memerlukan 2.2.
- Telefon dan PC pada **Wi-Fi atau rangkaian rumah yang sama**.
- Mana-mana pelayar moden: Chrome pada Android, Safari pada iPhone atau iPad, atau Edge, Chrome atau Safari pada komputer lain.

### Pasangkan telefon anda

1. Pada PC: **Settings** → **Phone app** → hidupkan **Phone app**.
2. Jika Windows menunjukkan kotak biru **Windows Defender Firewall**, tandakan **Private networks** dan tekan **Allow access**. Inilah yang membolehkan telefon anda sampai ke PC; biarkan "Public networks" tidak ditandakan.
3. Satu kod muncul di bahagian atas halaman itu. Halakan **kamera** telefon anda ke arahnya dan ketik pautan yang timbul.
4. TT HostKit dibuka dalam pelayar telefon. Telefon itu kini dipasangkan dan kekal dipasangkan.

Setiap telefon dipasangkan sekali. Untuk memasangkan telefon lain atau tablet, imbas kod yang sama padanya.

### Buka pada tablet atau komputer lain

Tablet dipasangkan seperti telefon: imbas kod dengan kameranya. Komputer tidak mempunyai kamera untuk dihalakan, jadi gunakan pautan.

1. Pada PC yang menjalankan TT HostKit: Settings → Phone app → **Copy link**.
2. Hantar pautan itu kepada diri anda, contohnya dalam e-mel atau nota yang hanya anda boleh baca.
3. Pada komputer lain, buka pautan dalam pelayarnya. Ia kini dipasangkan, sama seperti telefon.

Komputer lain mesti berada pada rangkaian yang sama. Pautan itu mengandungi kunci pemasangan, jadi hantar hanya kepada peranti anda sendiri. Pada skrin lebar, teman kekal sebagai lajur kemas di tengah tetingkap.

### Cuba pada PC dahulu

Settings → Phone app → **Try it on this PC** membuka apl telefon dalam tetingkap bersaiz telefon pada komputer, dengan data anda sendiri. Tiada telefon diperlukan, jadi ia cara pantas untuk melihat apa yang ia lakukan, dan untuk membezakan kerosakan dalam aplikasi daripada kerosakan dalam rangkaian: jika ia berfungsi di sini tetapi tidak pada telefon, puncanya ialah Wi-Fi, firewall atau VPN (lihat jadual di bawah).

Tetingkap itu menggunakan Edge atau Chrome jika ada dipasang, jika tidak pelayar biasa anda.

### Letakkan pada skrin utama anda

Ia kemudian dibuka skrin penuh daripada ikon, seperti aplikasi lain.

- **Android (Chrome):** ketik **⋮** di bahagian atas kanan → **Add to Home screen**.
- **iPhone (Safari):** ketik butang **Share** → **Add to Home Screen**.

### Lihat sahaja, atau lihat dan kawal

Settings → Phone app → **Let the phone make changes** (di bawah **Advanced** pada halaman itu).

- **On:** telefon boleh menjeda dan menyambung semakan, menyemak sekarang, mendiamkan makluman, memulakan dan menghentikan rakaman, menandakan detik, menambah akaun dan menukar tiga suis sesebuah akaun.
- **Off:** telefon hanya boleh melihat.

Dalam kedua-dua kes, telefon **tidak boleh memadam apa-apa**, tidak boleh mengubah tetapan lain aplikasi, dan tidak boleh melihat fail anda: ia hanya diberi gambar dan video yang disimpan oleh TT HostKit sendiri.

### Hantar satu rakaman ke telefon

Pada halaman **Recordings** PC, tekan tiga titik pada rakaman → **Send to phone…** dan imbas kod dengan telefon yang dipasangkan pada Wi-Fi yang sama. Rakaman dimainkan di sana, dan pelayar telefon boleh menyimpannya. Kod itu tidak mengandungi kunci: telefon yang tidak dipasangkan diminta memasangkan dahulu. Hanya rakaman dan klip boleh dihantar dengan cara ini.

### Kongsi dengan pembantu: satu pautan untuk setiap orang

Kod di bahagian atas Settings → Phone app ialah **milik anda**. Jika orang lain membantu dengan live, jangan serahkan kod anda kepada mereka: beri setiap orang pautan mereka sendiri, dengan nama mereka padanya. Dengan itu anda boleh melihat siapa yang disambungkan, membenarkan sebahagian hanya melihat, dan menghentikan seorang tanpa mengganggu orang lain.

![Settings, Phone app: orang yang boleh menyambung, masing-masing dengan akses sendiri](images/dark_phone_people.png)

![Apl telefon untuk pembantu yang hanya boleh melihat](images/phone_view_only.png)

**Tambah seseorang**

1. Pada PC: Settings → Phone app → **People who can connect**.
2. Taip nama mereka, pilih **Full access** atau **View only**, dan tekan **Add a person**.
3. Kod dan pautan muncul, **sekali sahaja**. Mereka mengimbas kod dengan telefon mereka, atau anda hantar pautan kepada mereka. Mereka mesti berada pada Wi-Fi yang sama dengan PC.

Aplikasi hanya menyimpan bentuk kunci setiap orang yang diacak, jadi pautan tidak boleh ditunjukkan kali kedua. Jika ia hilang, tekan **New link** di sebelah nama mereka; pautan lama berhenti berfungsi serta-merta.

**Apa yang boleh dilakukan oleh setiap jenis orang**

| | Anda (kod anda sendiri) | Full access | View only |
|---|---|---|---|
| Lihat siapa yang live, main semula, sembang, pemberi hadiah, penyokong, analitik, aktiviti | Ya | Ya | Ya |
| Baca nota serah tugas pada akaun | Ya | Ya | Ya |
| Baca nota tentang penonton | Hanya jika anda menghidupkannya | Hanya jika anda menghidupkannya | Hanya jika anda menghidupkannya |
| Jeda, semak sekarang, diamkan makluman, rakam, tandakan detik, tambah akaun, tukar suis akaun | Ya | Ya | **Tidak** |
| Tulis nota serah tugas, dan nota tentang penonton apabila ia dikongsi | Ya | Ya | Tidak, kecuali anda membenarkannya |
| Padam apa-apa, ubah tetapan lain, lihat fail anda, tambah atau buang orang | Tidak. Itu dilakukan pada PC | Tidak | Tidak |

Orang yang hanya boleh melihat nampak **View only** di bahagian atas setiap skrin, dan butang yang mengubah sesuatu tiada. Peraturan ini dikekalkan oleh PC, bukan oleh halaman: perubahan yang dihantar daripada telefon lihat sahaja ditolak walau apa pun yang telefon itu tunjukkan. Mematikan **Let the phone make changes** menghentikan setiap perubahan daripada setiap telefon, termasuk telefon anda, dan itu meliputi penulisan nota. Telefon anda sendiri kemudian menyatakan di bawah **More** bahawa perubahan daripada telefon dimatikan pada PC.

Skrin setiap orang menyatakan siapa mereka: **More** → **Signed in as Maya · view only**.

**Ubah atau buang seseorang**

- **Ubah akses mereka:** pilih Full access atau View only di sebelah nama mereka. Ia berkuat kuasa pada ketikan mereka yang seterusnya.
- **Beri mereka pautan baharu:** **New link**. Pautan yang mereka ada berhenti berfungsi serta-merta.
- **Buang mereka:** tong sampah di sebelah nama mereka, kemudian **Remove**. Pautan mereka berhenti berfungsi dan telefon yang mereka buka diputuskan dalam beberapa saat. Nota yang mereka tulis disimpan, dengan nama mereka. Tiada orang lain terjejas.

**New key** (di sebelah kod anda sendiri) hanya mengubah kod anda sendiri. Ia tidak membuang orang dalam senarai: buang mereka di sana.

Senarai menunjukkan bila setiap orang terakhir menyambung. Tuding pada baris itu untuk melihat alamat pada rangkaian anda tempat ia datang.

### Nota yang dikongsi pasukan anda

Ada dua jenis nota, dan ia dikongsi dengan cara yang berbeza.

- **Nota serah tugas** adalah untuk pasukan. Semua yang dipasangkan boleh membacanya, sentiasa.
- **Nota tentang penonton** kekal pada PC. Tiada telefon boleh membaca atau menulisnya sehingga anda menghidupkan **Show notes about viewers in the phone app**. Ia dimatikan secara lalai, supaya nota yang anda tulis untuk mata anda sendiri tidak dipaparkan kepada pembantu secara tidak sengaja.

**Nota tentang penonton.** Setelah anda menghidupkannya, buka seorang penyokong dalam apl telefon (akaun → **Supporters** → seseorang) untuk membaca nota tentang mereka, dan menulisnya jika dibenarkan: hari lahir, apa yang mereka suka, apa yang dijanjikan. Ia nota yang sama yang dipaparkan oleh aplikasi pada PC apabila anda membuka penyokong itu, dan PC menyatakan yang mana satu: "Private note (only on this PC)" atau nota yang boleh dibaca oleh orang yang dipasangkan. Di bawahnya ialah siapa yang terakhir mengubahnya dan bila, contohnya "Last edited by Maya, 2 h ago", dan **History** menyenaraikan setiap versi terdahulu. Pensel kecil di sebelah nama dalam senarai Supporters bermaksud orang itu mempunyai nota.

Jika dua orang mengubah nota yang sama pada masa yang sama, simpanan yang kemudian ialah yang dipaparkan. Teks yang terdahulu **tidak hilang**: ia ada dalam History, dan orang yang menyimpan kedua diberitahu bahawa nota telah berubah semasa mereka menulis. Pada PC, aplikasi bertanya dahulu: jika seseorang mengubah nota tentang penonton semasa anda membukanya, ia menunjukkan nota mereka dan nota anda dan tiada apa disimpan sehingga anda memilih **Keep theirs**, **Keep mine** atau **Go back** untuk terus menyunting.

**Nota serah tugas pada akaun.** Nota ringkas "untuk sesiapa yang bertugas seterusnya", di bahagian atas skrin akaun itu: apa yang dirancang, apa yang perlu diperhatikan. Semua yang dipasangkan boleh membacanya, walau apa pun yang suis nota penonton katakan. Pada PC ia berada di bahagian atas Overview akaun. Ia mempunyai baris "last edited by" dan History yang sama.

Nota ialah teks biasa, sehingga 2,000 aksara untuk penonton dan 500 untuk nota serah tugas.

Dua suis dalam Settings → Phone app → **Notes** (di bawah **Advanced** pada halaman itu):

- **Show notes about viewers in the phone app.** Dimatikan secara lalai: nota tentang penonton kekal pada PC, dan tiada telefon yang dipasangkan boleh membaca atau menulisnya. Hidupkan dan semua yang dipasangkan boleh membacanya pada halaman penyokong. Baca nota anda dahulu: apa-apa yang ditulis untuk mata anda sahaja akan dilihat oleh pembantu anda.
- **View-only people may write notes.** Dimatikan secara lalai. Hidupkan untuk membenarkan orang yang hanya boleh melihat menulis nota serah tugas dan, apabila ia dikongsi, nota tentang penonton. Mereka masih tidak boleh mengubah apa-apa yang lain.

### Siapa boleh lihat apa

Dinyatakan dengan jelas, supaya tiada kejutan:

- **Sesiapa yang anda pasangkan**, dengan kod anda atau pautan mereka sendiri, melihat apa yang aplikasi telah simpan tentang akaun yang anda pantau: live, sembang, hadiah, penyokong, rakaman, siaran, analitik, aktiviti, berapa banyak ruang cakera digunakan, dan nota serah tugas. View only mengehadkan apa yang seseorang boleh **ubah**, bukan apa yang mereka boleh **lihat**.
- **Nota tentang penonton** tidak dilihat oleh sesiapa pada telefon sehingga anda menghidupkan "Show notes about viewers in the phone app". Setelah dihidupkan, semua yang dipasangkan melihatnya.
- **Nama seseorang** dipaparkan di sebelah nota yang mereka tulis, kepada semua yang dipasangkan.
- **Anda**, pada PC, melihat nama setiap orang, akses mereka, bila mereka terakhir menyambung dan alamat pada rangkaian anda tempat mereka menyambung. Tiada apa lagi tentang telefon mereka direkodkan.
- **Tiada sesiapa di luar rangkaian anda** melihat apa-apa. Apl telefon hanya menjawab peranti pada rangkaian yang sama dengan PC, dan tiada apa di dalamnya dihantar ke internet. Pembantu di rumah lain tidak boleh menggunakannya; untuk mereka, gunakan makluman telefon atau makluman pasukan dalam Settings → Notifications.
- **Memadam seseorang** atas permintaan (datanya, daripada PC) juga membuang nota tentang mereka dan setiap versi terdahulunya.

### Bagaimana ia dipastikan selamat

- Ia **dimatikan** sehingga anda menghidupkannya.
- Ia hanya menjawab peranti pada rangkaian PC ini sendiri. Pemanggil dari internet, atau dari seberang VPN, ditolak walau kunci apa pun yang dipegangnya.
- Tiada apa dibuka tanpa **kunci pemasangan**, yang berada di dalam kod yang anda imbas. Layan gambar kod itu seperti kata laluan.
- Kunci itu terlalu panjang untuk ditekaan. Selepas sepuluh kunci salah daripada satu alamat pada rangkaian anda dalam sepuluh minit, alamat itu disuruh menunggu sepuluh minit; kunci yang betul masih berfungsi serta-merta, jadi tiada sesiapa boleh mengunci anda.
- Untuk menyahpasang satu telefon: pada telefon itu, **More** → **Forget this phone**.
- Untuk menyahpasang setiap telefon yang menggunakan **kod anda sendiri** sekali gus: pada PC, Settings → Phone app → **New key**. Telefon yang disambungkan pada saat itu diputuskan dalam beberapa saat. Kemudian imbas kod baharu pada telefon yang masih anda mahu.
- Untuk menghentikan orang yang anda tambah: Settings → Phone app → **People who can connect** → tong sampah di sebelah nama mereka. Mereka diputuskan dalam beberapa saat. Kunci setiap orang adalah milik mereka sendiri, dan hanya bentuk yang diacak disimpan pada PC.
- Untuk menghentikan semua orang sekali gus: matikan **Phone app**.

Satu perkara untuk diketahui: dalam rangkaian rumah anda sambungan tidak disulitkan, sama seperti pencetak atau TV pintar. Gunakannya pada rangkaian yang anda percayai. Jangan hidupkannya semasa PC berada pada Wi-Fi awam seperti kafe atau hotel.

### Apl telefon: apabila ada yang tidak kena

| Apa yang anda lihat | Sebab | Apa yang perlu dilakukan |
|---|---|---|
| Halaman tidak pernah dimuatkan ("site can't be reached") | Telefon dan PC tidak berada pada rangkaian yang sama | Letakkan telefon pada Wi-Fi yang sama dengan PC. Data mudah alih tidak akan berfungsi. Rangkaian Wi-Fi **tetamu** biasanya tidak dapat mencapai peranti lain: gunakan yang utama. |
| Ia tidak pernah dimuatkan, dan kedua-duanya pada Wi-Fi yang sama | Windows Firewall menyekatnya | Pada PC: Start → taip **Allow an app through Windows Firewall** → Change settings → cari **Python** (TT HostKit berjalan padanya) → tandakan **Private** → OK. Kemudian cuba lagi. |
| Ia tidak pernah dimuatkan, dan firewall sudah dibenarkan | VPN pada PC memutuskannya daripada rangkaian rumah | Dalam aplikasi VPN, hidupkan "allow local network access" (ia mungkin dipanggil LAN access atau split tunnelling). Tanpa itu, VPN menyembunyikan PC daripada telefon anda. |
| Ia pernah berfungsi, dan kini tidak dimuatkan | PC tidur, TT HostKit ditutup, atau penghala memberi PC alamat baharu | Bangunkan PC dan buka TT HostKit. Jika masih gagal, imbas kod sekali lagi: alamat di dalamnya sentiasa yang semasa. |
| Halaman "Pair this phone" muncul | Telefon ini tiada kunci, atau kunci diubah dengan **New key** | Imbas kod dalam Settings → Phone app sekali lagi. |
| "That code is no longer valid" | Kod diimbas daripada gambar lama atau pautan lama | Imbas kod seperti yang ada pada skrin PC sekarang. |
| "Too many wrong tries" | Sepuluh kunci salah datang daripada telefon ini, biasanya daripada pautan lama | Imbas kod seperti yang ada pada skrin PC sekarang. Kunci yang betul berfungsi serta-merta. |
| Settings menyatakan "could not start on this port" | Program lain menggunakan nombor port itu | Settings → Phone app → **Port**: cuba 8788 atau 8790. Kod dikemas kini sendiri; imbas sekali lagi. |
| Tiada kod dipaparkan | Apl telefon dimatikan | Hidupkan **Phone app** pada halaman itu. |
| Main semula menunjukkan sembang tetapi "No recording for this live" | Live itu tidak dirakam | Hidupkan **Record every live** untuk akaun itu. Sembang, hadiah dan angka disimpan untuk setiap live yang disertai aplikasi (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Ia disimpan sebagai MKV, yang tidak dimainkan oleh telefon | Settings → Live → **Recording format** → MP4. Rakaman yang dibuat selepas itu dimainkan pada telefon. |
| Video hitam atau tidak mahu bermula, pada telefon lama | Rakaman menggunakan format video lebih baharu yang tidak dapat dinyahkod oleh telefon | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, untuk rakaman yang dibuat selepas itu. Mainkan yang ini pada PC. |
| Butang seperti Record tiada | Kawalan dimatikan | Settings → Phone app → Advanced → **Let the phone make changes**. |
| "View only" berada di bahagian atas, dan butang tiada | Telefon ini dipasangkan dengan pautan lihat sahaja | Pemilik mengubahnya pada PC: Settings → Phone app → People who can connect → **Full access** di sebelah nama anda. |
| Pembantu tiba-tiba melihat "Pair this phone" | Mereka dibuang, atau diberi pautan baharu | Hantar pautan baharu kepada mereka, atau tambah mereka semula dalam People who can connect. |
| Tiada nota pada halaman penyokong | Nota tentang penonton kekal pada PC sehingga anda berkongsinya | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Semua yang dipasangkan kemudian boleh membacanya. |
| "Too many wrong tries" pada telefon pembantu sahaja | Telefon itu terus membuka pautan lama | Beri mereka **New link**. Orang lain tidak terjejas: kiraan disimpan untuk setiap alamat pada rangkaian anda. |
| Live room menyatakan "not connected to this live's chat" | Aplikasi belum menyertai bilik itu | Settings → Live → **Auto-connect to live chat**, atau buka live dalam pemapar pada PC. |
| Apl telefon dalam bahasa yang tidak dapat saya baca | Bahasa PC diubah, atau bahasa dipilih pada telefon ini | Pada telefon: **More** (tab terakhir) → buka senarai juntai bawah pada skrin itu → **English**. Ia berhampiran bahagian atas senarai dan sentiasa ditulis "English". Untuk mengubah PC dan setiap telefon yang mengikutinya, lihat [Penyelesaian masalah](troubleshooting.md#language). |
| Angka kelihatan lama | Halaman berada di latar belakang | Buka semula; ia menyegarkan sendiri. Tarik ke bawah atau buka semula tab jika tidak. |
| Ia tidak berfungsi apabila jauh dari rumah | Mengikut reka bentuk | Apl telefon adalah untuk rangkaian rumah anda. Apabila jauh dari rumah, gunakan makluman telefon (Bahagian 1). |

Masih buntu? Lihat [Penyelesaian masalah](troubleshooting.md), atau [buka isu](https://github.com/tthostkit/tthostkit/issues/new/choose) dengan apa yang telah anda cuba.

---

## Bahagian 3. Privasi apabila pasukan menggunakannya

TT HostKit menyimpan apa yang orang lain lakukan dalam live awam: nama mereka, komen mereka, hadiah mereka, dan rakaman yang mereka muncul di dalamnya. Bersendirian, ia kekal pada PC anda. Dengan pasukan, sebahagiannya sampai kepada orang lain. Bahagian ini menyatakan dengan tepat apa, dan cara menjaganya kemas.

### Setiap cara sesuatu sampai kepada orang lain

| Apa yang anda hidupkan atau lakukan | Apa yang meninggalkan PC | Siapa yang kemudian boleh melihatnya | Cara menghentikannya |
|---|---|---|---|
| Apl telefon, dengan kod anda sendiri | Tiada apa pergi ke internet. Peranti pada rangkaian anda yang memegang kunci anda boleh membaca apa yang aplikasi telah simpan | Anda, pada peranti anda sendiri | **New key** (ia hanya mengubah kod anda sendiri; pembantu mengekalkan pautan mereka), atau matikan apl telefon |
| Pautan untuk pembantu (akses penuh atau lihat sahaja) | Sama, untuk peranti orang itu | Orang itu: live, sembang, hadiah, penyokong, rakaman, siaran, analitik, aktiviti, nota serah tugas | Tong sampah di sebelah nama mereka |
| **Show notes about viewers in the phone app** (dimatikan secara lalai) | Nota anda tentang penonton, kepada peranti yang dipasangkan | Semua yang dipasangkan, dengan nama sesiapa yang menulis setiap nota | Matikannya semula |
| Makluman telefon (ntfy) | Teks setiap makluman, melalui perkhidmatan ntfy | Sesiapa yang tahu nama saluran anda | **New topic** |
| **Alerts for a team** (Discord atau Telegram) | Teks setiap makluman yang anda tandakan, dan pautannya jika ada. Tiada gambar, tiada fail | Semua orang dalam saluran atau sembang itu, dan Discord atau Telegram sendiri | Matikan saluran; padam webhook atau tarik balik token bot |
| **Report** sesebuah live, senarai terima kasih, senarai yang dieksport | Fail atau teks yang anda hantar sendiri | Sesiapa yang anda hantarkan kepadanya, dan sesiapa yang mereka teruskan kepadanya | Tidak boleh ditarik balik setelah dihantar |
| **Send to phone…** | Satu rakaman, kepada telefon yang dipasangkan pada rangkaian anda | Orang yang memegang telefon itu, yang boleh menyimpan fail | Tidak boleh ditarik balik setelah disimpan |
| **Move to another PC** | Satu fail zip dengan pangkalan data dan apa yang anda tandakan | Sesiapa yang memegang fail itu. Ia tiada kata laluan | Padam fail selepas pemindahan |

Tiada apa dalam jadual ini dihidupkan sehingga anda menghidupkannya atau melakukannya. Aplikasi tidak mempunyai pelayan sendiri, dan tiada telemetri.

### Apa yang View only maksudkan dan tidak maksudkan

**View only** menghalang seseorang mengubah sesuatu: mereka tidak boleh menjeda, merakam, menandakan detik, menambah akaun atau, kecuali anda membenarkannya, menulis nota. Ia tidak menyembunyikan apa-apa. Pembantu lihat sahaja membaca sembang, hadiah, penyokong dan analitik yang sama seperti anda, termasuk angka wang. Jika seseorang tidak sepatutnya melihat itu, jangan pasangkan mereka; hantar laporan kepada mereka atau gunakan makluman pasukan.

### Apa yang anda, pemilik, boleh lihat tentang pembantu

Nama setiap orang, akses mereka, bila mereka terakhir menyambung dan alamat pada rangkaian anda tempat mereka menyambung. Tiada apa lagi tentang telefon mereka direkodkan. Nama mereka dipaparkan di sebelah nota yang mereka tulis, kepada semua yang dipasangkan, dan ia kekal pada nota itu selepas anda membuang mereka.

### Apa disimpan di mana

- **Kunci pemasangan.** Aplikasi hanya menyimpan bentuk kunci setiap pembantu yang diacak, jadi pautan tidak boleh ditunjukkan dua kali. Kunci pemasangan anda sendiri, dan kunci Discord dan Telegram, disimpan dalam fail tetapan pada PC seperti sedia ada: sesiapa yang boleh membuka akaun Windows anda boleh membacanya.
- **Pada rangkaian anda** sambungan apl telefon tidak disulitkan. Gunakannya pada rangkaian yang anda percayai.
- **Fail untuk PC lain** tidak mengandungi senarai pembantu atau sebarang kunci pemasangan. Mengimport fail membiarkan pemasangan PC itu seperti sedia ada, jadi pada PC baharu anda menghidupkan apl telefon dan menambah pembantu anda semula.

### Apabila penonton meminta dibuang

Pada PC, klik kanan orang itu → **Erase this person's data…**. Ia memadam apa yang aplikasi simpan tentang mereka, termasuk nota anda tentang mereka dan setiap versi terdahulunya, dan boleh menghalang mereka daripada disimpan semula. Ia tidak dapat mencapai apa yang sudah meninggalkan PC: laporan yang dihantar kepada seseorang, mesej Discord atau Telegram, rakaman yang disimpan pada telefon pembantu, fail yang dibuat untuk PC lain. Minta orang yang memegangnya memadamkannya. Rakaman, klip dan tangkapan skrin yang menunjukkan orang itu juga tidak diubah; padam fail jika ia patut dibuang. Butiran ada dalam [Soalan Lazim](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Amalan baik untuk pasukan

1. **Satu pautan untuk setiap orang.** Jangan kongsi kod anda sendiri atau pautan seorang pembantu dengan orang kedua. Dengan itu membuang seorang tidak mengganggu orang lain, dan setiap nota membawa nama yang betul.
2. **Mulakan dengan View only.** Beri Full access kepada orang yang benar-benar perlu menjeda, merakam atau menambah akaun.
3. **Baca nota anda sebelum anda berkongsinya.** Hidupkan nota tentang penonton hanya apabila segala-galanya di dalamnya sesuai dibaca oleh seluruh pasukan. Tulis nota seolah-olah penonton mungkin suatu hari meminta untuk melihatnya.
4. **Buang orang apabila mereka meninggalkan pasukan,** pada hari yang sama. Lihat "last connected" dari semasa ke semasa; buang sesiapa yang anda tidak kenali dan tekan **New key** untuk kod anda sendiri.
5. **Simpan makluman pasukan dalam saluran peribadi.** Gunakan saluran Discord atau sembang Telegram yang hanya ada pasukan, dan tandakan hanya makluman yang pasukan perlukan. Makluman boleh membawa nama atau kata-kata penonton.
6. **Layan pautan, kod dan kunci seperti kata laluan.** Hantar pautan pemasangan terus kepada orang itu, jangan sekali-kali dalam kumpulan. Jangan siarkan tangkapan skrin halaman Phone app atau Notifications.
7. **Hantar laporan hanya kepada hos dan orang yang hos namakan.** Ia menyenaraikan penonton dan apa yang masing-masing beri.
8. **Padam apa yang hanya diperlukan sekali:** fail yang dibuat untuk PC lain, rakaman yang dihantar ke telefon, senarai yang dieksport.
9. **Rakaman orang lain adalah tanggungjawab anda.** Sama ada anda boleh merakam, menyimpan atau menyiarkan live orang lain bergantung pada undang-undang di tempat anda dan hak mereka. Bersetuju dalam pasukan siapa yang boleh menyiarkan apa, dan padam rakaman apabila orang di dalamnya memintanya.
10. **Hanya pada rangkaian yang anda percayai.** Matikan apl telefon semasa PC berada pada Wi-Fi awam.
