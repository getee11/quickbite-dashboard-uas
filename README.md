# QuickBite Dashboard V2

V2 merapikan label visualisasi ke Bahasa Indonesia, menambah jarak antarbagian dan responsivitas tablet, menghapus foto yang tidak relevan pada halaman Pelanggan, serta menyediakan lima halaman laporan dan alur data yang ada.

Latar Topography memakai source React Bits yang dibuild sebagai bundle React terisolasi. Streamlit menyajikannya dari `static/topography` di iframe transparan di belakang konten; pointer diteruskan dari dashboard agar hover dan pulse bekerja tanpa menangkap klik chart.

## Jalankan dengan Docker

    git clone https://github.com/getee11/quickbite-dashboard-uas.git
    cd quickbite-dashboard-uas
    docker compose up -d --build

Buka http://localhost:8501. V2 memakai port 8501 di Mac dan port 8501 di dalam container. Hentikan container dashboard lama yang memakai port 8501 sebelum menjalankan V2.

## Reproduksi data UAS

Dari root repository, gunakan Python 3.11 atau yang lebih baru. Pipeline hanya memakai pustaka standar. Contoh berikut membangun rilis baru di folder sementara, menjalankan pemeriksaan SQL dan membandingkan tiga CSV hasil pembangunan dengan snapshot aplikasi.

```sh
hasil=$(mktemp -d)
python3 etl/build.py --output "$hasil/data" && diff -r data/quickbite_marts "$hasil/data/quickbite_marts"
```

Jika berhasil, log berakhir dengan SELESAI dan diff tidak mengeluarkan perbedaan. Untuk membuka dashboard dari rilis yang baru dibangun, dari root **salinan kerja untuk pengujian** salin database dan tiga CSV yang telah lulus pemeriksaan ke data/, kemudian jalankan Streamlit. Beranda Juni 2020 menampilkan 54 pesanan dan omzet INR 105.370.

| Tahap | Bukti dan fungsi |
|---|---|
| Dataset/sampel masukan | Sampel transaksi dan profil Zomato. etl/input/orders.csv adalah proyeksi kolom transaksi pada orders.csv sumber. Kunci pelanggan telah diganti dengan nomor lokal yang konsisten antartabel. Nilai mata uang mentah termasuk karakter akhir baris tetap disertakan. |
| Referensi untuk pengayaan | customer_profiles.csv memuat usia dan gender untuk kunci yang bertransaksi, berasal dari katalog users.csv lengkap. restaurant_catalog.csv merupakan proyeksi katalog restoran yang sudah diperkaya pada database V2. File katalog ini adalah masukan referensi untuk mereproduksi mart, bukan hasil ekstraksi baru dari API. |
| Extract dan staging | etl/build.py membaca tiga CSV, memeriksa header dan menempatkan baris di tiga tabel TEMP SQLite selama eksekusi. |
| Transform dan load | Tanggal dan ID divalidasi, mata uang dipangkas, ID restoran kosong menjadi NULL, lalu fakta dan dua dimensi diisi. etl/sql/schema.sql berisi DDL yang dipakai. |
| Mart dan validasi | etl/sql/marts.sql membangun tiga view. etl/sql/validate.sql memeriksa jumlah, omzet, pesanan tanpa restoran, dan rekonsiliasi mart. Rilis berisi food_delivery_dw.db serta folder quickbite_marts. |
| Logging dan kegagalan | Waktu, tahap, jumlah baris, dan hasil pemeriksaan ditulis ke stderr. Input hilang atau salah, pelanggaran aturan data, dan selisih hasil validasi menghentikan proses dengan kode 1. Hasil baru dipublikasikan setelah validasi; pilih folder keluaran baru setiap kali membangun. |
| Scheduling | .github/workflows/etl.yml menjalankan pembangunan di GitHub Actions setiap Senin pukul 08.17 WITA, saat masukan berubah, atau melalui Run workflow. Log disimpan sebagai artefak. Jadwal memerlukan Actions aktif pada branch default. Pekerjaan ini memverifikasi data dan tidak menerbitkan perubahan data otomatis. |
| Pemulihan | Sampel distribusi mendukung pembangunan ulang; backup berkala dan uji disaster recovery operasional belum diimplementasikan. |

Database distribusi hanya memuat objek analitik aktif. Katalog skema lama dan tabel prototipe kosong tidak disertakan. Kolom identitas langsung pelanggan, email, dan password juga dikeluarkan. Kode pelanggan pada rilis ini bersifat pseudonim. Kueri contoh dan bukti eksekusi ada di etl/sql/validate.sql dan etl/verification.log.

## Jalankan lokal

    cd next-app
    npm ci
    npm run build:topography
    cd ..
    python3 -m pip install -r requirements.txt
    python3 -m streamlit run app.py

## Spotlight pada kartu

Efek sorot pointer diterapkan pada KPI dan panel ringkasan dengan JavaScript dan CSS lokal di assets/motion.html serta assets/style.css. Efek mengikuti pointer dan menyorot garis tepi kartu. Efek mati saat perangkat tidak mendukung hover atau sistem meminta reduced motion. Implementasi ini mempertahankan perilaku SpotlightCard pada permukaan Streamlit tanpa membangun frontend React terpisah.

Bundle Topography dibuat saat image Docker dibuild melalui `next-app/package-lock.json` dan `next-app/vite.topography.config.ts`. Setelah mengubah source atau preset, jalankan ulang `docker compose up -d --build --force-recreate dashboard`.
