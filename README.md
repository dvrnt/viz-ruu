# Dari Prompt ke Lonjakan Tagar

Buka **[index.html](index.html)** di peramban ponsel atau komputer. Grafik dan semua teks unggahan tertanam dalam satu berkas yang bisa dibaca tanpa koneksi internet. Hanya tautan ke X yang memerlukan koneksi. Materi ini untuk telaah redaksi.

**Materi cetak terpisah, berfokus pada jumlah akun pemakai frasa:** [PNG 2160 × 2700](infografik.png) · [PDF satu halaman](infografik.pdf) · [SVG yang bisa disunting](infografik.svg). SVG menggunakan Georgia dan Segoe UI. Gunakan PDF atau PNG untuk mempertahankan tata letaknya.

## Membaca kronologi

- **Keseluruhan** langsung menampilkan 144 unggahan bertagar #DialogRUUKetenagakerjaan dari 09:55:00 hingga 11:40:50 WIB, 17 April 2026. Garis menunjukkan total unggahan, bukan jumlah akun. Batang menghitung unggahan per menit kalender. Menit terakhir berakhir pada unggahan terakhir.
- Wajik jingga menandai prompt @AyanaHumairah pada 09:56:32 WIB. Sebelumnya sudah ada 37 unggahan, sehingga prompt menjadi unggahan ke-38. Dalam 10 menit berikutnya ada 68 unggahan baru, sehingga totalnya menjadi 106 pada 10:06:32. Ini berbeda dari 106 unggahan **selama seluruh periode setelah prompt**. Menit tersibuk dalam arsip justru sebelum prompt, yaitu 09:55 dengan 32 unggahan.
- Pilih label, garis, atau batang untuk membaca unggahan. Pilih **±92 detik** untuk memperbesar rentang 09:55:00 sampai 09:58:04. Satu titik mewakili satu unggahan selain prompt. Tumpukan titik hanya menghindari tumpang tindih, jarak mendatar tetap mengikuti waktu.
- Gunakan panah atau tombol putar untuk berpindah antardetik yang memuat unggahan. Pemutaran otomatis dimulai setelah 4 detik, lalu maju setiap 1,5 detik hingga akhir. Gunakan tombol jeda untuk berhenti. Jika perangkat mengurangi gerakan, pemutaran hanya dimulai secara manual. Bila ada beberapa unggahan pada detik atau menit yang dipilih, buka **unggahan lainnya** di bawah kutipan pertama.
- Buka **Arsip** untuk melihat tabel dan **Sumber dan metode** untuk penjelasan. Penyaring **Hanya frasa yang cocok** berlaku pada tabel saja. Kuning menandai frasa dan biru menandai tagar. Nama akun menautkan unggahan asli.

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

Sumber lokal: lembar **All 144 posts** dalam `../coordination_review/X_Prompt.xlsx`. Setiap baris diperiksa terhadap ID, teks, waktu, nama akun, dan tautan dalam `../profil_twitter_json/`. Arsip tersaring ada di [data/unggahan.json](data/unggahan.json). ID adalah teks. Pada detik yang sama, urutan ID hanya untuk penyajian. Pedoman sebelumnya: [Panduan Interaktif Dialog RUU](../coordination_review/Panduan_Interaktif_DialogRUU.md). Grafik interaktif mengutamakan jumlah unggahan bertagar, sedangkan poster membandingkan akun unik.

Penyuntingan: ubah `src/story.html`, `src/story.js` atau berkas di `design/`, bukan HTML keluaran. Dengan Python 3.11+, openpyxl, Playwright dan Chromium lokal, jalankan dari folder ini:

    python -B src/extract.py
    python -B src/poster.py
    python -B src/build.py
    python -B src/verify.py

Perintah pertama dan terakhir membutuhkan arsip sumber. Untuk merangkai ulang HTML dengan data yang tersedia, cukup jalankan perintah ketiga. Uji memeriksa semua baris, jumlah unggahan kumulatif pada 125 detik aktif, label, penyaring, tabel, poster, dan tata letak pada 13 lebar layar.
