# Kebijakan penandatanganan kode

**Status: installer belum ditandatangani untuk Windows.** TT HostKit sedang bersiap mengajukan permohonan
ke SignPath Foundation untuk penandatanganan kode gratis bagi proyek open source. Sampai permohonan itu diterima,
`TTHostKit-Setup.exe` tidak bertanda tangan, Windows menampilkan peringatan "Windows protected your PC", dan
setiap rilis menerbitkan checksum SHA-256 agar unduhan bisa diperiksa.

**Salinan Microsoft Store sudah ditandatangani.** Mulai versi 2.2.4, setiap rilis juga membuat paket Microsoft Store (MSIX) dari sumber yang sama. Store menandatangani paket itu, sehingga salinan yang dipasang dari Store terbuka tanpa peringatan. Installer di GitHub tidak berubah dan tetap tidak bertanda tangan.

Terpisah dari itu, mulai versi 2.2.0 aplikasi memeriksa pembaruannya sendiri: daftar checksum rilis
ditandatangani dengan kunci milik proyek ini, dan aplikasi menolak pembaruan yang daftarnya tidak
ditandatangani dengan kunci itu. Itu bukan sertifikat penandatanganan kode Windows dan tidak menghilangkan peringatan.
Lihat [Kunci pembaruan milik proyek](#the-projects-own-update-key).

Setelah proyek diterima, rilis akan memuat pernyataan ini:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Sertifikat itu milik SignPath Foundation, jadi Windows akan menampilkan **SignPath Foundation**
sebagai penerbit installer.

## Apa yang ditandatangani

Hanya `TTHostKit-Setup.exe`, yaitu installer, yang dibuat dari kode sumber di
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Isinya hanya file milik proyek ini
dan tidak ada milik pihak lain; daftar lengkapnya ada di
[pemberitahuan pihak ketiga](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Kunci pembaruan milik proyek

`SHA256SUMS.txt`, daftar checksum untuk file Windows dari sebuah rilis, ditandatangani saat build
dengan kunci Ed25519. Tanda tangannya diterbitkan di sampingnya sebagai `SHA256SUMS.txt.sig`. Separuh
privat kunci itu adalah rahasia repositori GitHub, hanya dipakai oleh build; separuh publiknya ada di aplikasi
(`tthostkit/update_key.py`). Sebelum memasang pembaruan, aplikasi memeriksa tanda tangan pada
daftar itu, lalu memeriksa unduhan terhadap daftar, dan tidak memasang apa pun jika salah satunya gagal.

Mulai versi 2.2.0, daftar checksum untuk file Mac (`SHA256SUMS-mac-*.txt`) ditandatangani dengan
cara yang sama, dengan tanda tangannya di sampingnya. Tidak ada yang memeriksa tanda tangan itu untuk Anda: tanda tangan itu ada
bagi siapa pun yang ingin memeriksa unduhan Mac secara manual.

Yang tidak tercakup: installer yang diunduh sendiri oleh seseorang, baris pemasangan Windows dan Mac
(hanya memeriksa checksum), dan git clone. Ini juga tidak dapat melindungi dari orang yang
telah mengambil alih repositori itu sendiri.

## Bagaimana rilis dibuat

1. Sebuah tag versi (misalnya `v2.0.4`) didorong ke repositori.
2. GitHub Actions menjalankan [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   di runner Windows yang di-host GitHub. Tidak ada yang dibuat di komputer pribadi.
3. Build mengompres file yang dilacak git dan mengompilasi installer. Setelah itu hasilnya dipasang
   ke folder sementara, tes aplikasi dijalankan di sana, lalu dicopot.
4. Setelah diterima, proses yang sama akan mengirim installer ke SignPath. Setiap permintaan penandatanganan
   disetujui secara manual untuk setiap rilis, dan SignPath memeriksa bahwa file itu berasal dari build ini
   dari repositori ini.
5. Proses yang sama melampirkan installer, file zip, checksum SHA-256 keduanya, tanda tangan
   daftar itu, dan skrip pemasangan ke draf rilis GitHub untuk tag tersebut. Satu-satunya langkah yang dilakukan manusia adalah membaca draf itu dan menerbitkannya;
   tidak ada file yang diunduh lalu diunggah ulang secara manual.

## Peran tim

| Peran | Siapa |
|---|---|
| Committer dan reviewer | [Pemilik organisasi TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Approver | [Pemilik organisasi TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Proyek ini punya satu maintainer, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), yang menulis
kodenya, meninjau setiap kontribusi dari orang lain sebelum digabungkan, dan menyetujui setiap
permintaan penandatanganan. Semua orang yang punya akses memakai login multi-faktor di GitHub dan di SignPath.

## Kebijakan privasi

TT HostKit tidak punya akun dan tidak punya server sendiri, dan tidak mengirim telemetri, analitik, atau laporan
crash ke siapa pun. Apa yang disimpannya tetap ada di PC pengguna.

Untuk menjalankan tugasnya, aplikasi terhubung ke hal-hal berikut, dan tidak ke yang lain:

- **TikTok**, untuk memeriksa akun yang ditambahkan pengguna, memutar dan merekam live, serta membaca chat live.
- **Layanan penandatanganan (Euler Stream)** yang dipakai oleh pustaka open source TikTokLive untuk membuka
  koneksi chat live. Layanan ini menerima username live yang sedang disambungkan.
- **GitHub**, sekali sehari secara bawaan, untuk melihat apakah ada versi yang lebih baru; ini bisa dimatikan
  di Settings → Updates. Juga indeks paket Python (PyPI): saat aplikasi memperbarui dirinya sendiri, dan
  sekali sehari secara bawaan untuk menjaga alat unduhan tetap mutakhir, yang bisa dimatikan di tempat yang sama.
- **ntfy.sh**, hanya jika pengguna menyalakan notifikasi ponsel. Ini mati secara bawaan.
- **Discord atau Telegram**, hanya jika pengguna menyiapkan peringatan untuk tim dengan webhook atau
  bot miliknya sendiri. Ini mati secara bawaan, dan hanya teks peringatan yang dipilih yang dikirim.

Aplikasi ponsel, yang juga mati secara bawaan, disajikan oleh PC pengguna sendiri ke perangkat di jaringan
pengguna sendiri dan tidak mengirim apa pun ke internet.

Pernyataan lengkapnya ada di [halaman privasi](https://tthostkit.github.io/privacy.html), dan
installer menautkannya sebelum apa pun dipasang.

## Memasang dan menghapus

Installer menyebutkan apa yang akan ditambahkannya (pintasan, dan mulai bersama Windows, masing-masing dengan kotak centang
sendiri) sebelum melakukan apa pun, tidak memerlukan hak administrator, dan mendaftarkan uninstaller
di Windows Settings → Apps. Mencopot pemasangan tetap menyimpan rekaman, data, dan pengaturan pengguna.

## Melaporkan masalah

Jika Anda yakin sebuah file yang ditandatangani untuk proyek ini melanggar aturan SignPath, tulis ke
support@signpath.io. Untuk hal lain, [buka sebuah issue](https://github.com/tthostkit/tthostkit/issues).
