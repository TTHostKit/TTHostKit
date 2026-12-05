# Dasar penandatanganan kod

**Status: pemasang belum ditandatangani untuk Windows.** TT HostKit sedang bersiap untuk memohon kepada
SignPath Foundation bagi penandatanganan kod percuma untuk projek sumber terbuka. Sehingga permohonan itu diterima,
`TTHostKit-Setup.exe` tidak ditandatangani, Windows memaparkan amaran "Windows protected your PC", dan
setiap keluaran menerbitkan checksum SHA-256 supaya muat turun boleh disemak.

**Salinan Microsoft Store ditandatangani.** Dari versi 2.2.4 setiap keluaran juga membina pakej Microsoft Store (MSIX) daripada sumber yang sama. Store menandatangani pakej itu, jadi salinan yang dipasang dari Store dibuka tanpa amaran. Pemasang di GitHub tidak berubah dan masih tidak ditandatangani.

Secara berasingan, dari versi 2.2.0 aplikasi menyemak kemas kini sendiri: senarai checksum keluaran
ditandatangani dengan kunci milik projek ini, dan aplikasi menolak kemas kini yang senarainya tidak
ditandatangani dengan kunci itu. Itu bukan sijil penandatanganan kod Windows dan tidak menghapuskan amaran.
Lihat [Kunci kemas kini projek sendiri](#the-projects-own-update-key).

Setelah projek diterima, keluaran akan membawa kenyataan ini:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Sijil itu milik SignPath Foundation, jadi Windows akan memaparkan **SignPath Foundation**
sebagai penerbit pemasang.

## Apa yang ditandatangani

Hanya `TTHostKit-Setup.exe`, iaitu pemasang, yang dibina daripada sumber di
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Ia mengandungi fail projek ini sendiri
dan tiada apa-apa daripada pihak lain; senarai penuh ada dalam
[notis pihak ketiga](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Kunci kemas kini projek sendiri

`SHA256SUMS.txt`, senarai checksum untuk fail Windows bagi sesuatu keluaran, ditandatangani semasa pembinaan
dengan kunci Ed25519. Tandatangannya diterbitkan di sebelahnya sebagai `SHA256SUMS.txt.sig`. Separuh
persendirian ialah rahsia repositori GitHub, hanya digunakan oleh pembinaan; separuh awam ada dalam aplikasi
(`tthostkit/update_key.py`). Sebelum memasang kemas kini, aplikasi menyemak tandatangan pada
senarai itu, kemudian muat turun terhadap senarai, dan tidak memasang apa-apa jika salah satu gagal.

Dari versi 2.2.0 senarai checksum fail Mac (`SHA256SUMS-mac-*.txt`) ditandatangani dengan
cara yang sama, dengan tandatangannya di sebelahnya. Tiada apa yang menyemak tandatangan itu untuk anda: ia ada
untuk sesiapa yang mahu menyemak muat turun Mac dengan tangan.

Apa yang tidak dilindungi: pemasang yang dimuat turun seseorang dengan tangan, baris pemasangan Windows dan Mac
(ia hanya menyemak checksum), dan git clone. Ia juga tidak dapat melindungi daripada orang yang
telah mengambil alih repositori itu sendiri.

## Bagaimana keluaran dibina

1. Tag versi (contohnya `v2.0.4`) ditolak ke repositori.
2. GitHub Actions menjalankan [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   pada runner Windows yang dihoskan GitHub. Tiada apa dibina pada komputer peribadi.
3. Pembinaan memampatkan fail yang dijejak git dan menyusun pemasang. Kemudian ia memasang hasilnya
   ke dalam folder sementara, menjalankan ujian aplikasi di situ dan menyahpasangnya.
4. Selepas penerimaan, larian yang sama akan menghantar pemasang kepada SignPath. Permintaan penandatanganan
   diluluskan dengan tangan untuk setiap keluaran, dan SignPath menyemak bahawa fail itu datang daripada pembinaan repositori
   ini.
5. Larian yang sama melampirkan pemasang, zip, checksum SHA-256 mereka, tandatangan
   senarai itu dan skrip pemasangan pada keluaran GitHub draf untuk tag itu. Satu-satunya langkah yang dilakukan manusia ialah membaca draf itu dan menerbitkannya;
   tiada fail dimuat turun dan dimuat naik semula dengan tangan.

## Peranan pasukan

| Peranan | Siapa |
|---|---|
| Committer dan penyemak | [Pemilik organisasi TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Pelulus | [Pemilik organisasi TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Projek ini mempunyai seorang penyelenggara, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), yang menulis
kod, menyemak setiap sumbangan daripada orang lain sebelum digabungkan, dan meluluskan setiap
permintaan penandatanganan. Semua yang mempunyai akses menggunakan log masuk berbilang faktor di GitHub dan SignPath.

## Dasar privasi

TT HostKit tidak mempunyai akaun dan tiada pelayan sendiri, dan ia tidak menghantar telemetri, analitik atau laporan
ranap kepada sesiapa. Apa yang disimpannya kekal di PC pengguna.

Untuk melakukan tugasnya, ia menyambung ke perkara berikut, dan tiada yang lain:

- **TikTok**, untuk menyemak akaun yang ditambah pengguna, memainkan dan merakam live, dan membaca sembang live.
- **Perkhidmatan penandatanganan (Euler Stream)** yang digunakan oleh pustaka sumber terbuka TikTokLive untuk membuka
  sambungan sembang live. Ia menerima nama pengguna live yang disambungkan.
- **GitHub**, sekali sehari secara lalai, untuk melihat sama ada versi lebih baharu wujud; ini boleh dimatikan
  dalam Settings → Updates. Juga indeks pakej Python (PyPI): apabila aplikasi mengemas kini dirinya, dan
  sekali sehari secara lalai untuk memastikan alat muat turun terkini, yang boleh dimatikan di tempat yang sama.
- **ntfy.sh**, hanya jika pengguna menghidupkan pemberitahuan telefon. Ia dimatikan secara lalai.
- **Discord atau Telegram**, hanya jika pengguna menyediakan makluman untuk pasukan dengan webhook atau
  bot sendiri. Ia dimatikan secara lalai, dan hanya teks makluman yang dipilih dihantar.

Aplikasi telefon, yang juga dimatikan secara lalai, disajikan oleh PC pengguna sendiri kepada peranti pada rangkaian
pengguna sendiri dan tidak menghantar apa-apa ke internet.

Kenyataan penuh ada di [halaman privasi](https://tthostkit.github.io/privacy.html), dan
pemasang memautkannya sebelum apa-apa dipasang.

## Memasang dan membuang

Pemasang memberitahu apa yang akan ditambahnya (pintasan, dan bermula bersama Windows, masing-masing dengan
kotak tandanya sendiri) sebelum ia melakukan apa-apa, tidak memerlukan hak pentadbir, dan mendaftarkan penyahpasang
di bawah Windows Settings → Apps. Menyahpasang mengekalkan rakaman, data dan tetapan pengguna.

## Melaporkan masalah

Jika anda percaya fail yang ditandatangani untuk projek ini melanggar peraturan SignPath, tulis kepada
support@signpath.io. Untuk perkara lain, [buka isu](https://github.com/tthostkit/tthostkit/issues).
