# =============================================================
# config.py - Konfigurasi Membership Function dan Fuzzy Rules
# Sistem Pakar Prediksi Kuat Tekan Beton
# Metode: Fuzzy Logic Mamdani
# =============================================================

# ─────────────────────────────────────────────
# RANGE VARIABEL INPUT & OUTPUT
# ─────────────────────────────────────────────
VARIABLE_RANGES = {
    'cement':          (102, 540),
    'water':           (121, 247),
    'coarse_aggregate':(801, 1145),
    'fine_aggregate':  (594, 993),
    'age':             (1, 365),
    'strength':        (0, 85),
}

# ─────────────────────────────────────────────
# MEMBERSHIP FUNCTIONS (Triangular)
# Format: [a, b, c] → trimf(x, [a, b, c])
# ─────────────────────────────────────────────
MEMBERSHIP_FUNCTIONS = {

    # --- INPUT: Cement (kg/m³) ---
    'cement': {
        'Rendah': [102.0, 102.0, 272.9],
        'Sedang': [192.4, 272.9, 350.0],
        'Tinggi': [272.9, 540.0, 540.0],
    },

    # --- INPUT: Water (kg/m³) ---
    'water': {
        'Rendah': [121.8, 121.8, 185.0],
        'Sedang': [164.9, 185.0, 192.0],
        'Tinggi': [185.0, 247.0, 247.0],
    },

    # --- INPUT: Coarse Aggregate (kg/m³) ---
    'coarse_aggregate': {
        'Rendah': [801.0, 801.0, 968.0],
        'Sedang': [932.0, 968.0, 1029.4],
        'Tinggi': [968.0, 1145.0, 1145.0],
    },

    # --- INPUT: Fine Aggregate (kg/m³) ---
    'fine_aggregate': {
        'Rendah': [594.0, 594.0, 779.5],
        'Sedang': [731.0, 779.5, 824.0],
        'Tinggi': [779.5, 992.6, 992.6],
    },

    # --- INPUT: Age (hari) ---
    'age': {
        'Muda':  [1.0,  1.0,  28.0],
        'Sedang':[7.0,  28.0, 56.0],
        'Tua':   [28.0, 365.0, 365.0],
    },

    # --- OUTPUT: Strength (MPa) ---
    'strength': {
				'Sangat_Rendah': [2.3,  2.3,  14.2],
				'Rendah':        [10.0, 18.0, 26.0],
				'Sedang':        [23.7, 34.4, 46.1],
				'Tinggi':        [40.0, 52.0, 64.0],
				'Sangat_Tinggi': [55.0, 70.0, 82.6],
		},
}

# ─────────────────────────────────────────────
# FUZZY RULES (45 Rules)
# Format setiap rule (dict):
#   'conditions': { variabel: term, ... }
#   'consequence': term output strength
# ─────────────────────────────────────────────
FUZZY_RULES = [

    # ── Kategori 1: Cement TINGGI (R1–R15) ──────────────────
    {   # R1
        'conditions': {'cement': 'Tinggi', 'water': 'Rendah', 'age': 'Tua'},
        'consequence': 'Sangat_Tinggi'
    },
    {   # R2
        'conditions': {'cement': 'Tinggi', 'water': 'Rendah', 'age': 'Sedang'},
        'consequence': 'Sangat_Tinggi'
    },
    {   # R3
        'conditions': {'cement': 'Tinggi', 'water': 'Rendah', 'age': 'Muda'},
        'consequence': 'Tinggi'
    },
    {   # R4
        'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'age': 'Tua'},
    		'consequence': 'Sangat_Tinggi'
    },
    {   # R5
        'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'age': 'Sedang'},
    		'consequence': 'Tinggi'
    },
    {   # R6
        'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'age': 'Muda'},
        'consequence': 'Sedang'
    },
    {   # R7
        'conditions': {'cement': 'Tinggi', 'water': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Sedang'
    },
    {   # R8
        'conditions': {'cement': 'Tinggi', 'water': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Sedang'
    },
    {   # R9
        'conditions': {'cement': 'Tinggi', 'water': 'Tinggi', 'age': 'Muda'},
        'consequence': 'Rendah'
    },
    {   # R10
        'conditions': {'cement': 'Tinggi', 'water': 'Rendah', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Sangat_Tinggi'
    },
    {   # R11
        'conditions': {'cement': 'Tinggi', 'water': 'Rendah', 'fine_aggregate': 'Sedang', 'age': 'Tua'},
        'consequence': 'Sangat_Tinggi'
    },
    {   # R12
        'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'coarse_aggregate': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Tinggi'
    },
    {   # R13
        'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'coarse_aggregate': 'Rendah', 'age': 'Sedang'},
        'consequence': 'Sedang'
    },
    {   # R14
        'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'fine_aggregate': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Tinggi'
    },
    {   # R15
        'conditions': {'cement': 'Tinggi', 'water': 'Tinggi', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Tinggi'
    },

    # ── Kategori 2: Cement SEDANG (R16–R30) ─────────────────
    {   # R16
         'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'age': 'Tua'},
    			'consequence': 'Sangat_Tinggi'
    },
    {   # R17
        'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'age': 'Sedang'},
        'consequence': 'Tinggi'
    },
    {   # R18
        'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'age': 'Muda'},
        'consequence': 'Sedang'
    },
    {   # R19
        'conditions': {'cement': 'Sedang', 'water': 'Sedang', 'age': 'Tua'},
    		'consequence': 'Tinggi'
    },
    {   # R20
      'conditions': {'cement': 'Sedang', 'water': 'Sedang', 'age': 'Sedang'},
    	'consequence': 'Tinggi'
    },
    {   # R21
        'conditions': {'cement': 'Sedang', 'water': 'Sedang', 'age': 'Muda'},
        'consequence': 'Rendah'
    },
    {   # R22
        'conditions': {'cement': 'Sedang', 'water': 'Tinggi', 'age': 'Tua'},
    		'consequence': 'Sedang'
    },
    {   # R23
        'conditions': {'cement': 'Sedang', 'water': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Rendah'
    },
    {   # R24
        'conditions': {'cement': 'Sedang', 'water': 'Tinggi', 'age': 'Muda'},
        'consequence': 'Sangat_Rendah'
    },
    {   # R25
        'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Tinggi'
    },
    {   # R26
        'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'fine_aggregate': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Tinggi'
    },
    {   # R27
        'conditions': {'cement': 'Sedang', 'water': 'Sedang', 'coarse_aggregate': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Sedang'
    },
    {   # R28
        'conditions': {'cement': 'Sedang', 'water': 'Sedang', 'coarse_aggregate': 'Rendah', 'age': 'Sedang'},
        'consequence': 'Rendah'
    },
    {   # R29
        'conditions': {'cement': 'Sedang', 'water': 'Tinggi', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Sedang'
    },
    {   # R30
        'conditions': {'cement': 'Sedang', 'water': 'Tinggi', 'fine_aggregate': 'Rendah', 'age': 'Muda'},
        'consequence': 'Sangat_Rendah'
    },

    # ── Kategori 3: Cement RENDAH (R31–R45) ─────────────────
    {   # R31
        'conditions': {'cement': 'Rendah', 'water': 'Rendah', 'age': 'Tua'},
    		'consequence': 'Tinggi'
    },
    {   # R32
        'conditions': {'cement': 'Rendah', 'water': 'Rendah', 'age': 'Sedang'},
        'consequence': 'Sedang'
    },
    {   # R33
        'conditions': {'cement': 'Rendah', 'water': 'Rendah', 'age': 'Muda'},
        'consequence': 'Rendah'
    },
    {   # R34
         'conditions': {'cement': 'Rendah', 'water': 'Sedang', 'age': 'Tua'},
    			'consequence': 'Rendah'
    },
    {   # R35
        'conditions': {'cement': 'Rendah', 'water': 'Sedang', 'age': 'Sedang'},
        'consequence': 'Rendah'
    },
    {   # R36
        'conditions': {'cement': 'Rendah', 'water': 'Sedang', 'age': 'Muda'},
        'consequence': 'Sangat_Rendah'
    },
    {   # R37
         'conditions': {'cement': 'Rendah', 'water': 'Tinggi', 'age': 'Tua'},
    			'consequence': 'Rendah' 
    },
    {   # R38
        'conditions': {'cement': 'Rendah', 'water': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Sangat_Rendah'
    },
    {   # R39
        'conditions': {'cement': 'Rendah', 'water': 'Tinggi', 'age': 'Muda'},
        'consequence': 'Sangat_Rendah'
    },
    {   # R40
        'conditions': {'cement': 'Rendah', 'water': 'Rendah', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Sedang'
    },
    {   # R41
        'conditions': {'cement': 'Rendah', 'water': 'Rendah', 'fine_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Sedang'
    },
    {   # R42
        'conditions': {'cement': 'Rendah', 'water': 'Sedang', 'coarse_aggregate': 'Tinggi', 'age': 'Sedang'},
        'consequence': 'Rendah'
    },
    {   # R43
        'conditions': {'cement': 'Rendah', 'water': 'Sedang', 'fine_aggregate': 'Rendah', 'age': 'Muda'},
        'consequence': 'Sangat_Rendah'
    },
    {   # R44
        'conditions': {'cement': 'Rendah', 'water': 'Tinggi', 'coarse_aggregate': 'Rendah', 'age': 'Muda'},
        'consequence': 'Sangat_Rendah'
    },
    {   # R45
        'conditions': {'cement': 'Rendah', 'water': 'Tinggi', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
        'consequence': 'Rendah'
    },
		# R46 — Tinggi+Tinggi+Sedang → Tinggi (cover K-350/400)
	{
		'conditions': {'cement': 'Tinggi', 'water': 'Tinggi', 'age': 'Sedang'},
		'consequence': 'Tinggi'   # sebelumnya: Sedang (R8)
	},

		# R47 — Sedang+Rendah+Sedang+Tinggi_CA → Tinggi
	{
		'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'coarse_aggregate': 'Sedang', 'age': 'Sedang'},
		'consequence': 'Tinggi'
	},

		# R48 — Sedang+Sedang+Tua+Tinggi_FA → Tinggi
	{
		'conditions': {'cement': 'Sedang', 'water': 'Sedang', 'fine_aggregate': 'Tinggi', 'age': 'Tua'},
		'consequence': 'Tinggi'
	},

		# R49 — Tinggi+Sedang+Sedang+Tinggi_CA → Sangat_Tinggi
	{
		'conditions': {'cement': 'Tinggi', 'water': 'Sedang', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
		'consequence': 'Sangat_Tinggi'
	},

		# R50 — Sedang+Rendah+Tinggi_CA+Tua → Sangat_Tinggi
	{
		'conditions': {'cement': 'Sedang', 'water': 'Rendah', 'coarse_aggregate': 'Tinggi', 'age': 'Tua'},
		'consequence': 'Sangat_Tinggi'
	},
]

# KLASIFIKASI MUTU BETON
# Format: (label, min_mpa, max_mpa)
# ─────────────────────────────────────────────
MUTU_BETON = [
    ('K-175', 0,    17.5),
    ('K-225', 17.5, 22.5),
    ('K-250', 22.5, 25.0),
    ('K-300', 25.0, 30.0),
    ('K-350', 30.0, 35.0),
    ('K-400', 35.0, 40.0),
    ('K-450', 40.0, 45.0),
    ('K-500', 45.0, float('inf')),
]

# ─────────────────────────────────────────────
# PATH DATASET
# ─────────────────────────────────────────────
DATASET_PATH = 'data/Concrete_Data.xls'

# Nama kolom dataset (sesuaikan dengan header Excel)
DATASET_COLUMNS = {
    'cement':           'Cement (component 1)(kg in a m^3 mixture)',
    'water':            'Water  (component 4)(kg in a m^3 mixture)',
    'coarse_aggregate': 'Coarse Aggregate  (component 6)(kg in a m^3 mixture)',
    'fine_aggregate':   'Fine Aggregate (component 7)(kg in a m^3 mixture)',
    'age':              'Age (day)',
    'strength':         'Concrete compressive strength(MPa, megapascals) ',
}