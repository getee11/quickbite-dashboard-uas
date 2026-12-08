# QuickBite Dashboard V2

V2 merapikan label visualisasi ke Bahasa Indonesia, menambah jarak antarbagian dan responsivitas tablet, menghapus foto yang tidak relevan pada halaman Pelanggan, serta menyediakan lima halaman laporan dan alur data yang ada.

Latar Topography memakai source React Bits yang dibuild sebagai bundle React terisolasi. Streamlit menyajikannya dari `static/topography` di iframe transparan di belakang konten; pointer diteruskan dari dashboard agar hover dan pulse bekerja tanpa menangkap klik chart.

## Jalankan dengan Docker

    cd "Dashboard Quickbite V2"
    docker compose up -d --build

Buka http://localhost:8501. V2 memakai port 8501 di Mac dan port 8501 di dalam container. Hentikan container dashboard lama yang memakai port 8501 sebelum menjalankan V2.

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
