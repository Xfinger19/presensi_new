from flask import Flask, render_template, request, jsonify
import os
import sqlite3
from datetime import datetime

# Dapatkan path absolut
current_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(current_dir)

app = Flask(__name__, 
            template_folder=os.path.join(base_dir, 'templates'),
            static_folder=os.path.join(base_dir, 'static'))

print("📍 Path Configuration:")
print(f"Base Directory: {base_dir}")
print(f"Templates: {app.template_folder}")
print(f"Static: {app.static_folder}")

# Database setup
def get_db_connection():
    conn = sqlite3.connect(os.path.join(base_dir, 'presensi.db'))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS presensi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            keterangan TEXT NOT NULL,
            waktu TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/presensi', methods=['POST'])
def tambah_presensi():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
            
        nama = data.get('nama', '').strip()
        keterangan = data.get('keterangan', 'Hadir')

        if not nama:
            return jsonify({'error': 'Nama harus diisi'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO presensi (nama, keterangan) VALUES (?, ?)',
            (nama, keterangan)
        )
        
        presensi_id = cursor.lastrowid
        cursor.execute('SELECT * FROM presensi WHERE id = ?', (presensi_id,))
        presensi_baru = cursor.fetchone()
        
        conn.commit()
        conn.close()

        response_data = {
            'id': presensi_baru['id'],
            'nama': presensi_baru['nama'],
            'keterangan': presensi_baru['keterangan'],
            'waktu': presensi_baru['waktu']
        }

        return jsonify({
            'message': 'Presensi berhasil disimpan!',
            'data': response_data
        })

    except Exception as e:
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

@app.route('/presensi', methods=['GET'])
def get_presensi():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM presensi ORDER BY waktu DESC')
        presensi_list = cursor.fetchall()
        conn.close()

        result = []
        for row in presensi_list:
            result.append({
                'id': row['id'],
                'nama': row['nama'],
                'keterangan': row['keterangan'],
                'waktu': row['waktu']
            })

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

@app.route('/hapus/<int:id>', methods=['DELETE'])
def hapus_presensi(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM presensi WHERE id = ?', (id,))
        conn.commit()
        conn.close()

        return jsonify({'message': 'Data berhasil dihapus'})

    except Exception as e:
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM presensi')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM presensi WHERE keterangan = ?', ('Hadir',))
        hadir = cursor.fetchone()[0]
        
        conn.close()

        return jsonify({
            'total': total,
            'hadir': hadir
        })

    except Exception as e:
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

# Initialize the app
if __name__ == '__main__':
    with app.app_context():
        init_db()
    print("🚀 Server running at http://localhost:5000")
    print("📊 Presensi System Ready!")
    app.run(debug=True, host='0.0.0.0', port=5000)  