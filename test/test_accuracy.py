# =============================================================
# test_accuracy.py - Script Pengujian Akurasi
# Sistem Pakar Prediksi Kuat Tekan Beton
# Metode: Fuzzy Logic Mamdani
# =============================================================
# Cara menjalankan:
#   cd concrete-fuzzy-predictor
#   python tests/test_accuracy.py
# =============================================================

import sys
import os
import time
import pandas as pd
import numpy as np

# ── Tambahkan root project ke sys.path ──────────────────────
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fuzzy_engine import FuzzyBetonPredictor
from config import DATASET_COLUMNS, DATASET_PATH, MUTU_BETON


# ────────────────────���────────────────────────
# HELPER: KLASIFIKASI MUTU DARI NILAI AKTUAL
# ─────────────────────────────────────────────
def classify_mutu(strength_mpa: float) -> str:
    """
    Mengklasifikasikan nilai MPa aktual ke dalam mutu beton.

    Args:
        strength_mpa (float): nilai kuat tekan aktual (MPa)

    Returns:
        str: label mutu beton
    """
    for mutu, min_val, max_val in MUTU_BETON:
        if min_val <= strength_mpa < max_val:
            return mutu
    return 'K-500'


# ─────────────────────────────────────────────
# HELPER: CLAMP INPUT KE RANGE YANG VALID
# ─────────────────────────────────────────────
def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    Membatasi nilai input agar tidak melebihi range yang diizinkan.

    Args:
        value   (float): nilai input
        min_val (float): batas bawah
        max_val (float): batas atas

    Returns:
        float: nilai yang sudah di-clamp
    """
    return max(min_val, min(max_val, value))


# ─────────────────────────────────────────────
# LOAD DATASET
# ─────────────────────────────────────────────
def load_dataset(path: str) -> pd.DataFrame:
    """
    Membaca dataset dari file Excel.

    Args:
        path (str): path ke file .xls / .xlsx

    Returns:
        pd.DataFrame: dataset yang sudah dibersihkan
    """
    print(f"\n📂 Membaca dataset dari: {path}")

    if not os.path.exists(path):
        raise FileNotFoundError(f"File tidak ditemukan: {path}")

    # Baca file Excel (support .xls dan .xlsx)
    ext = os.path.splitext(path)[1].lower()
    if ext == '.xls':
        df = pd.read_excel(path, engine='xlrd')
    else:
        df = pd.read_excel(path, engine='openpyxl')

    print(f"✅ Dataset berhasil dibaca: {len(df)} baris, {len(df.columns)} kolom")
    print(f"   Kolom: {list(df.columns)}")

    # Hapus baris dengan nilai NaN
    df_clean = df.dropna().reset_index(drop=True)
    dropped  = len(df) - len(df_clean)
    if dropped > 0:
        print(f"⚠️  {dropped} baris dihapus karena mengandung NaN.")

    return df_clean


# ─────────────────────────────────────────────
# METRIC: MAPE
# ─────────────────────────────────────────────
def calculate_mape(actual: np.ndarray, predicted: np.ndarray) -> float:
    """
    Mean Absolute Percentage Error (MAPE).

    Args:
        actual    (np.ndarray): nilai aktual
        predicted (np.ndarray): nilai prediksi

    Returns:
        float: MAPE dalam persen (%)
    """
    # Hindari pembagian dengan nol
    mask   = actual != 0
    mape   = np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100
    return round(float(mape), 4)


# ─────────────────────────────────────────────
# METRIC: MAE
# ─────────────────────────────────────────────
def calculate_mae(actual: np.ndarray, predicted: np.ndarray) -> float:
    """
    Mean Absolute Error (MAE).

    Args:
        actual    (np.ndarray): nilai aktual
        predicted (np.ndarray): nilai prediksi

    Returns:
        float: MAE dalam MPa
    """
    mae = np.mean(np.abs(actual - predicted))
    return round(float(mae), 4)


# ─────────────────────────────────────────────
# METRIC: RMSE
# ──────────────────────────────────────���──────
def calculate_rmse(actual: np.ndarray, predicted: np.ndarray) -> float:
    """
    Root Mean Square Error (RMSE).

    Args:
        actual    (np.ndarray): nilai aktual
        predicted (np.ndarray): nilai prediksi

    Returns:
        float: RMSE dalam MPa
    """
    rmse = np.sqrt(np.mean((actual - predicted) ** 2))
    return round(float(rmse), 4)


# ─────────────────────────────────────────────
# METRIC: AKURASI KLASIFIKASI MUTU
# ─────────────────────────────────────────────
def calculate_classification_accuracy(
    actual_mutu: list, predicted_mutu: list
) -> dict:
    """
    Menghitung akurasi klasifikasi mutu beton.

    Args:
        actual_mutu    (list): mutu aktual
        predicted_mutu (list): mutu prediksi

    Returns:
        dict: {
            'accuracy'         : float,  # akurasi keseluruhan (%)
            'correct'          : int,    # jumlah prediksi benar
            'total'            : int,    # total sampel
            'per_class'        : dict,   # akurasi per kelas mutu
            'confusion_summary': dict,   # ringkasan confusion
        }
    """
    correct = sum(a == p for a, p in zip(actual_mutu, predicted_mutu))
    total   = len(actual_mutu)
    accuracy = round((correct / total) * 100, 4) if total > 0 else 0.0

    # Akurasi per kelas
    classes = sorted(set(actual_mutu))
    per_class = {}
    for cls in classes:
        cls_actual    = [a for a in actual_mutu if a == cls]
        cls_predicted = [p for a, p in zip(actual_mutu, predicted_mutu) if a == cls]
        cls_correct   = sum(a == p for a, p in zip(cls_actual, cls_predicted))
        per_class[cls] = {
            'total':    len(cls_actual),
            'correct':  cls_correct,
            'accuracy': round((cls_correct / len(cls_actual)) * 100, 2) if cls_actual else 0.0,
        }

    # Ringkasan confusion (prediksi salah terbanyak)
    confusion = {}
    for a, p in zip(actual_mutu, predicted_mutu):
        if a != p:
            key = f"{a} → {p}"
            confusion[key] = confusion.get(key, 0) + 1

    confusion_sorted = dict(
        sorted(confusion.items(), key=lambda x: x[1], reverse=True)[:10]
    )

    return {
        'accuracy':          accuracy,
        'correct':           correct,
        'total':             total,
        'per_class':         per_class,
        'confusion_summary': confusion_sorted,
    }


# ─────────────────────────────────────────────
# MAIN: JALANKAN PENGUJIAN
# ─────────────────────────────────────────────
def run_test(sample_size: int = None, verbose: bool = False):
    """
    Menjalankan pengujian akurasi sistem fuzzy terhadap dataset.

    Args:
        sample_size (int)  : jumlah sampel yang diuji (None = semua)
        verbose     (bool) : tampilkan detail per sampel
    """
    print("=" * 60)
    print("  🧪 PENGUJIAN AKURASI SISTEM FUZZY")
    print("     Sistem Pakar Prediksi Kuat Tekan Beton")
    print("=" * 60)

    # ── Load dataset ─────────────────────────────────────────
    df = load_dataset(DATASET_PATH)

    # Ambil kolom yang relevan
    cols = DATASET_COLUMNS
    df_input = df[[
        cols['cement'],
        cols['water'],
        cols['coarse_aggregate'],
        cols['fine_aggregate'],
        cols['age'],
        cols['strength'],
    ]].copy()

    # Rename kolom untuk kemudahan akses
    df_input.columns = ['cement', 'water', 'coarse_agg', 'fine_agg', 'age', 'actual_strength']

    # Ambil subset jika sample_size ditentukan
    if sample_size and sample_size < len(df_input):
        df_input = df_input.sample(n=sample_size, random_state=42).reset_index(drop=True)
        print(f"📊 Menggunakan {sample_size} sampel (random seed=42)")
    else:
        print(f"📊 Menggunakan seluruh dataset: {len(df_input)} sampel")

    # ── Inisialisasi Fuzzy Engine ─────────────────────────────
    print("\n⚙️  Menginisialisasi Fuzzy Engine...")
    predictor = FuzzyBetonPredictor()
    print("✅ Fuzzy Engine siap.")

    # ── Loop Prediksi ─────────────────────────────────────────
    print(f"\n🔄 Memulai prediksi {len(df_input)} sampel...\n")

    actual_list    = []
    predicted_list = []
    actual_mutu    = []
    predicted_mutu = []
    errors         = []

    start_time = time.time()

    for idx, row in df_input.iterrows():
        try:
            # Clamp input ke range valid
            cement    = clamp(row['cement'],    150, 550)
            water     = clamp(row['water'],     120, 250)
            coarse    = clamp(row['coarse_agg'],800, 1150)
            fine      = clamp(row['fine_agg'],  500, 900)
            age       = clamp(row['age'],       1,   365)
            actual    = float(row['actual_strength'])

            # Prediksi
            result    = predictor.predict(cement, water, coarse, fine, age)
            predicted = result['strength_mpa']

            # Klasifikasi mutu
            act_mutu  = classify_mutu(actual)
            pred_mutu = result['mutu']

            actual_list.append(actual)
            predicted_list.append(predicted)
            actual_mutu.append(act_mutu)
            predicted_mutu.append(pred_mutu)

            # Verbose mode: tampilkan detail per sampel
            if verbose:
                status = "✅" if act_mutu == pred_mutu else "❌"
                print(
                    f"  [{idx+1:4d}] "
                    f"Aktual={actual:6.2f} MPa ({act_mutu:5s}) | "
                    f"Prediksi={predicted:6.2f} MPa ({pred_mutu:5s}) {status}"
                )

        except Exception as e:
            errors.append({'index': idx, 'error': str(e)})
            if verbose:
                print(f"  [{idx+1:4d}] ⚠️  ERROR: {e}")

    elapsed = time.time() - start_time

    # ── Hitung Metrik ─────────────────────────────────────────
    actual_arr    = np.array(actual_list)
    predicted_arr = np.array(predicted_list)

    mape     = calculate_mape(actual_arr, predicted_arr)
    mae      = calculate_mae(actual_arr, predicted_arr)
    rmse     = calculate_rmse(actual_arr, predicted_arr)
    cls_result = calculate_classification_accuracy(actual_mutu, predicted_mutu)

    # ── Cetak Laporan ─────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  📊 HASIL PENGUJIAN AKURASI")
    print("=" * 60)

    print(f"\n  Total Sampel Diuji  : {len(actual_list)}")
    print(f"  Error / Gagal       : {len(errors)}")
    print(f"  Waktu Eksekusi      : {elapsed:.2f} detik")
    print(f"  Rata-rata / sampel  : {elapsed/max(len(actual_list),1)*1000:.2f} ms")

    print(f"\n  ┌────────────────────────────────���────┐")
    print(f"  │  METRIK REGRESI                     │")
    print(f"  ├─────────────────────────────────────┤")
    print(f"  │  MAE   : {mae:8.4f} MPa              │")
    print(f"  │  RMSE  : {rmse:8.4f} MPa              │")
    print(f"  │  MAPE  : {mape:8.4f} %                │")
    print(f"  └─────────────────────────────────────┘")

    print(f"\n  ┌─────────────────────────────────────┐")
    print(f"  │  AKURASI KLASIFIKASI MUTU BETON     │")
    print(f"  ├─────────────────────────────────────┤")
    print(f"  │  Benar : {cls_result['correct']:4d} / {cls_result['total']:4d} sampel          │")
    print(f"  │  Akurasi: {cls_result['accuracy']:7.2f} %                  │")
    print(f"  └─────────────────────────────────────┘")

    print("\n  📋 Akurasi Per Kelas Mutu:")
    print(f"  {'Mutu':<8} {'Total':>6} {'Benar':>6} {'Akurasi':>10}")
    print(f"  {'─'*8} {'─'*6} {'─'*6} {'─'*10}")
    for mutu_cls, stats in sorted(cls_result['per_class'].items()):
        print(
            f"  {mutu_cls:<8} {stats['total']:>6} {stats['correct']:>6} "
            f"{stats['accuracy']:>9.2f}%"
        )

    if cls_result['confusion_summary']:
        print("\n  🔀 Top Kesalahan Klasifikasi (Aktual → Prediksi):")
        for pair, count in cls_result['confusion_summary'].items():
            print(f"     {pair} : {count}x")

    if errors:
        print(f"\n  ⚠️  {len(errors)} sampel gagal diproses:")
        for err in errors[:5]:
            print(f"     Index {err['index']}: {err['error']}")

    print("\n" + "=" * 60)

    # ── Simpan Hasil ke CSV ───────────────────────────────────
    save_results_to_csv(df_input, actual_list, predicted_list,
                        actual_mutu, predicted_mutu)

    return {
        'mae':      mae,
        'rmse':     rmse,
        'mape':     mape,
        'accuracy': cls_result['accuracy'],
        'per_class': cls_result['per_class'],
    }


# ─────────────────────────────────────────────
# SIMPAN HASIL KE CSV
# ─────────────────────────────────────────────
def save_results_to_csv(
    df_input, actual_list, predicted_list, actual_mutu, predicted_mutu
):
    """
    Menyimpan hasil prediksi ke file CSV untuk analisis lebih lanjut.

    Args:
        df_input        : DataFrame input
        actual_list     : list nilai aktual
        predicted_list  : list nilai prediksi
        actual_mutu     : list mutu aktual
        predicted_mutu  : list mutu prediksi
    """
    n = len(actual_list)
    df_result = df_input.iloc[:n].copy()

    df_result['predicted_strength'] = predicted_list
    df_result['actual_mutu']        = actual_mutu
    df_result['predicted_mutu']     = predicted_mutu
    df_result['abs_error']          = np.abs(
        np.array(actual_list) - np.array(predicted_list)
    )
    df_result['correct_class']      = [
        a == p for a, p in zip(actual_mutu, predicted_mutu)
    ]

    output_path = os.path.join(
        os.path.dirname(__file__), 'hasil_pengujian.csv'
    )
    df_result.to_csv(output_path, index=False)
    print(f"\n  💾 Hasil disimpan ke: {output_path}")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='Pengujian Akurasi Sistem Fuzzy Prediksi Kuat Tekan Beton'
    )
    parser.add_argument(
        '--sample', type=int, default=None,
        help='Jumlah sampel yang diuji (default: semua)'
    )
    parser.add_argument(
        '--verbose', action='store_true',
        help='Tampilkan detail prediksi per sampel'
    )
    args = parser.parse_args()

    run_test(sample_size=args.sample, verbose=args.verbose)