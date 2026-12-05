# QuickBite Delivery BI

Jalankan dari direktori proyek agar Streamlit membaca tema di `.streamlit/config.toml`.

```sh
cd "/Users/lutfigusti/Documents/SEMESTER 5/BI/UTS/quickbite-dashboard"
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Buka http://localhost:8501. Panduan visual ada di `DESIGN.md`. Warna widget berasal dari konfigurasi tema, sedangkan tipografi, panel, dan jarak diatur di `assets/style.css`. Inter memakai fallback font sistem jika belum terpasang.

Setiap halaman memanggil `apply_design()` sesudah `st.set_page_config`. Komponen iframe di `assets/motion.html` memasang animasi pada kontainer utama Streamlit 1.41.1. Browser memerlukan akses HTTPS ke esm.sh dan izin skrip modul serta akses iframe ke dokumen induk. Saat CDN diblokir, tema lokal dan kontrol Streamlit tetap tersedia. Preferensi reduced motion menonaktifkan kedua efek.

## Pemeriksaan setelah penerapan

Buka halaman penjualan dan arahkan pointer ke KPI. Scroll mengikuti perilaku browser. Gulir dengan roda mouse untuk melihat garis progres di dasar layar. Di halaman merchant, ubah kota dan jumlah merchant, periksa pembaruan grafik dan tabel, lalu coba hover serta zoom Plotly. Di monitor ETL, jalankan kueri SELECT bawaan. Aktifkan reduced motion pada sistem operasi dan ulangi navigasi.

## Docker Compose

Dari direktori proyek, jalankan `docker compose up -d --build dashboard`, lalu buka http://localhost:8501. Compose memasang kode, aset, konfigurasi tema, dan data lokal sebagai volume baca-saja. Setelah mengubah konfigurasi tema, jalankan `docker compose restart dashboard`. Jika dependensi Python berubah, jalankan kembali perintah dengan `--build`.
