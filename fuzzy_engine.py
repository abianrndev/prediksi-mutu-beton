# =============================================================
# fuzzy_engine.py - Fuzzy Inference System (Mamdani)
# Sistem Pakar Prediksi Kuat Tekan Beton
# Metode: Fuzzy Logic Mamdani + Defuzzifikasi Centroid
# =============================================================

import numpy as np
import skfuzzy as fuzz
from config import MEMBERSHIP_FUNCTIONS, FUZZY_RULES, VARIABLE_RANGES, MUTU_BETON


class FuzzyBetonPredictor:
    """
    Kelas utama untuk prediksi kuat tekan beton
    menggunakan metode Fuzzy Logic Mamdani.
    """

    def __init__(self):
        """Inisialisasi universe of discourse dan membership functions."""
        self._build_universe()
        self._build_membership_functions()

    # ─────────────────────────────────────────────
    # SETUP UNIVERSE OF DISCOURSE
    # ─────────────────────────────────────────────
    def _build_universe(self):
        """Membuat universe of discourse untuk setiap variabel."""
        ranges = VARIABLE_RANGES

        self.universe = {
            'cement':           np.linspace(ranges['cement'][0],           ranges['cement'][1],           1000),
            'water':            np.linspace(ranges['water'][0],            ranges['water'][1],            1000),
            'coarse_aggregate': np.linspace(ranges['coarse_aggregate'][0], ranges['coarse_aggregate'][1], 1000),
            'fine_aggregate':   np.linspace(ranges['fine_aggregate'][0],   ranges['fine_aggregate'][1],   1000),
            'age':              np.linspace(ranges['age'][0],              ranges['age'][1],              1000),
            'strength':         np.linspace(ranges['strength'][0],         ranges['strength'][1],         1000),
        }

    # ─────────────────────────────────────────────
    # SETUP MEMBERSHIP FUNCTIONS
    # ─────────────────────────────────────────────
    def _build_membership_functions(self):
        """
        Membangun membership function dari konfigurasi.
        Hasil disimpan di self.mf[variabel][term] → array nilai keanggotaan.
        """
        self.mf = {}
        mf_config = MEMBERSHIP_FUNCTIONS

        for variable, terms in mf_config.items():
            self.mf[variable] = {}
            universe = self.universe[variable]

            for term, params in terms.items():
                # Triangular membership function: trimf(x, [a, b, c])
                self.mf[variable][term] = fuzz.trimf(universe, params)

    # ─────────────────────────────────────────────
    # FUZZIFIKASI
    # ─────────────────────────────────────────────
    def _fuzzify(self, inputs: dict) -> dict:
        """
        Fuzzifikasi: hitung derajat keanggotaan setiap input
        terhadap setiap term linguistik.

        Args:
            inputs (dict): {'cement': nilai, 'water': nilai, ...}

        Returns:
            dict: {'cement': {'Rendah': 0.3, 'Sedang': 0.7, ...}, ...}
        """
        membership_degrees = {}

        for variable, value in inputs.items():
            membership_degrees[variable] = {}
            universe = self.universe[variable]

            for term, mf_array in self.mf[variable].items():
                # Interpolasi untuk mendapat derajat keanggotaan pada nilai input
                degree = fuzz.interp_membership(universe, mf_array, value)
                membership_degrees[variable][term] = degree

        return membership_degrees

    # ─────────────────────────────────────────────
    # EVALUASI RULES (Implikasi Mamdani)
    # ─────────────────────────────────────────────
    def _evaluate_rules(self, membership_degrees: dict) -> dict:
        """
        Evaluasi semua fuzzy rules menggunakan operator AND (minimum).
        Implikasi Mamdani: clipping output MF berdasarkan firing strength.

        Args:
            membership_degrees (dict): hasil fuzzifikasi

        Returns:
            dict: {'Sangat_Rendah': array, 'Rendah': array, ...}
                  Aggregasi semua rule yang aktif per term output
        """
        strength_universe = self.universe['strength']

        # Inisialisasi aggregated output per term strength
        aggregated = {
            term: np.zeros_like(strength_universe)
            for term in self.mf['strength'].keys()
        }

        for i, rule in enumerate(FUZZY_RULES):
            conditions   = rule['conditions']
            consequence  = rule['consequence']

            # ── Hitung firing strength (AND = minimum) ──
            firing_strength = 1.0
            for variable, term in conditions.items():
                degree = membership_degrees.get(variable, {}).get(term, 0.0)
                firing_strength = min(firing_strength, degree)

            # ── Skip rule jika tidak aktif ──
            if firing_strength == 0.0:
                continue

            # ── Implikasi: clip output MF dengan firing strength ──
            output_mf  = self.mf['strength'][consequence]
            clipped_mf = np.fmin(firing_strength, output_mf)

            # ── Agregasi: gabungkan dengan OR (maximum) ──
            aggregated[consequence] = np.fmax(aggregated[consequence], clipped_mf)

        return aggregated

    # ─────────────────────────────────────────────
    # AGREGASI OUTPUT
    # ─────────────────────────────────────────────
    def _aggregate(self, aggregated_rules: dict) -> np.ndarray:
        """
        Menggabungkan seluruh output fuzzy dari semua term
        menjadi satu fungsi agregat tunggal.

        Args:
            aggregated_rules (dict): output per term dari evaluasi rules

        Returns:
            np.ndarray: fungsi agregat tunggal
        """
        strength_universe = self.universe['strength']
        aggregated_output = np.zeros_like(strength_universe)

        for term_mf in aggregated_rules.values():
            aggregated_output = np.fmax(aggregated_output, term_mf)

        return aggregated_output

    # ─────────────────────────────────────────────
    # DEFUZZIFIKASI (Centroid)
    # ─────────────────────────────────────────────
    def _defuzzify(self, aggregated_output: np.ndarray) -> float:
        """
        Defuzzifikasi menggunakan metode Centroid (Center of Gravity).

        Args:
            aggregated_output (np.ndarray): fungsi agregat tunggal

        Returns:
            float: nilai crisp kuat tekan (MPa)
        """
        strength_universe = self.universe['strength']

        # Centroid defuzzification
        crisp_value = fuzz.defuzz(strength_universe, aggregated_output, 'centroid')
        return round(float(crisp_value), 4)

    # ─────────────────────────────────────────────
    # KLASIFIKASI MUTU BETON
    # ─────────────────────────────────────────────
    def _classify_mutu(self, strength_mpa: float) -> str:
        """
        Mengklasifikasikan kuat tekan ke dalam mutu beton (K-175 s/d K-500).

        Args:
            strength_mpa (float): nilai kuat tekan hasil defuzzifikasi (MPa)

        Returns:
            str: label mutu beton (misal 'K-300')
        """
        for mutu, min_val, max_val in MUTU_BETON:
            if min_val <= strength_mpa < max_val:
                return mutu
        return 'K-500'  # fallback untuk nilai sangat tinggi

    # ─────────────────────────────────────────────
    # MAIN: METHOD PREDICT
    # ─────────────────────────────────────────────
    def predict(self, cement: float, water: float,
                coarse_aggregate: float, fine_aggregate: float,
                age: float) -> dict:
        """
        Metode utama prediksi kuat tekan beton.

        Args:
            cement           (float): kadar semen (kg/m³), range 150–550
            water            (float): kadar air (kg/m³), range 120–250
            coarse_aggregate (float): agregat kasar (kg/m³), range 800–1150
            fine_aggregate   (float): agregat halus (kg/m³), range 500–900
            age              (float): umur beton (hari), range 1–365

        Returns:
            dict: {
                'strength_mpa'      : float,   # kuat tekan (MPa)
                'mutu'              : str,     # klasifikasi mutu beton
                'membership_degrees': dict,    # derajat keanggotaan input
                'rule_activations'  : list,    # rules yang aktif
                'aggregated_output' : list,    # fungsi agregat (untuk chart)
                'strength_universe' : list,    # universe strength (untuk chart)
            }
        """
        inputs = {
            'cement':           cement,
            'water':            water,
            'coarse_aggregate': coarse_aggregate,
            'fine_aggregate':   fine_aggregate,
            'age':              age,
        }

        # ── Step 1: Fuzzifikasi ──────────────────
        membership_degrees = self._fuzzify(inputs)

        # ── Step 2: Evaluasi Rules ───────────────
        aggregated_rules = self._evaluate_rules(membership_degrees)

        # ── Step 3: Agregasi Output ──────────────
        aggregated_output = self._aggregate(aggregated_rules)

        # ── Step 4: Defuzzifikasi ────────────────
        strength_mpa = self._defuzzify(aggregated_output)

        # ── Step 5: Klasifikasi Mutu ─────────────
        mutu = self._classify_mutu(strength_mpa)

        # ── Step 6: Kumpulkan rule yang aktif ────
        rule_activations = self._get_active_rules(membership_degrees)

        return {
            'strength_mpa':       strength_mpa,
            'mutu':               mutu,
            'membership_degrees': membership_degrees,
            'rule_activations':   rule_activations,
            'aggregated_output':  aggregated_output.tolist(),
            'strength_universe':  self.universe['strength'].tolist(),
        }

    # ─────────────────────────────────────────────
    # HELPER: AMBIL RULES YANG AKTIF
    # ─────────────────────────────────────────────
    def _get_active_rules(self, membership_degrees: dict) -> list:
        """
        Mengambil daftar rules yang aktif beserta firing strength-nya.

        Args:
            membership_degrees (dict): hasil fuzzifikasi

        Returns:
            list: [{'rule_no': int, 'firing_strength': float,
                    'consequence': str, 'conditions': dict}, ...]
        """
        active_rules = []

        for i, rule in enumerate(FUZZY_RULES):
            conditions  = rule['conditions']
            consequence = rule['consequence']

            firing_strength = 1.0
            for variable, term in conditions.items():
                degree = membership_degrees.get(variable, {}).get(term, 0.0)
                firing_strength = min(firing_strength, degree)

            if firing_strength > 0.0:
                active_rules.append({
                    'rule_no':        i + 1,
                    'firing_strength': round(firing_strength, 6),
                    'consequence':    consequence,
                    'conditions':     conditions,
                })

        return active_rules


# ─────────────────────────────────────────────
# QUICK TEST (jalankan langsung: python fuzzy_engine.py)
# ─────────────────────────────────────────────
if __name__ == '__main__':
    predictor = FuzzyBetonPredictor()

    result = predictor.predict(
        cement=400,
        water=150,
        coarse_aggregate=1050,
        fine_aggregate=700,
        age=28
    )

    print("=" * 50)
    print(f"  Kuat Tekan  : {result['strength_mpa']} MPa")
    print(f"  Mutu Beton  : {result['mutu']}")
    print(f"  Rules Aktif : {len(result['rule_activations'])} rules")
    print("=" * 50)
    print("\nDerajat Keanggotaan Input:")
    for var, terms in result['membership_degrees'].items():
        print(f"  {var}:")
        for term, degree in terms.items():
            if degree > 0:
                print(f"    {term}: {degree:.4f}")
    print("\nRules yang Aktif:")
    for r in result['rule_activations']:
        print(f"  R{r['rule_no']:02d} | FS={r['firing_strength']:.4f} | → {r['consequence']}")