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
4. Atur variabel lingkungan `DATABASE_URL` bila koneksi MySQL lokal berbeda
5. `python train_model.py`
6. `python -m uvicorn main:app --reload`  (restart bila train_model.py dijalankan ulang)
7. Buka http://127.0.0.1:8000  (grafik memerlukan internet untuk memuat Chart.js dari CDN)

## Deploy ke Vercel dengan Supabase

Supabase menggunakan PostgreSQL, sedangkan database lokal pada panduan di atas
menggunakan MySQL. Aplikasi mendukung keduanya: gunakan URL MySQL untuk lokal
atau `DATABASE_URL` PostgreSQL untuk Supabase.

1. Di Supabase, buka **Connect** dan salin connection string **Shared Pooler,
   Transaction**. Tambahkan di Vercel sebagai Environment Variable bernama
   `DATABASE_URL`; ubah skemanya menjadi `postgresql+psycopg://` dan pastikan
   password sudah diisi dan karakter khusus pada password di-URL-encode. Jangan
   commit URL atau password ke repository.
2. Deploy aplikasi. Tabel `riwayat_prediksi` dibuat otomatis saat aplikasi
   terhubung ke database Supabase.
3. Untuk menyalin riwayat dari MySQL lokal, siapkan dua URL koneksi lalu jalankan
   skrip migrasi dari terminal PowerShell:

   ```powershell
   $env:MYSQL_SOURCE_URL = "mysql+pymysql://user:password@host:3306/stres_mahasiswa"
   $env:DATABASE_URL = "postgresql+psycopg://user:password@host:6543/postgres?sslmode=require"
   python migrate_mysql_to_supabase.py
   ```

   Ambil host, port, username, dan parameter URL Supabase dari dashboard
   **Connect**; jangan menyalin contoh placeholder di atas sebagai kredensial
   sungguhan. Skrip membatalkan migrasi jika tabel tujuan sudah berisi data.
   `database.sql` adalah skrip MySQL dan tidak dapat dijalankan langsung di
   Supabase.
