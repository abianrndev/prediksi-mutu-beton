// =============================================================
// script.js - Frontend Logic
// Sistem Pakar Prediksi Kuat Tekan Beton
// Metode: Fuzzy Logic Mamdani
// =============================================================

'use strict';

// ─────────────────────────────────────────────
// DOM ELEMENTS
// ─────────────────────────────────────────────
const formPrediksi      = document.getElementById('formPrediksi');
const btnPredict        = document.getElementById('btnPredict');
const btnReset          = document.getElementById('btnReset');
const alertError        = document.getElementById('alertError');
const alertErrorMsg     = document.getElementById('alertErrorMsg');
const placeholderResult = document.getElementById('placeholderResult');
const panelHasil        = document.getElementById('panelHasil');

// Result elements
const resultMPa         = document.getElementById('resultMPa');
const resultMutu        = document.getElementById('resultMutu');
const resultMutuDesc    = document.getElementById('resultMutuDesc');
const membershipTable   = document.getElementById('membershipTable');
const rulesTableBody    = document.getElementById('rulesTableBody');
const badgeRules        = document.getElementById('badgeRules');

// Chart instance (disimpan agar bisa di-destroy sebelum update)
let defuzzChart = null;


// ─────────────────────────────────────────────
// KONSTANTA
// ─────────────────────────────────────────────

/** Deskripsi singkat mutu beton */
const MUTU_DESC = {
    'K-175': 'Beton non-struktural ringan',
    'K-225': 'Beton struktural ringan',
    'K-250': 'Pondasi & lantai ringan',
    'K-300': 'Kolom & balok standar',
    'K-350': 'Struktur bangunan menengah',
    'K-400': 'Struktur bangunan berat',
    'K-450': 'Jembatan & infrastruktur',
    'K-500': 'Struktur khusus / prestressed',
};

/** Warna badge per consequence */
const CONSEQUENCE_CLASS = {
    'Sangat Rendah': 'badge-sangat-rendah',
    'Rendah':        'badge-rendah',
    'Sedang':        'badge-sedang',
    'Tinggi':        'badge-tinggi',
    'Sangat Tinggi': 'badge-sangat-tinggi',
};

/** Label tampilan variabel */
const VAR_LABEL = {
    'cement':           'Cement',
    'water':            'Water',
    'coarse_aggregate': 'Coarse Aggregate',
    'fine_aggregate':   'Fine Aggregate',
    'age':              'Age',
};


// ─────────────────────────────────────────────
// EVENT: SUBMIT FORM
// ─────────────────────────────────────────────
formPrediksi.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Validasi HTML5 native
    if (!formPrediksi.checkValidity()) {
        formPrediksi.classList.add('was-validated');
        return;
    }

    hideError();
    setLoadingState(true);

    try {
        const payload = collectInputs();
        const result  = await fetchPrediction(payload);
        renderResult(result);
    } catch (err) {
        showError(err.message || 'Terjadi kesalahan. Silakan coba lagi.');
    } finally {
        setLoadingState(false);
    }
});


// ─────────────────────────────────────────────
// EVENT: RESET FORM
// ─────────────────────────────────────────────
btnReset.addEventListener('click', () => {
    formPrediksi.classList.remove('was-validated');
    hideError();
    hidePanelHasil();
});


// ─────────────────────────────────────────────
// COLLECT INPUTS
// ─────────────────────────────────────────────

/**
 * Mengambil semua nilai input dari form.
 * @returns {Object} payload untuk dikirim ke /predict
 */
function collectInputs() {
    return {
        cement:           parseFloat(document.getElementById('cement').value),
        water:            parseFloat(document.getElementById('water').value),
        coarse_aggregate: parseFloat(document.getElementById('coarse_aggregate').value),
        fine_aggregate:   parseFloat(document.getElementById('fine_aggregate').value),
        age:              parseFloat(document.getElementById('age').value),
    };
}


// ─────────────────────────────────────────────
// FETCH: POST KE /predict
// ─────────────────────────────────────────────

/**
 * Mengirim request POST ke endpoint /predict.
 * @param {Object} payload - data input beton
 * @returns {Promise<Object>} hasil prediksi dari server
 */
async function fetchPrediction(payload) {
    const response = await fetch('/predict', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok || !data.success) {
        throw new Error(data.error || `Server error: ${response.status}`);
    }

    return data;
}


// ─────────────────────────────────────────────
// RENDER HASIL
// ─────────────────────────────────────────────

/**
 * Menampilkan seluruh hasil prediksi ke UI.
 * @param {Object} data - response dari /predict
 */
function renderResult(data) {
    renderMainResult(data.strength_mpa, data.mutu);
    renderDefuzzChart(data.chart_data, data.strength_mpa);
    renderMembershipTable(data.membership);
    renderRulesTable(data.active_rules);

    // Tampilkan panel hasil, sembunyikan placeholder
    placeholderResult.classList.add('d-none');
    panelHasil.classList.remove('d-none');

    // Scroll ke hasil di mobile
    if (window.innerWidth < 992) {
        panelHasil.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}


// ─────────────────────────────────────────────
// RENDER: HASIL UTAMA (MPa & Mutu)
// ─────────────────────────────────────────────

/**
 * Menampilkan nilai kuat tekan dan mutu beton.
 * @param {number} mpa  - kuat tekan (MPa)
 * @param {string} mutu - label mutu beton
 */
function renderMainResult(mpa, mutu) {
    resultMPa.textContent  = mpa.toFixed(2);
    resultMutu.textContent = mutu;
    resultMutuDesc.textContent = MUTU_DESC[mutu] || '';

    // Warna dinamis berdasarkan nilai MPa
    resultMPa.className = 'fw-bold fs-2 ' + getMpaColorClass(mpa);
}

/**
 * Menentukan warna teks berdasarkan nilai MPa.
 * @param {number} mpa
 * @returns {string} Bootstrap text color class
 */
function getMpaColorClass(mpa) {
    if (mpa < 17.5) return 'text-secondary';
    if (mpa < 25)   return 'text-warning';
    if (mpa < 35)   return 'text-info';
    if (mpa < 45)   return 'text-primary';
    return 'text-success';
}


// ─────────────────────────────────────────────
// RENDER: CHART DEFUZZIFIKASI
// ─────────────────────────────────────────────

/**
 * Menggambar grafik output fuzzy (aggregated) menggunakan Chart.js.
 * Garis vertikal menunjukkan hasil defuzzifikasi (centroid).
 * @param {Object} chartData  - { x: [...], y: [...] }
 * @param {number} crispValue - nilai hasil defuzzifikasi
 */
function renderDefuzzChart(chartData, crispValue) {
    const ctx = document.getElementById('chartDefuzz').getContext('2d');

    // Destroy chart lama jika ada
    if (defuzzChart) {
        defuzzChart.destroy();
        defuzzChart = null;
    }

    // Downsample data agar chart ringan (ambil setiap 5 titik)
    const step    = 5;
    const xData   = chartData.x.filter((_, i) => i % step === 0);
    const yData   = chartData.y.filter((_, i) => i % step === 0);

    defuzzChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: xData.map(v => v.toFixed(1)),
            datasets: [
                {
                    label:           'Fungsi Agregat',
                    data:            yData,
                    borderColor:     'rgba(13, 110, 253, 0.8)',
                    backgroundColor: 'rgba(13, 110, 253, 0.15)',
                    borderWidth:     2,
                    fill:            true,
                    tension:         0.3,
                    pointRadius:     0,
                },
                {
                    // Garis vertikal: centroid
                    label:       `Centroid (${crispValue.toFixed(2)} MPa)`,
                    data:        xData.map(v => Math.abs(v - crispValue) < (85 / xData.length) * step ? 1 : null),
                    borderColor: 'rgba(220, 53, 69, 0.85)',
                    borderWidth: 2,
                    borderDash:  [5, 5],
                    pointRadius: 0,
                    fill:        false,
                    tension:     0,
                    spanGaps:    false,
                },
            ],
        },
        options: {
            responsive: true,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    labels: { font: { size: 11 } },
                },
                tooltip: {
                    callbacks: {
                        title: (items) => `Strength: ${items[0].label} MPa`,
                        label: (item)  => `${item.dataset.label}: ${item.formattedValue}`,
                    },
                },
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text:    'Kuat Tekan (MPa)',
                        font:    { size: 11 },
                    },
                    ticks: {
                        maxTicksLimit: 10,
                        font: { size: 10 },
                    },
                },
                y: {
                    title: {
                        display: true,
                        text:    'Derajat Keanggotaan (μ)',
                        font:    { size: 11 },
                    },
                    min: 0,
                    max: 1,
                    ticks: { font: { size: 10 } },
                },
            },
        },
    });
}


// ─────────────────────────────────────────────
// RENDER: MEMBERSHIP TABLE
// ─────────────────────────────────────────────

/**
 * Menampilkan derajat keanggotaan input sebagai progress bar.
 * @param {Object} membership - { 'Cement': { 'Rendah': 0.3, ... }, ... }
 */
function renderMembershipTable(membership) {
    membershipTable.innerHTML = '';

    for (const [varLabel, terms] of Object.entries(membership)) {
        // Jika tidak ada term aktif, skip
        if (Object.keys(terms).length === 0) continue;

        const varDiv = document.createElement('div');
        varDiv.className = 'membership-variable';

        // Label variabel
        const labelEl = document.createElement('div');
        labelEl.className   = 'membership-var-label';
        labelEl.textContent = varLabel;
        varDiv.appendChild(labelEl);

        // Baris per term
        for (const [term, degree] of Object.entries(terms)) {
            const pct = (degree * 100).toFixed(1);

            const row = document.createElement('div');
            row.className = 'membership-term-row';
            row.innerHTML = `
                <span class="membership-term-name">${term}</span>
                <div class="membership-bar-wrap">
                    <div class="membership-bar" style="width: ${pct}%"></div>
                </div>
                <span class="membership-degree-val">${degree.toFixed(4)}</span>
            `;
            varDiv.appendChild(row);
        }

        membershipTable.appendChild(varDiv);
    }
}


// ─────────────────────────────────────────────
// RENDER: RULES TABLE
// ─────────────────────────────────────────────

/**
 * Menampilkan tabel rules yang aktif beserta firing strength.
 * @param {Array} rules - array rule aktif dari server
 */
function renderRulesTable(rules) {
    rulesTableBody.innerHTML = '';
    badgeRules.textContent   = `${rules.length} rules`;

    if (rules.length === 0) {
        rulesTableBody.innerHTML = `
            <tr>
                <td colspan="4" class="text-center text-muted py-3">
                    Tidak ada rule yang aktif.
                </td>
            </tr>`;
        return;
    }

    // Urutkan berdasarkan firing strength tertinggi
    const sorted = [...rules].sort((a, b) => b.firing_strength - a.firing_strength);

    for (const rule of sorted) {
        const condStr      = formatConditions(rule.conditions);
        const consLabel    = rule.consequence;
        const badgeClass   = CONSEQUENCE_CLASS[consLabel] || 'bg-secondary';
        const fsPct        = (rule.firing_strength * 100).toFixed(1);

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td class="text-center fw-bold text-muted">R${rule.rule_no}</td>
            <td class="small">${condStr}</td>
            <td class="text-center">
                <span class="badge badge-consequence ${badgeClass}">
                    ${consLabel}
                </span>
            </td>
            <td class="text-center">
                <div class="d-flex align-items-center gap-1 justify-content-center">
                    <div class="fs-bar-wrap">
                        <div class="fs-bar" style="width: ${fsPct}%"></div>
                    </div>
                    <small>${rule.firing_strength.toFixed(4)}</small>
                </div>
            </td>
        `;
        rulesTableBody.appendChild(tr);
    }
}

/**
 * Memformat objek conditions menjadi string yang mudah dibaca.
 * @param {Object} conditions - { cement: 'Tinggi', water: 'Rendah', ... }
 * @returns {string} contoh: "Cement=Tinggi, Water=Rendah"
 */
function formatConditions(conditions) {
    return Object.entries(conditions)
        .map(([k, v]) => {
            const label = VAR_LABEL[k] || k;
            return `<span class="text-primary fw-semibold">${label}</span>=<em>${v}</em>`;
        })
        .join(', ');
}


// ─────────────────────────────────────────────
// UI HELPERS
// ─────────────────────────────────────────────

/**
 * Set state loading pada tombol prediksi.
 * @param {boolean} isLoading
 */
function setLoadingState(isLoading) {
    if (isLoading) {
        btnPredict.classList.add('loading');
        btnPredict.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2" role="status"></span>
            Memproses...
        `;
    } else {
        btnPredict.classList.remove('loading');
        btnPredict.innerHTML = `
            <i class="bi bi-cpu me-2"></i>
            Prediksi Kuat Tekan
        `;
    }
}

/**
 * Tampilkan pesan error.
 * @param {string} message
 */
function showError(message) {
    alertErrorMsg.textContent = message;
    alertError.classList.remove('d-none');
}

/**
 * Sembunyikan pesan error.
 */
function hideError() {
    alertError.classList.add('d-none');
    alertErrorMsg.textContent = '';
}

/**
 * Sembunyikan panel hasil dan tampilkan placeholder.
 */
function hidePanelHasil() {
    panelHasil.classList.add('d-none');
    placeholderResult.classList.remove('d-none');

    // Reset chart
    if (defuzzChart) {
        defuzzChart.destroy();
        defuzzChart = null;
    }
}