# Unsplash Web Automation Testing

![Pytest](https://img.shields.io/badge/Pytest-Automation-blue?style=flat-square&logo=pytest)
![Selenium](https://img.shields.io/badge/Selenium-WebDriver-green?style=flat-square&logo=selenium)
![Python](https://img.shields.io/badge/Python-3.x-yellow?style=flat-square&logo=python)

## Deskripsi
Proyek ini adalah kerangka kerja *End-to-End (E2E) Automation Testing* untuk platform **Unsplash.com**. Pengujian ini difokuskan pada *Regression Testing* untuk memastikan fitur-fitur utama web berjalan dengan stabil. Proyek ini dibangun menggunakan **Python** dan **Selenium WebDriver**, serta **Pytest** sebagai *test runner*-nya.

## Struktur Proyek
```text
unsplash-regression-test/
├── README.md                    # Dokumentasi proyek
├── laporan_regression_test.md   # Laporan: teori, kelebihan, kekurangan
├── requirements.txt             # Dependensi Python
└── tests/
    ├── conftest.py              # Konfigurasi pytest & fixture WebDriver
    ├── test_01_homepage.py      # Test case beranda
    ├── test_02_search.py        # Test case pencarian foto
    └── ... (modul test lainnya) # Total 56 fungsi automation test
```

## Cakupan Pengujian (Test Coverage)
Skenario pengujian yang tercakup dalam *regression test* ini meliputi:
- **Navigasi & UI/UX**: Verifikasi elemen header, tombol login, dan pengalihan halaman.
- **Fitur Pencarian (Search)**: Pengujian *positive* dan *negative* (termasuk validasi pencegahan XSS).
- **Detail Foto**: Verifikasi halaman foto, resolusi, dan informasi fotografer.
- **Fungsi Download**: Verifikasi proses unduhan file dari web.

Semua pengujian telah berjalan sukses **(56 Passed)**. Laporan detailnya dapat dilihat pada file `Test_Report.md`.

## Cara Menjalankan
```bash
# Install dependencies
pip install -r requirements.txt

# Jalankan semua test
pytest tests/ -v

# Jalankan dengan laporan HTML (menggunakan pytest-html)
pytest tests/ -v --html=report.html
```

## Aplikasi yang Diuji
- **URL:** [https://www.unsplash.com](https://www.unsplash.com)
- **Deskripsi:** Platform penyedia foto gratis beresolusi tinggi dengan berbagai interaksi kompleks seperti pencarian dinamis, filter, dan unduhan.
