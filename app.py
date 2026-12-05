import json
import math
from datetime import datetime

import pandas as pd
import streamlit as st

try:
    from zoneinfo import ZoneInfo

    ZONA = ZoneInfo("Asia/Jakarta")
except Exception:  # tzdata tidak tersedia
    ZONA = None

st.set_page_config(
    page_title="Ongkos Bensin | Kalkulator Biaya BBM",
    page_icon="⛽",
    layout="wide",
)

# =====================================
# DATA REFERENSI (semua angka adalah perkiraan awal dan bisa diedit)
# =====================================
# model: (konsumsi km/liter, kapasitas tangki liter)
MODEL = {
    "Motor": {
        "Matic kecil (110 cc)": (50.0, 4.2),
        "Matic 125-150 cc": (42.0, 5.5),
        "Matic besar atau maxi (155 cc ke atas)": (37.0, 8.0),
        "Bebek atau sport (150 cc)": (40.0, 10.0),
        "Isi sendiri": (40.0, 6.0),
    },
    "Mobil": {
        "City car (1.0-1.2 L)": (16.0, 33.0),
        "Hatchback atau sedan (1.5 L)": (13.0, 40.0),
        "MPV (1.5 L)": (12.0, 43.0),
        "SUV atau MPV besar (2.0 L ke atas)": (9.0, 55.0),
        "Isi sendiri": (12.0, 40.0),
    },
}

# jenis BBM: (harga per liter, kg CO2 per liter)
BBM = {
    "Pertalite": (10000, 2.3),
    "Pertamax": (12500, 2.3),
    "Pertamax Turbo": (13500, 2.3),
    "Dexlite": (13500, 2.7),
    "Harga sendiri": (10000, 2.3),
}

# pengali konsumsi: makin besar makin boros
LALU_LINTAS = {"Lancar": 0.95, "Normal": 1.0, "Padat": 1.15, "Macet parah": 1.3}
FAKTOR_AC = 1.08
FAKTOR_BAWAAN = 1.05

MODEL_AWAL = "Matic kecil (110 cc)"
DEFAULTS = {
    "kendaraan": "Motor",
    "model": MODEL_AWAL,
    "jenis_bbm": "Pertalite",
    "konsumsi": MODEL["Motor"][MODEL_AWAL][0],
    "tangki": MODEL["Motor"][MODEL_AWAL][1],
    "harga": BBM["Pertalite"][0],
    "jarak": 100.0,
    "rute": "Satu arah",
    "mode": "Sekali saja",
    "hari_bulan": 22,
    "lalu_lintas": "Normal",
    "ac": False,
    "bawaan": False,
    "biaya_lain": 0,
    "penumpang": 1,
    "cadangan": 0,
    "nama_trip": "",
    "bantu_metode": "Isi bensin sampai penuh",
    "bantu_km": 150.0,
    "bantu_satuan": "Liter",
    "bantu_liter": 3.5,
    "bantu_rupiah": 35000,
    "bantu_rp_isi": 20000,
    "bantu_hari": 4,
    "bantu_km_hari": 30.0,
    "bantu_dash": 40.0,
    "bantu_dash_satuan": "km/liter",
}
METODE_BANTU = ["Isi bensin sampai penuh", "Kebiasaan isi bensin", "Angka di dashboard"]

ss = st.session_state
for _k, _v in DEFAULTS.items():
    ss.setdefault(_k, _v)
ss.setdefault("riwayat", [])
ss.setdefault("hapus_idx", 0)
ss.setdefault("yakin_hapus", False)


# =====================================
# FORMAT GAYA INDONESIA (1.234,5)
# =====================================
def angka(nilai: float, desimal: int = 0) -> str:
    teks = f"{nilai:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def rupiah(nilai: float) -> str:
    return f"Rp {angka(nilai)}"


# =====================================
# LOGIKA PERHITUNGAN
# =====================================
def hitung(jarak, pulang_pergi, konsumsi, harga, faktor=1.0, biaya_lain=0,
           penumpang=1, co2=2.3, tangki=5.0, cadangan=0):
    jarak_total = jarak * 2 if pulang_pergi else jarak
    konsumsi_efektif = konsumsi / faktor
    liter = jarak_total / konsumsi_efektif * (1 + cadangan / 100)
    biaya_bbm = liter * harga
    total = biaya_bbm + biaya_lain
    return {
        "jarak_total": jarak_total,
        "konsumsi_efektif": konsumsi_efektif,
        "liter": liter,
        "biaya_bbm": biaya_bbm,
        "total": total,
        "per_orang": total / penumpang,
        "per_km": biaya_bbm / jarak_total,
        "co2": liter * co2,
        "jarak_tangki": tangki * konsumsi_efektif,
        "tangki_terpakai": liter / tangki,
    }


def faktor_boros(kendaraan):
    f = LALU_LINTAS[ss["lalu_lintas"]]
    if kendaraan == "Mobil" and ss["ac"]:
        f *= FAKTOR_AC
    if ss["bawaan"]:
        f *= FAKTOR_BAWAAN
    return f


def ambil_parameter():
    return {
        "jarak": ss["jarak"],
        "pulang_pergi": ss["rute"] == "Pulang-pergi",
        "konsumsi": ss["konsumsi"],
        "harga": ss["harga"],
        "faktor": faktor_boros(ss["kendaraan"]),
        "biaya_lain": ss["biaya_lain"],
        "penumpang": ss["penumpang"],
        "co2": BBM[ss["jenis_bbm"]][1],
        "tangki": ss["tangki"],
        "cadangan": ss["cadangan"],
    }


# =====================================
# CALLBACK
# =====================================

def konsumsi_dari_bantuan():
    """Kembalikan (km per liter atau None, pesan kesalahan atau None)."""
    metode = ss["bantu_metode"]
    harga = ss["harga"]
    if metode == METODE_BANTU[0]:
        if ss["bantu_satuan"] == "Liter":
            liter = ss["bantu_liter"]
        elif harga > 0:
            liter = ss["bantu_rupiah"] / harga
        else:
            return None, "Isi harga per liter di bawah dulu, supaya rupiah bisa diubah jadi liter."
        nilai = ss["bantu_km"] / liter
    elif metode == METODE_BANTU[1]:
        if harga <= 0:
            return None, "Isi harga per liter di bawah dulu."
        liter = ss["bantu_rp_isi"] / harga
        nilai = ss["bantu_km_hari"] * ss["bantu_hari"] / liter
    else:
        v = ss["bantu_dash"]
        nilai = v if ss["bantu_dash_satuan"] == "km/liter" else 100 / v
    if not 1 <= nilai <= 120:
        return None, f"Hasilnya {angka(nilai, 1)} km/liter, tampak tidak wajar. Periksa lagi angka yang diisi."
    return nilai, None


def pakai_konsumsi():
    nilai, _ = konsumsi_dari_bantuan()
    if nilai:
        ss["konsumsi"] = round(nilai, 1)
        st.toast(f"Konsumsi diatur ke {angka(nilai, 1)} km/liter")


def ganti_kendaraan():
    ss["model"] = list(MODEL[ss["kendaraan"]])[0]
    ganti_model()


def ganti_model():
    konsumsi, tangki = MODEL[ss["kendaraan"]][ss["model"]]
    ss["konsumsi"] = konsumsi
    ss["tangki"] = tangki


def ganti_bbm():
    if ss["jenis_bbm"] != "Harga sendiri":
        ss["harga"] = BBM[ss["jenis_bbm"]][0]


def reset_semua():
    for k, v in DEFAULTS.items():
        ss[k] = v


def sekarang():
    return datetime.now(ZONA).strftime("%Y-%m-%d %H:%M") if ZONA else datetime.now().strftime("%Y-%m-%d %H:%M")


def simpan_perjalanan():
    h = hitung(**ambil_parameter())
    nama = ss["nama_trip"].strip() or f"Perjalanan {len(ss['riwayat']) + 1}"
    ss["riwayat"].append({
        "waktu": sekarang(),
        "nama": nama,
        "kendaraan": ss["kendaraan"],
        "model": ss["model"],
        "bbm": ss["jenis_bbm"],
        "rute": ss["rute"],
        "jarak": round(h["jarak_total"], 1),
        "liter": round(h["liter"], 2),
        "total": round(h["total"]),
        "penumpang": ss["penumpang"],
        "per_orang": round(h["per_orang"]),
    })
    ss["nama_trip"] = ""
    st.toast(f"Tersimpan: {nama}")


def hapus_terpilih():
    idx = ss["hapus_idx"]
    if 0 <= idx < len(ss["riwayat"]):
        nama = ss["riwayat"].pop(idx)["nama"]
        st.toast(f"Dihapus: {nama}")
    ss["hapus_idx"] = 0


def hapus_semua():
    ss["riwayat"] = []
    ss["hapus_idx"] = 0
    ss["yakin_hapus"] = False
    st.toast("Riwayat dikosongkan")


# =====================================
# TAMPILAN
# =====================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,400&display=swap');

:root {
    --tinta: #2a1040;
    --ungu: #4a1d73;
    --magenta: #b8217f;
    --kaca: rgba(255, 255, 255, 0.55);
    --garis: rgba(42, 16, 64, 0.16);
}

.stApp {
    color-scheme: light;
    background: linear-gradient(145deg, #ffc4de 0%, #e9b3f2 45%, #a98ae8 100%);
    background-attachment: fixed;
    color: var(--tinta);
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.2rem; max-width: 1120px; }

/* Font: hanya elemen teks. Jangan menyentuh span agar ikon Streamlit tidak rusak. */
.stApp, .stApp p, .stApp label, .stApp li, .stApp button, .stApp input,
.stApp textarea, .stApp [data-baseweb="select"] div, .stApp [data-testid="stMarkdownContainer"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stWidgetLabel"] p, .stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricLabel"] p, .stApp [data-testid="stCaptionContainer"] {
    color: var(--tinta);
}
.stApp h3, .stApp h4 {
    font-family: 'Fraunces', serif;
    font-weight: 700;
    letter-spacing: -0.01em;
}
.stApp h4 { font-size: 1.3rem; margin-top: 0.6rem; }
.stApp [data-testid="stWidgetLabel"] p { font-weight: 600; font-size: 0.92rem; }

/* Judul */
.judul {
    font-family: 'Unbounded', sans-serif;
    font-weight: 700;
    font-size: clamp(1.9rem, 5.5vw, 3rem);
    line-height: 1.1;
    letter-spacing: -0.02em;
    margin: 0 0 0.5rem;
    color: var(--tinta);
}
.sublatar {
    font-family: 'Fraunces', serif;
    font-style: italic;
    font-size: 1.2rem;
    color: var(--ungu);
    max-width: 52ch;
    margin-bottom: 1.2rem;
}

/* Panel */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--kaca);
    border: 1px solid rgba(255, 255, 255, 0.75);
    border-radius: 16px;
    backdrop-filter: blur(10px);
}

/* Input selalu terang dan terbaca, apa pun tema browser (semua lapisan dalam ikut dipaksa) */
.stApp [data-baseweb="input"],
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="base-input"],
.stApp [data-baseweb="base-input"] > div,
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="select"] div,
.stApp [data-baseweb="textarea"],
.stApp input, .stApp textarea {
    background-color: #ffffff !important;
    color: var(--tinta) !important;
    -webkit-text-fill-color: var(--tinta) !important;
    caret-color: var(--magenta);
}
.stApp [data-baseweb="input"], .stApp [data-baseweb="select"] > div {
    border-radius: 10px;
    border: 1px solid rgba(74, 29, 115, 0.35) !important;
}
.stApp [data-baseweb="select"] svg { fill: var(--ungu) !important; }
.stApp input::placeholder { color: rgba(74, 29, 115, 0.55) !important; -webkit-text-fill-color: rgba(74, 29, 115, 0.55) !important; }
.stApp [data-testid="stNumberInput"] button {
    background: #f3e6fb !important;
    color: var(--ungu) !important;
}
.stApp [data-testid="stNumberInput"] button:hover { background: #e4ccf6 !important; }
.stApp [data-testid="stNumberInput"] button svg { fill: var(--ungu) !important; }

/* Kotak pilihan (selectbox) versi Streamlit terbaru */
.stApp [data-testid="stSelectbox"] div:has(> input) {
    background-color: #ffffff !important;
    border: 1px solid rgba(74, 29, 115, 0.35) !important;
    border-radius: 10px;
}
.stApp [data-testid="stSelectbox"] button { background: transparent !important; }
.stApp [data-testid="stSelectbox"] svg { fill: var(--ungu) !important; }

/* Ikon bantuan (?) */
.stApp [data-testid="stTooltipIcon"], .stApp [data-testid="stTooltipIcon"] * {
    background: transparent !important;
    color: var(--ungu) !important;
}
.stApp [data-testid="stTooltipIcon"] svg { fill: var(--ungu) !important; }

/* Daftar pilihan dropdown (tampil di luar .stApp) */
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="menu"] {
    background-color: #ffffff !important;
    color: #2a1040 !important;
}
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] {
    background-color: #f3e6fb !important;
}

[role="listbox"], [role="listbox"] ul, [role="listbox"] li, [role="option"],
[data-testid="stSelectboxVirtualDropdown"], [data-testid="stSelectboxVirtualDropdown"] * {
    background-color: #ffffff !important;
    color: #2a1040 !important;
    -webkit-text-fill-color: #2a1040 !important;
}
[role="option"]:hover, [role="option"][aria-selected="true"], [role="option"][data-focused="true"],
[role="option"][data-focus-visible="true"] { background-color: #f3e6fb !important; }

/* Tombol radio (struktur Streamlit terbaru) */
.stApp [data-testid="stRadioOption"] > div > div:first-child {
    background-color: #ffffff !important;
    border: 2px solid var(--ungu) !important;
}
.stApp [data-testid="stRadioOption"] > div > div:first-child > div { background-color: transparent !important; }
.stApp [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child {
    background-color: var(--magenta) !important;
    border-color: var(--magenta) !important;
}
.stApp [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child > div {
    background-color: #ffffff !important;
}

/* Kotak pesan (sukses, peringatan, info) dibuat terang dan terbaca */
.stApp [data-testid="stAlert"] {
    background-color: rgba(255, 255, 255, 0.82) !important;
    border: 1px solid var(--garis) !important;
    border-left: 5px solid var(--magenta) !important;
    border-radius: 12px;
}
.stApp [data-testid="stAlert"] *:not(svg):not(path) { color: var(--tinta) !important; background-color: transparent !important; }

/* Teks keterangan */
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * {
    color: var(--ungu) !important; opacity: 1 !important;
}

/* Tab */
.stApp button[data-baseweb="tab"] p { font-weight: 600; font-size: 1rem; color: var(--ungu); }
.stApp button[data-baseweb="tab"][aria-selected="true"] p { color: var(--tinta); }
.stApp [data-baseweb="tab-highlight"] { background-color: var(--magenta) !important; height: 3px; }
.stApp [data-baseweb="tab-border"] { background-color: var(--garis) !important; }

/* Tombol */
.stApp .stButton > button, .stApp .stDownloadButton > button {
    width: 100%;
    border-radius: 10px;
    border: 1.5px solid var(--ungu);
    background: rgba(255, 255, 255, 0.5);
    color: var(--ungu);
    font-weight: 600;
    transition: background 0.15s, color 0.15s, transform 0.1s;
}
.stApp .stButton > button:hover, .stApp .stDownloadButton > button:hover {
    background: var(--ungu); color: #fff; border-color: var(--ungu);
}
.stApp .stButton > button:active { transform: scale(0.98); }
.stApp .stButton > button:disabled { opacity: 0.45; }
.stApp :focus-visible { outline: 3px solid var(--magenta) !important; outline-offset: 2px; }

/* Expander */
.stApp [data-testid="stExpander"] details {
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.75);
    border-radius: 12px;
}
.stApp [data-testid="stExpander"] summary, .stApp [data-testid="stExpander"] summary:hover,
.stApp [data-testid="stExpander"] summary:focus, .stApp [data-testid="stExpander"] summary:active {
    background-color: transparent !important;
    color: var(--tinta) !important;
}
.stApp [data-testid="stExpander"] summary p, .stApp [data-testid="stExpander"] summary span { color: var(--tinta) !important; }
.stApp [data-testid="stExpander"] summary p { font-weight: 600; }

/* Blok hasil: satu-satunya blok gelap, jadi pusat perhatian */
.hasil {
    background: var(--tinta);
    border-radius: 18px;
    padding: 1.5rem 1.5rem 1.2rem;
    margin-bottom: 1rem;
}
.hasil .label { color: #e9c9f7 !important; font-size: 0.95rem; }
.hasil .nilai {
    font-family: 'Unbounded', sans-serif;
    font-weight: 700;
    font-size: clamp(1.8rem, 5vw, 2.7rem);
    color: #ffffff !important;
    line-height: 1.15;
    margin: 0.3rem 0 1rem;
    word-break: break-word;
}
.hasil .statistik { display: flex; gap: 1.4rem; flex-wrap: wrap; }
.hasil .statistik div { min-width: 6.5rem; }
.hasil .statistik .k { color: #e9c9f7 !important; font-size: 0.8rem; }
.hasil .statistik .v { color: #ffffff !important; font-weight: 700; font-size: 1.05rem; }

/* Indikator tangki */
.tangki { margin: 0 0 1rem; }
.tangki .teks { display: flex; justify-content: space-between; gap: 1rem; font-size: 0.9rem; margin-bottom: 0.35rem; }
.tangki .teks b { color: var(--tinta); }
.tangki .jalur { height: 14px; border-radius: 99px; background: rgba(42, 16, 64, 0.16); overflow: hidden; }
.tangki .isi { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #e0479e, #7b3fd6); transition: width 0.5s ease; }

/* Rutin */
.rutin { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.6rem; margin-bottom: 1rem; }
.rutin div { background: rgba(255,255,255,0.6); border-radius: 12px; padding: 0.7rem 0.8rem; }
.rutin .k { font-size: 0.78rem; color: var(--ungu) !important; }
.rutin .v { font-weight: 700; color: var(--tinta) !important; font-size: 0.98rem; }

/* Wawasan dan rincian */
.wawasan { margin: 0 0 0.8rem 1.1rem; padding: 0; font-size: 0.93rem; color: var(--tinta); }
.wawasan li { margin-bottom: 0.35rem; }
.baris { display: flex; justify-content: space-between; gap: 1rem; padding: 0.5rem 0; border-bottom: 1px solid var(--garis); font-size: 0.93rem; }
.baris span:first-child { color: var(--ungu); }
.baris span:last-child { font-weight: 600; text-align: right; }
.catatan { font-size: 0.85rem; color: var(--ungu); }
.kaki { text-align: center; font-size: 0.85rem; color: var(--ungu); margin-top: 2rem; }
</style>
""",
    unsafe_allow_html=True,
)

# =====================================
# HEADER
# =====================================
st.markdown('<h1 class="judul">Ongkos Bensin</h1>', unsafe_allow_html=True)
st.markdown(
    '<div class="sublatar">Hitung biaya BBM dari satu kali jalan sampai rutinitas bulananmu. '
    "Angka berubah langsung saat kamu mengetik.</div>",
    unsafe_allow_html=True,
)

tab_hitung, tab_banding, tab_riwayat, tab_panduan = st.tabs(
    ["Hitung", "Bandingkan", "Riwayat", "Panduan"]
)

# =====================================
# TAB HITUNG
# =====================================
with tab_hitung:
    kiri, kanan = st.columns([1.05, 1], gap="large")

    # ---------- INPUT ----------
    with kiri:
        with st.container(border=True):
            st.markdown("#### Kendaraan")
            a, b = st.columns(2)
            with a:
                st.radio(
                    "Jenis kendaraan", list(MODEL), horizontal=True,
                    key="kendaraan", on_change=ganti_kendaraan,
                )
            with b:
                st.selectbox(
                    "Kelas kendaraan", list(MODEL[ss["kendaraan"]]),
                    key="model", on_change=ganti_model,
                )
            c, d = st.columns(2)
            with c:
                st.number_input(
                    "Konsumsi BBM (km per liter)", min_value=0.1, step=0.5,
                    format="%.1f", key="konsumsi",
                    help="Angka awal hanya rata-rata kelas kendaraan. Isi sesuai kendaraanmu, "
                         "contoh: 40 berarti 1 liter cukup untuk 40 km.",
                )
            with d:
                st.number_input(
                    "Kapasitas tangki (liter)", min_value=0.5, step=0.5,
                    format="%.1f", key="tangki",
                )
            with st.expander("Tidak tahu konsumsi BBM? Bantu hitung"):
                st.markdown(
                    "Konsumsi BBM adalah berapa kilometer yang bisa ditempuh dengan **1 liter** bensin. "
                    "Makin besar angkanya, makin irit. Pilih cara termudah untukmu:"
                )
                st.radio("Cara menghitung", METODE_BANTU, key="bantu_metode")
                if ss["bantu_metode"] == METODE_BANTU[0]:
                    st.caption(
                        "Isi bensin sampai penuh, reset trip meter ke 0, lalu pakai motor atau mobil seperti biasa. "
                        "Saat mengisi sampai penuh lagi, catat jarak di trip meter dan bensin yang masuk."
                    )
                    st.number_input("Jarak di trip meter (km)", min_value=1.0, step=10.0, format="%.1f", key="bantu_km")
                    st.radio("Bensin yang masuk dicatat dalam", ["Liter", "Rupiah"], horizontal=True, key="bantu_satuan")
                    if ss["bantu_satuan"] == "Liter":
                        st.number_input("Bensin yang masuk (liter)", min_value=0.1, step=0.5, format="%.1f", key="bantu_liter")
                    else:
                        st.number_input("Uang yang dibayar (Rp)", min_value=1000, step=5000, key="bantu_rupiah",
                                        help="Diubah ke liter memakai harga per liter di bawah.")
                elif ss["bantu_metode"] == METODE_BANTU[1]:
                    st.caption("Cukup ingat kebiasaanmu: biasanya isi bensin berapa rupiah, dan habis dalam berapa hari.")
                    st.number_input("Biasanya isi bensin (Rp)", min_value=1000, step=5000, key="bantu_rp_isi")
                    st.number_input("Habis dalam berapa hari", min_value=1, max_value=60, step=1, key="bantu_hari")
                    st.number_input("Jarak tempuh rata-rata per hari (km)", min_value=1.0, step=5.0, format="%.1f", key="bantu_km_hari")
                else:
                    st.caption("Banyak motor dan mobil menampilkan angka rata-rata konsumsi di layar dashboard.")
                    st.radio("Satuan di dashboard", ["km/liter", "liter/100 km"], horizontal=True, key="bantu_dash_satuan")
                    st.number_input("Angka di dashboard", min_value=0.1, step=0.5, format="%.1f", key="bantu_dash")

                nilai, galat = konsumsi_dari_bantuan()
                if galat:
                    st.warning(galat)
                else:
                    banding = ""
                    rata = MODEL[ss["kendaraan"]][ss["model"]][0]
                    if ss["model"] != "Isi sendiri":
                        beda = (nilai / rata - 1) * 100
                        if abs(beda) < 5:
                            banding = " Sama dengan rata-rata kelas kendaraanmu."
                        elif beda > 0:
                            banding = f" Lebih irit {angka(beda)}% dari rata-rata kelasnya."
                        else:
                            banding = f" Lebih boros {angka(-beda)}% dari rata-rata kelasnya."
                    st.success(f"Konsumsimu sekitar **{angka(nilai, 1)} km per liter**.{banding}")
                    st.button("Pakai angka ini", on_click=pakai_konsumsi, key="pakai_bantu")

            e, f = st.columns(2)
            with e:
                st.selectbox("Jenis BBM", list(BBM), key="jenis_bbm", on_change=ganti_bbm)
            with f:
                st.number_input(
                    "Harga per liter (Rp)", min_value=0, step=500, key="harga",
                    help="Harga awal hanya perkiraan. Cek harga terbaru di SPBU atau aplikasi MyPertamina.",
                )

            st.markdown("#### Perjalanan")
            st.number_input("Jarak sekali jalan (km)", min_value=0.1, step=1.0, format="%.1f", key="jarak")
            g, h_ = st.columns(2)
            with g:
                st.radio("Rute", ["Satu arah", "Pulang-pergi"], horizontal=True, key="rute")
            with h_:
                st.radio("Frekuensi", ["Sekali saja", "Rutin"], horizontal=True, key="mode")
            if ss["mode"] == "Rutin":
                st.slider("Hari perjalanan per bulan", 1, 31, key="hari_bulan")

            st.markdown("#### Kondisi di jalan")
            st.radio(
                "Lalu lintas", list(LALU_LINTAS), horizontal=True, key="lalu_lintas",
                help="Macet membuat konsumsi lebih boros. Pengaruhnya dihitung sebagai pengali konsumsi.",
            )
            i, j = st.columns(2)
            with i:
                if ss["kendaraan"] == "Mobil":
                    st.toggle("AC menyala", key="ac")
            with j:
                st.toggle("Bawaan berat", key="bawaan", help="Nyalakan kalau membawa banyak barang atau penumpang. Mesin jadi sedikit lebih boros.")

            with st.expander("Biaya lain, patungan, dan bensin jaga-jaga"):
                st.number_input("Tol, parkir, atau biaya lain (Rp)", min_value=0, step=5000, key="biaya_lain")
                st.number_input(
                    "Jumlah orang yang patungan", min_value=1, max_value=50, step=1, key="penumpang",
                    help="Isi 1 kalau kamu sendiri. Total biaya akan dibagi rata ke semua orang.",
                )
                st.slider(
                    "Tambahan bensin untuk jaga-jaga (%)", 0, 30, key="cadangan", format="%d%%",
                    help="Di jalan, bensin yang terpakai sering lebih banyak dari hitungan di atas kertas.",
                )
                _p = ambil_parameter()
                _dasar = hitung(**{**_p, "cadangan": 0})
                _kini = hitung(**_p)
                if ss["cadangan"] == 0:
                    st.caption(
                        "Saat ini tanpa tambahan: bensin dihitung pas sesuai jarak. Geser ke kanan kalau mau "
                        "jaga-jaga, misalnya karena takut salah jalan, putar balik, atau mesin menyala lama saat macet. "
                        "Bingung? Coba 10%."
                    )
                else:
                    st.caption(
                        f"Bensin yang dihitung naik dari {angka(_dasar['liter'], 1)} liter menjadi "
                        f"{angka(_kini['liter'], 1)} liter, atau tambah sekitar "
                        f"{rupiah(_kini['biaya_bbm'] - _dasar['biaya_bbm'])}. Pakai ini kalau kamu mau anggaran "
                        "yang aman, tidak mepet."
                    )

            st.button("Kembalikan ke awal", on_click=reset_semua, key="reset")

    # ---------- HASIL ----------
    p = ambil_parameter()
    h = hitung(**p)
    rutin = ss["mode"] == "Rutin"

    with kanan:
        kolom_ketiga = (
            ("Per orang", rupiah(h["per_orang"]))
            if ss["penumpang"] > 1
            else ("Emisi CO₂", f"{angka(h['co2'], 1)} kg")
        )
        st.markdown(
            '<div class="hasil" role="status">'
            f'<div class="label">Perkiraan total biaya {"per perjalanan" if rutin else ""}</div>'
            f'<div class="nilai">{rupiah(h["total"])}</div>'
            '<div class="statistik">'
            f'<div><div class="k">BBM dibutuhkan</div><div class="v">{angka(h["liter"], 2)} liter</div></div>'
            f'<div><div class="k">Biaya BBM per km</div><div class="v">{rupiah(h["per_km"])}</div></div>'
            f'<div><div class="k">{kolom_ketiga[0]}</div><div class="v">{kolom_ketiga[1]}</div></div>'
            "</div></div>",
            unsafe_allow_html=True,
        )

        if rutin:
            bulan = h["total"] * ss["hari_bulan"]
            st.markdown(
                '<div class="rutin">'
                f'<div><div class="k">Per hari</div><div class="v">{rupiah(h["total"])}</div></div>'
                f'<div><div class="k">Per bulan ({ss["hari_bulan"]} hari)</div><div class="v">{rupiah(bulan)}</div></div>'
                f'<div><div class="k">Per tahun</div><div class="v">{rupiah(bulan * 12)}</div></div>'
                "</div>",
                unsafe_allow_html=True,
            )

        pct = min(h["tangki_terpakai"], 1.0) * 100
        if h["tangki_terpakai"] <= 1:
            ket_tangki = f"<b>{angka(h['tangki_terpakai'] * 100)}%</b> dari satu tangki"
        else:
            ket_tangki = f"<b>{angka(h['tangki_terpakai'], 1)} kali</b> isi tangki penuh"
        st.markdown(
            '<div class="tangki">'
            f'<div class="teks"><span>{ket_tangki}</span>'
            f'<span>Jangkauan 1 tangki: <b>{angka(h["jarak_tangki"])} km</b></span></div>'
            f'<div class="jalur"><div class="isi" style="width:{pct:.0f}%"></div></div>'
            "</div>",
            unsafe_allow_html=True,
        )

        # Wawasan berdasarkan data
        wawasan = []
        dasar = hitung(**{**p, "faktor": 1.0})
        selisih = h["biaya_bbm"] - dasar["biaya_bbm"]
        if selisih > 1:
            wawasan.append(
                f"Kondisi jalan dan bawaan menambah biaya BBM sekitar <b>{rupiah(selisih)}</b> "
                "dibanding konsumsi rata-rata."
            )
        elif selisih < -1:
            wawasan.append(
                f"Lalu lintas lancar menghemat sekitar <b>{rupiah(-selisih)}</b> dibanding konsumsi rata-rata."
            )
        if ss["penumpang"] > 1:
            wawasan.append(f"Dibagi {ss['penumpang']} orang, tiap orang membayar <b>{rupiah(h['per_orang'])}</b>.")
        if rutin:
            wawasan.append(
                f"Kalau rutin {ss['hari_bulan']} hari sebulan, biaya setahun bisa mencapai "
                f"<b>{rupiah(h['total'] * ss['hari_bulan'] * 12)}</b>."
            )
        wawasan.append(f"Perjalanan ini melepas sekitar <b>{angka(h['co2'], 1)} kg</b> CO₂ (perkiraan kasar).")
        st.markdown(
            "<ul class='wawasan'>" + "".join(f"<li>{w}</li>" for w in wawasan) + "</ul>",
            unsafe_allow_html=True,
        )

        # Peringatan masukan tidak wajar
        if ss["harga"] == 0:
            st.warning("Harga BBM masih Rp 0, jadi biaya bensin dihitung nol.")
        if ss["kendaraan"] == "Motor" and ss["konsumsi"] > 80:
            st.warning("Konsumsi di atas 80 km/liter tidak lazim untuk motor. Periksa lagi angkanya.")
        if ss["kendaraan"] == "Mobil" and ss["konsumsi"] > 35:
            st.warning("Konsumsi di atas 35 km/liter tidak lazim untuk mobil BBM. Periksa lagi angkanya.")
        if h["jarak_total"] > 3000:
            st.info("Jarak sangat jauh. Pertimbangkan tambahan biaya penginapan dan servis di perjalanan.")

        # Rincian
        baris = [
            ("Kendaraan", f"{ss['kendaraan']}, {ss['model']}"),
            ("Rute", ss["rute"]),
            ("Total jarak", f"{angka(h['jarak_total'], 1)} km"),
            ("Konsumsi awal", f"{angka(ss['konsumsi'], 1)} km/liter"),
            ("Konsumsi setelah penyesuaian", f"{angka(h['konsumsi_efektif'], 1)} km/liter"),
            ("Tambahan bensin jaga-jaga", f"{ss['cadangan']}%"),
            ("Kebutuhan BBM", f"{angka(h['liter'], 2)} liter"),
            (f"Harga {ss['jenis_bbm']}", f"{rupiah(ss['harga'])}/liter"),
            ("Biaya BBM", rupiah(h["biaya_bbm"])),
        ]
        if ss["biaya_lain"] > 0:
            baris.append(("Tol, parkir, dan lainnya", rupiah(ss["biaya_lain"])))
        baris.append(("Total", rupiah(h["total"])))
        if ss["penumpang"] > 1:
            baris.append((f"Per orang ({ss['penumpang']} orang)", rupiah(h["per_orang"])))

        with st.expander("Rincian perhitungan"):
            st.markdown(
                "".join(f'<div class="baris"><span>{k}</span><span>{v}</span></div>' for k, v in baris),
                unsafe_allow_html=True,
            )

        ringkasan = "Ongkos Bensin - ringkasan perjalanan\n" + "\n".join(f"{k}: {v}" for k, v in baris)
        if rutin:
            ringkasan += (
                f"\nPer bulan ({ss['hari_bulan']} hari): {rupiah(h['total'] * ss['hari_bulan'])}"
                f"\nPer tahun: {rupiah(h['total'] * ss['hari_bulan'] * 12)}"
            )
        ringkasan += "\nCatatan: hasil adalah perkiraan."

        with st.expander("Salin atau unduh ringkasan"):
            st.code(ringkasan, language=None)
            st.download_button(
                "Unduh sebagai teks", data=ringkasan,
                file_name="ringkasan-biaya-bbm.txt", mime="text/plain",
            )

        st.markdown("#### Simpan perjalanan ini")
        st.text_input(
            "Nama perjalanan", key="nama_trip", placeholder="Contoh: Jakarta ke Bandung",
        )
        st.button("Simpan ke riwayat", on_click=simpan_perjalanan, key="simpan")

# =====================================
# TAB BANDINGKAN
# =====================================
with tab_banding:
    st.caption(
        "Perbandingan memakai jarak, rute, dan kondisi jalan yang kamu isi di tab Hitung. "
        "Hanya biaya BBM yang dibandingkan; tol dan parkir tidak ikut."
    )
    kol1, kol2 = st.columns(2, gap="large")

    with kol1:
        st.markdown("#### Jenis BBM")
        baris_bbm = []
        for nama, (hrg, co2) in BBM.items():
            if nama == "Harga sendiri":
                continue
            hasil = hitung(**{**p, "harga": hrg, "co2": co2})
            baris_bbm.append({"BBM": nama, "Harga per liter": rupiah(hrg),
                              "Biaya BBM": hasil["biaya_bbm"]})
        df_bbm = pd.DataFrame(baris_bbm)
        termurah = df_bbm.loc[df_bbm["Biaya BBM"].idxmin()]
        termahal = df_bbm.loc[df_bbm["Biaya BBM"].idxmax()]
        st.bar_chart(df_bbm.set_index("BBM")["Biaya BBM"], color="#b8217f")
        tampil = df_bbm.assign(**{"Biaya BBM": df_bbm["Biaya BBM"].map(rupiah)})
        st.dataframe(tampil, hide_index=True)
        st.markdown(
            f"Selisih <b>{termurah['BBM']}</b> dengan <b>{termahal['BBM']}</b> untuk perjalanan ini: "
            f"<b>{rupiah(termahal['Biaya BBM'] - termurah['Biaya BBM'])}</b>.",
            unsafe_allow_html=True,
        )
        st.caption(
            "Konsumsi dianggap sama untuk semua BBM, padahal BBM beroktan lebih tinggi kadang sedikit "
            "lebih irit. Dexlite hanya untuk mesin diesel; ikuti anjuran pabrikan kendaraanmu."
        )

    with kol2:
        st.markdown("#### Kelas kendaraan")
        baris_kendaraan = []
        for kat, daftar in MODEL.items():
            for nama, (kons, _t) in daftar.items():
                if nama == "Isi sendiri":
                    continue
                hasil = hitung(**{**p, "konsumsi": kons, "faktor": faktor_boros(kat)})
                baris_kendaraan.append({"Kendaraan": f"{kat}: {nama}", "Konsumsi": f"{angka(kons)} km/l",
                                        "Biaya BBM": hasil["biaya_bbm"]})
        df_k = pd.DataFrame(baris_kendaraan).sort_values("Biaya BBM")
        st.bar_chart(df_k.set_index("Kendaraan")["Biaya BBM"], color="#7b3fd6")
        st.dataframe(df_k.assign(**{"Biaya BBM": df_k["Biaya BBM"].map(rupiah)}), hide_index=True)
        irit, boros = df_k.iloc[0], df_k.iloc[-1]
        st.markdown(
            f"Paling hemat: <b>{irit['Kendaraan']}</b> ({rupiah(irit['Biaya BBM'])}). "
            f"Paling boros: <b>{boros['Kendaraan']}</b> ({rupiah(boros['Biaya BBM'])}).",
            unsafe_allow_html=True,
        )
        st.caption("Memakai konsumsi rata-rata tiap kelas. Hasil nyata bergantung pada kendaraan dan cara mengemudi.")

# =====================================
# TAB RIWAYAT
# =====================================
KUNCI_WAJIB = {"waktu", "nama", "kendaraan", "bbm", "jarak", "liter", "total"}

with tab_riwayat:
    riwayat = ss["riwayat"]
    if not riwayat:
        st.info("Belum ada perjalanan tersimpan. Isi data di tab Hitung, lalu pilih Simpan ke riwayat.")
    else:
        m1, m2, m3 = st.columns(3)
        m1.metric("Perjalanan", angka(len(riwayat)))
        m2.metric("Total biaya", rupiah(sum(r["total"] for r in riwayat)))
        m3.metric("Total jarak", f"{angka(sum(r['jarak'] for r in riwayat), 1)} km")

        df = pd.DataFrame(riwayat)
        df_tampil = pd.DataFrame({
            "Waktu": df["waktu"],
            "Nama": df["nama"],
            "Kendaraan": df["kendaraan"],
            "BBM": df["bbm"],
            "Jarak (km)": df["jarak"],
            "Liter": df["liter"],
            "Total": df["total"].map(rupiah),
        })
        st.dataframe(df_tampil, hide_index=True)

        if len(riwayat) >= 2:
            grafik = pd.Series(
                [r["total"] for r in riwayat],
                index=[f"{i + 1}. {r['nama']}" for i, r in enumerate(riwayat)],
            )
            st.markdown("#### Perbandingan biaya antar perjalanan")
            st.bar_chart(grafik, color="#b8217f")

        st.markdown("#### Kelola")
        pilih, aksi = st.columns([2, 1])
        with pilih:
            st.selectbox(
                "Pilih perjalanan", range(len(riwayat)), key="hapus_idx",
                format_func=lambda i: f"{i + 1}. {riwayat[i]['nama']} ({rupiah(riwayat[i]['total'])})",
            )
        with aksi:
            st.write("")
            st.button("Hapus yang dipilih", on_click=hapus_terpilih)
        yakin, kosong = st.columns([2, 1])
        with yakin:
            st.checkbox("Saya yakin ingin menghapus semua riwayat", key="yakin_hapus")
        with kosong:
            st.button("Kosongkan riwayat", on_click=hapus_semua, disabled=not ss["yakin_hapus"])

        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                "Unduh CSV (untuk Excel)", data=df.to_csv(index=False).encode("utf-8-sig"),
                file_name="riwayat-bbm.csv", mime="text/csv",
            )
        with d2:
            st.download_button(
                "Unduh cadangan (JSON)", data=json.dumps(riwayat, ensure_ascii=False, indent=2),
                file_name="riwayat-bbm.json", mime="application/json",
            )

    st.caption(
        "Riwayat hanya tersimpan selama sesi browser ini. Unduh cadangan JSON agar bisa dipulihkan nanti."
    )
    with st.expander("Pulihkan riwayat dari file cadangan"):
        berkas = st.file_uploader("File cadangan (.json)", type=["json"], key="unggah")
        if berkas is not None and st.button("Gabungkan ke riwayat", key="gabung"):
            try:
                data = json.load(berkas)
                if not isinstance(data, list):
                    raise ValueError("Isi file harus berupa daftar perjalanan.")
                ada = {(r["waktu"], r["nama"], r["total"]) for r in ss["riwayat"]}
                baru = 0
                for r in data:
                    if not isinstance(r, dict) or not KUNCI_WAJIB.issubset(r):
                        continue
                    kunci = (r["waktu"], r["nama"], r["total"])
                    if kunci not in ada:
                        ss["riwayat"].append(r)
                        ada.add(kunci)
                        baru += 1
                st.toast(f"{baru} perjalanan ditambahkan")
                st.rerun()
            except Exception as err:
                st.error(f"File tidak bisa dibaca: {err}")

# =====================================
# TAB PANDUAN
# =====================================
with tab_panduan:
    with st.expander("Cara memakai", expanded=True):
        st.markdown(
            "1. Di tab **Hitung**, pilih jenis dan kelas kendaraan. Konsumsi serta kapasitas tangki terisi otomatis.\n"
            "2. Isi jarak, pilih satu arah atau pulang-pergi, lalu atur kondisi lalu lintas.\n"
            "3. Hasil di sisi kanan berubah langsung. Pilih **Rutin** untuk melihat biaya bulanan dan tahunan.\n"
            "4. Buka **Bandingkan** untuk melihat BBM atau kendaraan mana yang lebih hemat.\n"
            "5. Simpan perjalanan ke **Riwayat**, lalu unduh cadangannya kalau mau dipakai lagi nanti."
        )

    with st.expander("Belum tahu konsumsi BBM kendaraanmu?"):
        st.markdown(
            "Di tab **Hitung**, buka *Tidak tahu konsumsi BBM? Bantu hitung*. Ada tiga cara:\n"
            "- **Isi bensin sampai penuh:** paling akurat. Catat jarak di trip meter dan bensin yang masuk saat isi penuh berikutnya.\n"
            "- **Kebiasaan isi bensin:** cukup ingat biasanya isi berapa rupiah dan habis dalam berapa hari.\n"
            "- **Angka di dashboard:** salin angka rata-rata konsumsi dari layar kendaraan.\n\n"
            "Kalau tidak sempat, biarkan angka awal. Itu rata-rata kelas kendaraan yang kamu pilih."
        )

    with st.expander("Asumsi perhitungan"):
        st.markdown(
            "Rumus dasar: `liter = jarak total / konsumsi yang disesuaikan`, lalu `biaya = liter x harga + biaya lain`."
        )
        asumsi = pd.DataFrame(
            [{"Kondisi": k, "Pengali konsumsi": f"{v}x"} for k, v in LALU_LINTAS.items()]
            + [
                {"Kondisi": "AC menyala (mobil)", "Pengali konsumsi": f"{FAKTOR_AC}x"},
                {"Kondisi": "Bawaan berat", "Pengali konsumsi": f"{FAKTOR_BAWAAN}x"},
            ]
        )
        st.dataframe(asumsi, hide_index=True)
        st.caption(
            "Pengali, konsumsi kelas kendaraan, dan harga BBM adalah perkiraan awal, bukan data resmi. "
            "Semuanya bisa kamu ubah. Emisi dihitung kasar dengan 2,3 kg CO₂ per liter bensin "
            "dan 2,7 kg per liter solar."
        )

    with st.expander("Tips hemat BBM"):
        st.markdown(
            "- Jaga tekanan ban sesuai anjuran pabrikan.\n"
            "- Berkendara dengan kecepatan stabil dan hindari gas atau rem mendadak.\n"
            "- Servis berkala: filter udara, busi, dan oli yang baik membantu efisiensi.\n"
            "- Kurangi barang bawaan yang tidak perlu.\n"
            "- Berangkat di luar jam macet jika bisa.\n"
            "- Matikan mesin saat berhenti lama."
        )

    with st.expander("Keterbatasan"):
        st.markdown(
            "Hasil hanya perkiraan. Biaya nyata dipengaruhi kondisi mesin, medan, cuaca, gaya mengemudi, "
            "dan perubahan harga BBM. Aplikasi ini tidak menyimpan datamu di server."
        )

st.markdown(
    '<div class="kaki">Ongkos Bensin. Hasil berupa perkiraan, bukan angka pasti.</div>',
    unsafe_allow_html=True,
)
