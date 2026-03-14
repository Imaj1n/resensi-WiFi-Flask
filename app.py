import sqlite3
import time
from flask import Flask, render_template, request, redirect, url_for, g, make_response, send_file
import pandas as pd
import io

DATABASE = 'presensi.db'

app = Flask(__name__)
app.config['SECRET_KEY'] = 'yang perlu perlu aja'

# Fungsi database
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# inisialisasi database
@app.cli.command('init-db')
def init_db_command():
    """Membersihkan data yang ada dan membuat tabel baru."""
    try:
        db = sqlite3.connect(DATABASE)
        with app.open_resource('schema.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        db.commit()
        db.close()
    except Exception as e:
        print(f"Error di inisialisasi database: {e}")

@app.route('/')
def index():
    """Halaman utama untuk Dosen melihat riwayat presensi."""
    db = get_db()
    semua_presensi = db.execute(
        'SELECT nama, nrp, departemen, waktu FROM presensi ORDER BY waktu DESC'
    ).fetchall()
    return render_template('index.html', semua_presensi=semua_presensi)

@app.route('/absen', methods=['GET', 'POST'])
def halaman_absen():
    """Halaman mahasiswa mengisi form presensi."""
    # Pengecekan Cookie pada perangkat
    if request.cookies.get('sudah_absen') == 'benar':
        return render_template('sukses.html', nama="Mahasiswa", pesan="Perangkat ini sudah digunakan untuk mengisi presensi hari ini.")

    if request.method == 'POST':
        nama = request.form['nama']
        nrp = request.form['nrp']
        departemen = request.form['departemen']
        
        if not (nama and nrp and departemen):
            return "Semua field harus diisi!", 400
        
        db = get_db()
        mahasiswa = db.execute(
            'SELECT id FROM presensi WHERE nrp = ? AND date(waktu) = date("now", "localtime")',
            (nrp,)
        ).fetchone()

        if mahasiswa is None:
            db.execute(
                'INSERT INTO presensi (nama, nrp, departemen) VALUES (?, ?, ?)',
                (nama, nrp, departemen)
            )
            db.commit()
            
            # response redirect dan menyimpan cookie di browser
            resp = make_response(redirect(url_for('sukses', nama=nama)))
            # Menyimpan cookie selama 24 jam (24 * 60 * 60 detik)
            resp.set_cookie('sudah_absen', 'benar', max_age=86400)
            return resp
        else:
            # Jika user terdeteksi sudah absen dari database (berdasarkan NRP)
            return render_template('sukses.html', nama=nama, pesan="Anda sudah tercatat hadir hari ini.")

    return render_template('form_presensi.html')

@app.route('/sukses')
def sukses():
    """Halaman konfirmasi setelah berhasil absen."""
    nama_mahasiswa = request.args.get('nama', 'Anda')
    pesan_tambahan = request.args.get('pesan', 'Kehadiran Anda telah dicatat.')
    return render_template('sukses.html', nama=nama_mahasiswa, pesan=pesan_tambahan)

@app.route('/download_excel')
def download_excel():
    """Download riwayat presensi sebagai file Excel."""
    db = get_db()
    # Mengambil semua data dari tabel presensi
    data = db.execute("SELECT waktu, nama, nrp, departemen FROM presensi ORDER BY waktu DESC").fetchall()
    list_data = [dict(row) for row in data]
    
    df = pd.DataFrame(list_data)
    if df.empty:
        df = pd.DataFrame(columns=['waktu', 'nama', 'nrp', 'departemen'])
    df.rename(columns={
        'waktu': 'Waktu Absen', 
        'nama': 'Nama Mahasiswa', 
        'nrp': 'NRP', 
        'departemen': 'Departemen'
    }, inplace=True)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Data Presensi')
    # Kembalikan pointer ke awal file
    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name='Rekap_Presensi_Mahasiswa.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
