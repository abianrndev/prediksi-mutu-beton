# =============================================================
# app.py - Flask Main Application
# Sistem Pakar Prediksi Kuat Tekan Beton
# Metode: Fuzzy Logic Mamdani
# =============================================================

from flask import Flask, render_template, request, jsonify
from fuzzy_engine import FuzzyBetonPredictor
from config import VARIABLE_RANGES, MUTU_BETON
import traceback

# ─────────────────────────────────────────────
# INISIALISASI FLASK & FUZZY ENGINE
# ─────────────────────────────────────────────
app = Flask(__name__)

# Inisialisasi predictor sekali saja saat server start
# (agar tidak rebuild MF setiap request)
predictor = FuzzyBetonPredictor()

print("✅ Fuzzy Engine berhasil diinisialisasi.")


# ──��──────────────────────────────────────────
# HELPER: VALIDASI INPUT
# ─────────────────────────────────────────────
def validate_inputs(data: dict) -> tuple[bool, str]:
    """
    Validasi nilai input sesuai range yang diizinkan.

    Args:
        data (dict): data input dari request

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    required_fields = {
        'cement':           ('Cement',           *VARIABLE_RANGES['cement']),
        'water':            ('Water',            *VARIABLE_RANGES['water']),
        'coarse_aggregate': ('Coarse Aggregate', *VARIABLE_RANGES['coarse_aggregate']),
        'fine_aggregate':   ('Fine Aggregate',   *VARIABLE_RANGES['fine_aggregate']),
        'age':              ('Age',              *VARIABLE_RANGES['age']),
    }

    for field, (label, min_val, max_val) in required_fields.items():
        # Cek keberadaan field
        if field not in data:
            return False, f"Field '{label}' tidak ditemukan."

        # Cek tipe data numerik
        try:
            value = float(data[field])
        except (ValueError, TypeError):
            return False, f"Field '{label}' harus berupa angka."

        # Cek range
        if not (min_val <= value <= max_val):
            return False, (
                f"Nilai '{label}' ({value}) di luar range yang diizinkan "
                f"({min_val} – {max_val})."
            )

    return True, ""


# ─────────────────────────────────────────────
# HELPER: FORMAT MEMBERSHIP DEGREES UNTUK FRONTEND
# ─────────────────────────────────────────────
def format_membership(membership_degrees: dict) -> dict:
    """
    Format derajat keanggotaan agar mudah ditampilkan di frontend.
    Hanya menampilkan term dengan derajat > 0.

    Args:
        membership_degrees (dict): hasil fuzzifikasi dari engine

    Returns:
        dict: membership degrees yang sudah diformat
    """
    formatted = {}
    label_map = {
        'cement':           'Cement',
        'water':            'Water',
        'coarse_aggregate': 'Coarse Aggregate',
        'fine_aggregate':   'Fine Aggregate',
        'age':              'Age',
    }

    for var, terms in membership_degrees.items():
        label = label_map.get(var, var)
        formatted[label] = {
            term: round(degree, 4)
            for term, degree in terms.items()
            if degree > 0
        }

    return formatted


# ─────────────────────────────────────────────
# ROUTE: HOME
# ─────────────────────────────────────────────
@app.route('/')
def index():
    """
    Route utama: tampilkan halaman form input.
    """
    # Kirim informasi range ke template untuk validasi frontend
    ranges = {
        'cement':           VARIABLE_RANGES['cement'],
        'water':            VARIABLE_RANGES['water'],
        'coarse_aggregate': VARIABLE_RANGES['coarse_aggregate'],
        'fine_aggregate':   VARIABLE_RANGES['fine_aggregate'],
        'age':              VARIABLE_RANGES['age'],
    }
    return render_template('index.html', ranges=ranges)


# ─────────────────────────────────────────────
# ROUTE: PREDICT (POST)
# ─────────────────────────────────────────────
@app.route('/predict', methods=['POST'])
def predict():
    """
    Route prediksi: terima input JSON, jalankan inferensi fuzzy,
    kembalikan hasil prediksi dalam format JSON.

    Request Body (JSON):
        {
            "cement":           float,
            "water":            float,
            "coarse_aggregate": float,
            "fine_aggregate":   float,
            "age":              float
        }

    Response (JSON):
        {
            "success":     bool,
            "strength_mpa": float,
            "mutu":        str,
            "membership":  dict,
            "active_rules": list,
            "chart_data":  dict,
            "error":       str  (hanya jika gagal)
        }
    """
    try:
        # ── Ambil data dari request ──────────────
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body kosong atau bukan JSON.'
            }), 400

        # ── Validasi input ───────────────────────
        is_valid, error_msg = validate_inputs(data)
        if not is_valid:
            return jsonify({
                'success': False,
                'error': error_msg
            }), 422

        # ── Parsing nilai input ──────────────────
        cement           = float(data['cement'])
        water            = float(data['water'])
        coarse_aggregate = float(data['coarse_aggregate'])
        fine_aggregate   = float(data['fine_aggregate'])
        age              = float(data['age'])

        # ── Jalankan inferensi fuzzy ─────────────
        result = predictor.predict(
            cement=cement,
            water=water,
            coarse_aggregate=coarse_aggregate,
            fine_aggregate=fine_aggregate,
            age=age
        )

        # ── Format membership degrees ────────────
        membership_formatted = format_membership(result['membership_degrees'])

        # ── Format active rules untuk frontend ───
        active_rules_formatted = [
            {
                'rule_no':         r['rule_no'],
                'firing_strength': r['firing_strength'],
                'consequence':     r['consequence'].replace('_', ' '),
                'conditions':      {
                    k: v for k, v in r['conditions'].items()
                },
            }
            for r in result['rule_activations']
        ]

        # ── Susun response ───────────────────────
        response = {
            'success':      True,
            'strength_mpa': result['strength_mpa'],
            'mutu':         result['mutu'],
            'membership':   membership_formatted,
            'active_rules': active_rules_formatted,
            'total_active_rules': len(active_rules_formatted),
            'chart_data': {
                'x': result['strength_universe'],
                'y': result['aggregated_output'],
            },
            'inputs': {
                'cement':           cement,
                'water':            water,
                'coarse_aggregate': coarse_aggregate,
                'fine_aggregate':   fine_aggregate,
                'age':              age,
            }
        }

        return jsonify(response), 200

    except Exception as e:
        # Log error ke console server
        print(f"[ERROR] /predict: {str(e)}")
        traceback.print_exc()

        return jsonify({
            'success': False,
            'error':   f'Terjadi kesalahan pada server: {str(e)}'
        }), 500


# ─────────────────────────────────────────────
# ROUTE: INFO (GET) - Opsional untuk debugging
# ─────────────────────────────────────────────
@app.route('/info', methods=['GET'])
def info():
    """
    Route info: menampilkan informasi sistem dalam format JSON.
    Berguna untuk debugging dan dokumentasi API.
    """
    return jsonify({
        'system':  'Sistem Pakar Prediksi Kuat Tekan Beton',
        'method':  'Fuzzy Logic Mamdani',
        'version': '1.0.0',
        'inputs': {
            'cement':           {'unit': 'kg/m³', 'range': VARIABLE_RANGES['cement']},
            'water':            {'unit': 'kg/m³', 'range': VARIABLE_RANGES['water']},
            'coarse_aggregate': {'unit': 'kg/m³', 'range': VARIABLE_RANGES['coarse_aggregate']},
            'fine_aggregate':   {'unit': 'kg/m³', 'range': VARIABLE_RANGES['fine_aggregate']},
            'age':              {'unit': 'hari',  'range': VARIABLE_RANGES['age']},
        },
        'output': {
            'strength': {'unit': 'MPa', 'range': VARIABLE_RANGES['strength']},
        },
        'mutu_beton': [
            {'mutu': m, 'min_mpa': mn, 'max_mpa': mx if mx != float('inf') else '>45'}
            for m, mn, mx in MUTU_BETON
        ],
        'total_rules': 45,
    }), 200


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == '__main__':
    print("=" * 55)
    print("  🏗️  Sistem Pakar Prediksi Kuat Tekan Beton")
    print("  📐  Metode: Fuzzy Logic Mamdani")
    print("  🌐  URL: http://127.0.0.1:5000")
    print("=" * 55)
    app.run(debug=True, host='0.0.0.0', port=5000)