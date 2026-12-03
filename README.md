# Sistem Prediksi Tingkat Stres Mahasiswa
FastAPI + Jinja2 + MySQL (SQLAlchemy) + Scikit-Learn (Random Forest). Dataset: StressLevelDataset.csv (20 fitur).

## Fitur
- Form 20 pertanyaan dengan radio button skala 1-5 (dikonversi otomatis ke skala dataset)
- Prediksi + probabilitas tiap kelas; hasil lengkap dibuka di tab baru (`/hasil/{id}`)
- 3 faktor pendorong hasil + saran otomatis per mahasiswa
- CRUD lengkap: Create (`/prediksi`), Read (riwayat), Update (`/edit/{id}`), Delete (`/hapus/{id}`)
- Cari (nama/NIM), filter hasil, ekspor CSV (`/ekspor-csv`)
- Grafik: distribusi kelas dataset, fitur penting (Home), distribusi hasil prediksi (Prediksi)
- Cross-validation, tuning GridSearchCV, perbandingan 3 algoritma (`train_model.py`)

## Cara menjalankan
1. `python -m venv venv` lalu aktifkan (Windows: `venv\Scripts\activate`)
2. `python -m pip install -r requirements.txt`
3. Nyalakan MySQL (XAMPP), lalu impor `database.sql` (tabel lama dihapus dan dibuat ulang)
4. Sesuaikan koneksi di `database.py` bila perlu
5. `python train_model.py`
6. `python -m uvicorn main:app --reload`  (restart bila train_model.py dijalankan ulang)
7. Buka http://127.0.0.1:8000  (grafik memerlukan internet untuk memuat Chart.js dari CDN)
