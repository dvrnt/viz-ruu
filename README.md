# Satu frasa, 135 akun

Buka **[index.html](index.html)** di peramban. Seluruh data dan unduhan PNG tertanam di dalamnya. Berkas HTML dapat disalin sendiri dan dibuka tanpa server atau koneksi internet. Hanya tautan sumber ke X yang memerlukan koneksi. Materi ini untuk telaah redaksi.

**Materi cetak:** [PNG 2160 × 2700](infografik.png) · [PDF satu halaman](infografik.pdf) · [SVG dengan teks yang bisa disunting](infografik.svg). SVG menggunakan Georgia dan Segoe UI. Gunakan PDF atau PNG untuk mempertahankan tata letak pada komputer lain.

## Membaca kronologi

- **±92 detik** menampilkan periode 09:55:00 sampai 09:58:04 WIB, 17 April 2026. Garis menunjukkan jumlah akun unik yang sudah memakai frasa di luar instruksi. Titik mewakili unggahan. Posisi mendatar mengikuti detik sebenarnya. Posisi vertikal titik hanya untuk mencegah tumpang tindih.
- **Seluruh waktu** mencakup semua 144 unggahan dari 142 akun dalam arsip topik ini hingga 11:40:50 WIB. Batang merangkum unggahan per menit. Pilih batang untuk membaca unggahan menit itu, atau pilih posisi pada garis untuk mencari detik terdekat dengan unggahan. Menit terakhir hanya mencakup waktu sampai unggahan terakhir.
- Pilih **6 akun pertama**, **Instruksi**, atau **+7 detik**. Gunakan panah kiri/kanan pada grafik atau tombol putar untuk berpindah ke detik yang memuat unggahan. Jeda pemutaran antarperistiwa seragam, bukan waktu sebenarnya. Waktu di sumbu tetap linear. Nama akun dalam daftar menautkan unggahan asli. Tabel diurutkan menurut waktu WIB.
- Pilih **Hanya frasa yang cocok** untuk menyisakan 137 unggahan dari 135 akun pada rentang penuh. Tanda waktu instruksi tetap menjadi acuan. Warna kuning menandai teks frasa dan biru menandai tagar.

## Angka yang perlu dibedakan

| Urutan | Unggahan bertagar | Akun bertagar | Unggahan yang memakai frasa, di luar instruksi | Akun yang memakai frasa, di luar instruksi |
|---|---:|---:|---:|---:|
| Sebelum 09:56:32 | 37 | 37 | 37 | 37 |
| Instruksi pukul 09:56:32 | 1 | 1 | 0 | 0 |
| Setelahnya hingga 11:40:50 | 106 | 104 | 100 | 98 |
| Seluruh arsip topik | 144 | 142 | 137 | 135 |

Dalam delapan detik setelah instruksi, tiga akun menutup unggahan dengan tagar lalu frasa persis seperti dalam instruksi. Selama 92 detik setelahnya, 18 akun memakai frasa itu. Selama seluruh periode setelahnya, 62 unggahan dari 60 akun memakai penutup yang persis sama. Jumlah akun berdasarkan nama pengguna dalam arsip, bukan jumlah orang atau pengendali. Tidak ada akun pemakai frasa yang terhitung sekaligus pada sisi sebelum dan sesudah. Dua akun masing-masing mengunggah dua kali setelah instruksi.

**Batas bukti:** urutan waktu dan kemiripan teks dapat menjadi petunjuk koordinasi. Data ini tidak menentukan siapa yang menerima instruksi, penyebab kemiripan, atau apakah percakapan direkayasa. Instruksi tertulis tidak membuktikan penggunaan AI. Angka ini bukan ukuran semua percakapan di X.

## Data dan pembuatan ulang

Sumber lokal: lembar **All 144 posts** dalam `../coordination_review/X_Prompt.xlsx`. Setiap baris diperiksa terhadap ID, teks, waktu, nama akun, dan tautan dalam `../profil_twitter_json/`. Arsip tersaring ada di [data/unggahan.json](data/unggahan.json). ID adalah teks. Pada detik yang sama, urutan ID hanya untuk penyajian. Pedoman sebelumnya: [Panduan Interaktif Dialog RUU](../coordination_review/Panduan_Interaktif_DialogRUU.md). Arahan terakhir mengutamakan kronologi dan jumlah akun unik.

Penyuntingan: ubah `src/story.html`, `src/story.js` atau berkas di `design/`, bukan HTML keluaran. Dengan Python 3.11+, openpyxl, Playwright dan Chromium lokal, jalankan dari folder ini:

    python -B src/extract.py
    python -B src/poster.py
    python -B src/build.py
    python -B src/verify.py

Perintah pertama dan terakhir membutuhkan arsip sumber. Untuk merangkai ulang HTML dengan data dan poster yang tersedia, cukup jalankan perintah ketiga. Uji memeriksa semua baris, pergerakan penghitung di 125 detik aktif, label, penyaring, tabel, poster, dan tata letak pada 13 lebar layar.
