from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'rahasia123'

# folder upload
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ================= DATABASE =================
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS santri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT,
            orang_tua TEXT,
            nisn TEXT,
            ttl TEXT,
            sekolah TEXT,
            alamat TEXT,
            no_hp TEXT,
            foto TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ================= ROUTE =================
@app.route('/')
def home():
    return redirect('/login')

# LOGIN
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username.strip() == 'admin' and password.strip() == 'tanya adminpondoknya':
            session['login'] = True
            return redirect('/form')
        else:
            return "Login gagal!"

    return render_template('login.html')

# FORM
@app.route('/form')
def form():
    if not session.get('login'):
        return redirect('/login')
    return render_template('form.html')

# SIMPAN DATA + FOTO
@app.route('/submit', methods=['POST'])
def submit():
    if not session.get('login'):
        return redirect('/login')

    nama = request.form['nama']
    orang_tua = request.form['orang_tua']
    nisn = request.form['nisn']
    ttl = request.form['ttl']
    sekolah = request.form['sekolah']
    alamat = request.form['alamat']
    no_hp = request.form['no_hp']

    # FOTO
    foto = request.files['foto']
    filename = secure_filename(foto.filename)
    foto.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    # SIMPAN KE DATABASE
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO santri (nama, orang_tua, nisn, ttl, sekolah, alamat, no_hp, foto)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (nama, orang_tua, nisn, ttl, sekolah, alamat, no_hp, filename))

    conn.commit()
    conn.close()

    return redirect('/data')

# TAMPIL DATA
@app.route('/data')
def data():
    if not session.get('login'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM santri")
    data = c.fetchall()
    conn.close()

    return render_template('data.html', data=data)

# HAPUS DATA
@app.route('/hapus/<int:id>')
def hapus(id):
    if not session.get('login'):
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("DELETE FROM santri WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/data')

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# RUN
if __name__ == '__main__':
    app.run(debug=True)