from flask import Flask, render_template, request, redirect, url_for, send_file, session
from flask import send_from_directory
import pandas as pd
import numpy as np
import os

app = Flask(__name__)

app.secret_key = '123'

USERNAME = 'admin'
PASSWORD = 'admin'
UPLOAD_FOLDER = 'uploads'

def hitung_preferensi(a, b, tipe_preferensi='usual'):
    if tipe_preferensi == 'usual':
        return np.where(a > b, 1, 0)
    return np.zeros_like(a)

def hitung_flows(data, bobot):
    jumlah_alternatif = data.shape[0]
    weighted_data = data * bobot

    preference_matrix = np.sum(weighted_data[:, np.newaxis, :] > weighted_data[np.newaxis, :, :], axis=2)

    leaving_flow = np.sum(preference_matrix, axis=1) / (jumlah_alternatif - 1)
    entering_flow = np.sum(preference_matrix, axis=0) / (jumlah_alternatif - 1)
    net_flow = leaving_flow - entering_flow

    return leaving_flow, entering_flow, net_flow

def hitung_hasil(file_path, bobot):
    data = pd.read_excel(file_path)

    # Ambil nama alternatif dan prodi
    alternatif_names = data['ALTERNATIF']
    prodi_names = data['PRODI']

    # Ambil nilai kriteria (mengabaikan kolom Nama dan Prodi)
    criteria_data = data.drop(columns=['ALTERNATIF', 'PRODI'])

    # Normalisasi data
    data_normalisasi = (criteria_data - criteria_data.min()) / (criteria_data.max() - criteria_data.min())

    # Hitung leaving flow, entering flow, dan net flow
    leaving_flow, entering_flow, net_flow = hitung_flows(data_normalisasi.values, bobot)

    # Buat DataFrame hasil
    hasil = pd.DataFrame({
        'ALTERNATIF': alternatif_names,
        'PRODI': prodi_names,
        'Leaving Flow': leaving_flow,
        'Entering Flow': entering_flow,
        'Net Flow': net_flow
    })

    # Urutkan berdasarkan Net Flow
    hasil = hasil.sort_values(by='Net Flow', ascending=False).reset_index(drop=True)
    
    # Tambahkan kolom ranking
    hasil['Ranking'] = hasil.index + 1

    return hasil

@app.route('/')
def index():
    return redirect('/login')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    return render_template('index.html')

@app.route('/upload_read', methods=['GET', 'POST'])
def upload_read():
    if 'username' not in session:
        return redirect('/login')
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        if file:
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)
            session['uploaded_file'] = file.filename
            return redirect('/show_file')
    return render_template('index.html')

@app.route('/upload_download', methods=['GET', 'POST'])
def upload_download():
    if 'username' not in session:
        return redirect('/login')
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        if file:
            input_path = os.path.join(UPLOAD_FOLDER, file.filename)
            output_path = os.path.join(UPLOAD_FOLDER, 'Hasil Perhitungan.xlsx')
            file.save(input_path)
            
            # bobot kriteria untuk tiga kriteria
            bobot = np.array([0.4, 0.4, 0.2])
            
            hasil = hitung_hasil(input_path, bobot)
            hasil.to_excel(output_path, index=False)

            session['uploaded_file'] = 'Hasil Perhitungan.xlsx'
            return redirect('/download')
    return render_template('hitung.html')

# Route for login page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == USERNAME and password == PASSWORD:
            session['username'] = username
            return redirect('/home')
        else:
            return render_template('login.html', error='Invalid username or password')
    return render_template('login.html', error=None)

# Route for home page
@app.route('/home')
def home():
    if 'username' not in session:
        return redirect('/login')
    return render_template('home.html')

# Route for tentang page
@app.route('/tentang')
def tentang():
    if 'username' not in session:
        return redirect('/login')
    return render_template('tentang.html')

# Route for hitung page
@app.route('/hitung')
def hitung():
    if 'username' not in session:
        return redirect('/login')
    return render_template('hitung.html')

def read_excel_file(file_path):
    df = pd.read_excel(file_path)
    data = df.to_dict(orient='records')
    return data

# Route to show uploaded file
@app.route('/show_file')
def show_file():
    if 'uploaded_file' not in session:
        return redirect('/upload_read')
    file_path = os.path.join(UPLOAD_FOLDER, session['uploaded_file'])
    data = read_excel_file(file_path)
    return render_template('show_file.html', data=data)

# Route to show calculation result
@app.route('/show_hasil')
def show_hasil():
    if 'hasil_perhitungan' not in session:
        return redirect('/upload_download')
    hasil = session['hasil_perhitungan']
    return render_template('show_hasil.html', hasil=hasil)


# Route to download the file
@app.route('/download')
def download():
    if 'uploaded_file' not in session:
        return redirect('/upload_download')
    file_path = os.path.join(UPLOAD_FOLDER, session['uploaded_file'])
    return send_file(file_path, as_attachment=True)

# Route for logout
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/login')

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)
