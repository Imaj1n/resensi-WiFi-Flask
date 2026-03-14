-- Hapus tabel jika sudah ada untuk menghindari error
DROP TABLE IF EXISTS presensi;

-- Buat tabel baru untuk menyimpan data presensi yang lebih lengkap
CREATE TABLE presensi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    nrp TEXT NOT NULL,
    departemen TEXT NOT NULL,
    waktu TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);