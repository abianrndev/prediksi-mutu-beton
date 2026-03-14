# =============================================================
# analyze_dataset.py
# Analisis distribusi dataset untuk tuning MF
# Jalankan: python tools/analyze_dataset.py
# =============================================================

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import numpy as np
from config import DATASET_PATH, DATASET_COLUMNS

def analyze():
    # Load dataset
    df = pd.read_excel(DATASET_PATH, engine='xlrd')
    df = df.dropna().reset_index(drop=True)

    cols = DATASET_COLUMNS
    variables = {
        'cement':           cols['cement'],
        'water':            cols['water'],
        'coarse_aggregate': cols['coarse_aggregate'],
        'fine_aggregate':   cols['fine_aggregate'],
        'age':              cols['age'],
        'strength':         cols['strength'],
    }

    print("=" * 65)
    print("  📊 ANALISIS DISTRIBUSI DATASET")
    print("=" * 65)

    for var, col in variables.items():
        data = df[col]
        p25  = np.percentile(data, 25)
        p50  = np.percentile(data, 50)
        p75  = np.percentile(data, 75)
        p10  = np.percentile(data, 10)
        p90  = np.percentile(data, 90)

        print(f"\n  🔹 {var.upper()} ({col})")
        print(f"     Min    : {data.min():.2f}")
        print(f"     P10    : {p10:.2f}")
        print(f"     P25    : {p25:.2f}  ← batas bawah 'Sedang'")
        print(f"     Median : {p50:.2f}  ← puncak 'Sedang'")
        print(f"     P75    : {p75:.2f}  ← batas atas 'Sedang'")
        print(f"     P90    : {p90:.2f}")
        print(f"     Max    : {data.max():.2f}")
        print(f"     Mean   : {data.mean():.2f}")
        print(f"     Std    : {data.std():.2f}")

        # Saran MF otomatis
        min_val = data.min()
        max_val = data.max()
        print(f"\n     💡 Saran MF:")
        print(f"     'Rendah': [{min_val:.1f}, {min_val:.1f}, {p50:.1f}]")
        print(f"     'Sedang': [{p25:.1f}, {p50:.1f}, {p75:.1f}]")
        print(f"     'Tinggi': [{p50:.1f}, {max_val:.1f}, {max_val:.1f}]")

    print("\n" + "=" * 65)

if __name__ == '__main__':
    analyze()