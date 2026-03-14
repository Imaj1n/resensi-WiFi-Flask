# 🎓 Sistem Presensi Mahasiswa (Local Network)

Aplikasi web sederhana berbasis Flask untuk mengelola presensi mahasiswa di dalam satu jaringan WiFi yang sama. Aplikasi ini dilengkapi dengan proteksi pengisian ganda melalui Database dan Cookies, serta fitur ekspor data ke Excel.

## 🚀 Fitur Utama
- **Presensi Real-time:** Mahasiswa mengisi Nama, NRP, dan Departemen melalui HP/Laptop.
- **Proteksi Ganda:** 
  - Mencegah NRP yang sama absen dua kali di hari yang sama (Database level).
  - Mencegah satu perangkat (HP/Laptop) digunakan untuk absen lebih dari satu kali (Cookie level).
- **Dashboard Dosen:** Menampilkan riwayat presensi secara langsung.
- **Ekspor Excel:** Dosen dapat mengunduh seluruh data presensi dalam format `.xlsx`.
- **High Performance:** Mendukung penggunaan banyak user sekaligus menggunakan server Gunicorn.

---

## 🛠️ Persyaratan Sistem
Pastikan laptop sudah terinstall **Python 3**. Modul yang dibutuhkan antara lain:
- Flask
- Pandas
- Openpyxl
- Gunicorn (untuk mode produksi/kelas)

Instalasi modul:
```bash
pip install flask pandas openpyxl gunicorn --break-system-packages
```

---

## 🏃 Cara Menjalankan

### 1. Persiapan Database (Hanya Sekali)
Inisialisasi tabel database sebelum pertama kali digunakan:
```bash
flask init-db
```

### 2. Jalankan Server
Gunakan **Gunicorn** agar aplikasi stabil saat diakses banyak mahasiswa secara bersamaan:
```bash
python3 -m gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

- angka 4 diatas adalah jumlah worker yang akan dijalankan oleh gunicorn, jika mahasiswa yang absen sekitar 100-200 orang, maka angka 4 diatas bisa diubah menjadi 8 atau 16.

### 3. Akses Web
- **Sisi Dosen (Laptop Master):** Buka browser dan akses `http://localhost:5000`
- **Sisi Mahasiswa (HP/Laptop Lain):** 
  - Hubungkan perangkat ke WiFi yang sama dengan Laptop Master.
  - Cek alamat IP Laptop Master (Gunakan perintah `hostname -I` di terminal).
  - Akses `http://[ALAMAT_IP_LAPTOP]:5000/absen` atau link web dari sisi dosen\absen.

---

## 📂 Struktur File
- `app.py`: Logika utama aplikasi (Flask).
- `presensi.db`: File database SQLite (menyimpan data kehadiran).
- `schema.sql`: Struktur tabel database.
- `templates/`: Folder berisi tampilan HTML (`index.html`, `form_presensi.html`, `sukses.html`).

## ⚙️ Cara Kerja Penolakan Double Absen
1. **Pengecekan Database:** Sistem mengecek tabel `presensi` berdasarkan kolom `nrp` dan tanggal hari ini. Jika ditemukan NRP yang sama pada tanggal tersebut, input ditolak.
2. **Pengecekan Cookie:** Setelah pengisian pertama berhasil, browser mahasiswa akan menyimpan cookie `sudah_absen` selama 24 jam. Jika mereka membuka kembali halaman absen, sistem akan langsung menampilkan pesan penolakan tanpa mengecek database.
