import pandas as pd
import numpy as np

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

def main(file_path, output_path, bobot):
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

    # Simpan hasil ke file Excel
    hasil.to_excel(output_path, index=False)

    # Tampilkan hasil di terminal tanpa menampilkan index
    print("Hasil perhitungan telah disimpan ke:", output_path)
    print(hasil.to_string(index=False))

# File input dan output
file_path = 'Book1.xlsx'
output_path = 'Hasil Perhitungan.xlsx'

# Bobot kriteria untuk tiga kriteria
bobot = np.array([0.4, 0.4, 0.2])

main(file_path, output_path, bobot)