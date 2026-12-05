import base64
import io
import json
import math
from datetime import datetime

import pandas as pd
import streamlit as st
from PIL import Image

try:
    from zoneinfo import ZoneInfo

    ZONA = ZoneInfo("Asia/Jakarta")
except Exception:  # tzdata tidak tersedia
    ZONA = None

NAMA_APP = "Tankie"
TAGLINE = "Teman hitung bensinmu"

# Logo (PNG 128 px) disematkan langsung agar aplikasi tidak bergantung pada file lain
LOGO_PNG_B64 = (
    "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"
)
LOGO_SVG = '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Logo Tankie"><defs><linearGradient id="tg" x1="0.1" y1="0" x2="0.9" y2="1"><stop offset="0" stop-color="#f06aae"/><stop offset="1" stop-color="#7b3fd6"/></linearGradient></defs><path d="M32 3 C32 3 11 26 11 41 A21 21 0 0 0 53 41 C53 26 32 3 32 3 Z" fill="url(#tg)"/><path d="M21 27 Q25 19 31 14" stroke="#ffffff" stroke-opacity="0.6" stroke-width="3.2" stroke-linecap="round" fill="none"/><ellipse cx="24.5" cy="40" rx="2.7" ry="3.6" fill="#2a1040"/><ellipse cx="39.5" cy="40" rx="2.7" ry="3.6" fill="#2a1040"/><path d="M25 48 Q32 55 39 48" stroke="#2a1040" stroke-width="2.8" stroke-linecap="round" fill="none"/></svg>'

try:
    IKON = Image.open(io.BytesIO(base64.b64decode(LOGO_PNG_B64)))
except Exception:
    IKON = "⛽"

st.set_page_config(
    page_title=f"{NAMA_APP} | Kalkulator Biaya BBM",
    page_icon=IKON,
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
    "konsumsi_ukur": False,
    "bantu_metode": "Dari kebiasaan isi bensin (paling mudah)",
    "bantu_cara_jarak": "Saya tahu jaraknya langsung",
    "bantu_km": 150.0,
    "bantu_rute_km": 10.0,
    "bantu_rute_kali": 2,
    "bantu_rute_hari": 5,
    "bantu_odo_awal": 12000,
    "bantu_odo_akhir": 12150,
    "bantu_satuan": "Liter",
    "bantu_liter": 3.5,
    "bantu_rupiah": 35000,
    "bantu_rp_isi": 20000,
    "bantu_hari": 3,
    "bantu_km_hari": 30.0,
    "bantu_dash": 40.0,
    "bantu_dash_satuan": "km/liter",
}
M_BIASA = "Dari kebiasaan isi bensin (paling mudah)"
M_PENUH = "Dari isi bensin sampai penuh (paling akurat)"
M_DASH = "Dari angka di dashboard"
METODE_BANTU = [M_BIASA, M_PENUH, M_DASH]
J_LANGSUNG = "Saya tahu jaraknya langsung"
J_DUA = "Saya catat dua angka km (tidak saya reset)"
J_PERKIRAAN = "Saya tidak tahu, bantu perkirakan dari rute harian"
CARA_JARAK = [J_LANGSUNG, J_PERKIRAAN, J_DUA]

ss = st.session_state
for _k, _v in DEFAULTS.items():
    ss.setdefault(_k, _v)
ss.setdefault("riwayat", [])
ss.setdefault("hapus_idx", 0)
ss.setdefault("yakin_hapus", False)

# Streamlit menghapus nilai widget yang tidak tampil di satu putaran (misalnya slider
# hari per bulan saat mode "Sekali saja"). Menugaskan ulang nilainya membuat input
# tetap tersimpan, sehingga angka tidak kembali ke awal secara diam-diam.
for _k in list(DEFAULTS) + ["hapus_idx", "yakin_hapus"]:
    ss[_k] = ss[_k]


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
    """Kembalikan (km per liter atau None, pesan kesalahan atau None, rumus dalam kata-kata)."""
    metode = ss["bantu_metode"]
    harga = ss["harga"]
    rumus = ""
    if metode == M_PENUH:
        if ss["bantu_cara_jarak"] == J_LANGSUNG:
            km = ss["bantu_km"]
        elif ss["bantu_cara_jarak"] == J_PERKIRAAN:
            km = ss["bantu_rute_km"] * ss["bantu_rute_kali"] * ss["bantu_rute_hari"]
        else:
            km = ss["bantu_odo_akhir"] - ss["bantu_odo_awal"]
            if km <= 0:
                return None, "Angka km yang kedua harus lebih besar dari angka km yang pertama, karena kendaraan sudah jalan di antaranya.", ""
        if ss["bantu_satuan"] == "Liter":
            liter = ss["bantu_liter"]
        elif harga > 0:
            liter = ss["bantu_rupiah"] / harga
        else:
            return None, "Isi dulu kolom Harga per liter di bawah, supaya rupiah bisa diubah jadi liter.", ""
        nilai = km / liter
        rumus = f"{angka(km, 1)} km ÷ {angka(liter, 2)} liter"
    elif metode == M_BIASA:
        if harga <= 0:
            return None, "Isi dulu kolom Harga per liter di bawah, supaya rupiah bisa diubah jadi liter.", ""
        liter = ss["bantu_rp_isi"] / harga
        km = ss["bantu_km_hari"] * ss["bantu_hari"]
        nilai = km / liter
        rumus = (
            f"Rp {angka(ss['bantu_rp_isi'])} ÷ Rp {angka(harga)} = {angka(liter, 2)} liter. "
            f"Jarak {angka(ss['bantu_km_hari'], 1)} km × {ss['bantu_hari']} hari = {angka(km, 1)} km. "
            f"Jadi {angka(km, 1)} km ÷ {angka(liter, 2)} liter"
        )
    else:
        v = ss["bantu_dash"]
        if ss["bantu_dash_satuan"] == "km/liter":
            nilai = v
            rumus = f"Angka dashboard {angka(v, 1)} km/liter dipakai apa adanya"
        else:
            nilai = 100 / v
            rumus = f"100 ÷ {angka(v, 1)} liter per 100 km"
    if not 1 <= nilai <= 120:
        return None, (
            f"Hasilnya {angka(nilai, 1)} km per liter. Angka segitu tidak masuk akal untuk kendaraan biasa, "
            "jadi kemungkinan ada angka yang salah isi. Periksa lagi kolom jarak dan bensinnya."
        ), ""
    return nilai, None, rumus


def pakai_konsumsi():
    nilai, _, _ = konsumsi_dari_bantuan()
    if nilai:
        ss["konsumsi"] = round(nilai, 1)
        ss["konsumsi_ukur"] = True
        # Angka hasil ukuran sudah mencerminkan kondisi jalan sehari-hari. Pengali
        # lalu lintas, AC, dan bawaan dinetralkan supaya tidak terhitung dua kali.
        ss["lalu_lintas"] = "Normal"
        ss["ac"] = False
        ss["bawaan"] = False
        st.toast(f"Konsumsi diatur ke {angka(nilai, 1)} km per liter")


def konsumsi_diubah_manual():
    ss["konsumsi_ukur"] = False


def ganti_kendaraan():
    ss["model"] = list(MODEL[ss["kendaraan"]])[0]
    ganti_model()


def ganti_model():
    konsumsi, tangki = MODEL[ss["kendaraan"]][ss["model"]]
    ss["konsumsi"] = konsumsi
    ss["tangki"] = tangki
    ss["konsumsi_ukur"] = False


def ganti_bbm():
    if ss["jenis_bbm"] != "Harga sendiri":
        ss["harga"] = BBM[ss["jenis_bbm"]][0]


def reset_semua():
    for k, v in DEFAULTS.items():
        ss[k] = v


def sekarang():
    return datetime.now(ZONA).strftime("%Y-%m-%d %H:%M") if ZONA else datetime.now().strftime("%Y-%m-%d %H:%M")


def kunci_nama(nama) -> str:
    """Nama dibandingkan tanpa peduli huruf besar/kecil dan spasi berlebih."""
    return " ".join(str(nama).split()).casefold()


def cari_indeks(nama):
    """Posisi perjalanan bernama sama di riwayat, atau None."""
    k = kunci_nama(nama)
    for i, r in enumerate(ss["riwayat"]):
        if kunci_nama(r.get("nama", "")) == k:
            return i
    return None


def nama_otomatis() -> str:
    """Nama bawaan 'Perjalanan N' yang belum dipakai, supaya tidak tertimpa tanpa sengaja."""
    n = len(ss["riwayat"]) + 1
    while cari_indeks(f"Perjalanan {n}") is not None:
        n += 1
    return f"Perjalanan {n}"


def simpan_perjalanan():
    h = hitung(**ambil_parameter())
    nama = " ".join(ss["nama_trip"].split()) or nama_otomatis()
    data = {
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
    }
    idx = cari_indeks(nama)
    if idx is None:
        ss["riwayat"].append(data)
        st.toast(f"Tersimpan: {nama}")
    else:
        ss["riwayat"][idx] = data  # nama sama: timpa data lama di posisi yang sama
        st.toast(f"Diperbarui (menimpa data lama): {nama}")
    ss["nama_trip"] = ""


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

/* Merek */
.merek { display: flex; align-items: center; gap: 1rem; margin-bottom: 0.9rem; }
.merek .logo { width: 68px; height: 68px; flex: none; filter: drop-shadow(0 6px 10px rgba(74, 29, 115, 0.25)); }
.merek .logo svg { width: 100%; height: 100%; display: block; }
.merek h1.judul { padding: 0 !important; line-height: 1.05; }
.merek .tagline { font-family: 'Fraunces', serif; font-style: italic; color: var(--ungu); font-size: 1.05rem; margin-top: 0.15rem; }

/* Judul */
.judul {
    font-family: 'Unbounded', sans-serif;
    font-weight: 700;
    font-size: clamp(1.9rem, 5.5vw, 3rem);
    line-height: 1.1;
    letter-spacing: -0.02em;
    margin: 0;
    color: var(--tinta);
}
.sublatar {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1rem;
    color: var(--ungu);
    max-width: 56ch;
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
st.markdown(
    f'<div class="merek"><div class="logo">{LOGO_SVG}</div>'
    f'<div><h1 class="judul">{NAMA_APP}</h1><div class="tagline">{TAGLINE}</div></div></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sublatar">Hitung biaya BBM dari satu kali jalan sampai rutinitas bulananmu. '
    "Angka berubah begitu kamu menekan Enter atau klik di luar kolom.</div>",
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
                    format="%.2f", key="konsumsi", on_change=konsumsi_diubah_manual,
                    help="Angka awal hanya rata-rata kelas kendaraan. Isi sesuai kendaraanmu, "
                         "contoh: 40 berarti 1 liter cukup untuk 40 km.",
                )
            with d:
                st.number_input(
                    "Kapasitas tangki (liter)", min_value=0.5, step=0.5,
                    format="%.2f", key="tangki",
                )
            if ss["konsumsi_ukur"]:
                st.caption(
                    "Konsumsi ini hasil ukuranmu sendiri, jadi sudah termasuk kondisi jalan yang biasa kamu lalui. "
                    "Lalu lintas, AC, dan bawaan diatur ke normal agar tidak terhitung dua kali."
                )
            with st.expander("Tidak tahu konsumsi BBM? Bantu hitung"):
                st.markdown(
                    "**Konsumsi BBM** = berapa kilometer kendaraanmu jalan dengan **1 liter** bensin. "
                    "Contoh: **40** berarti 1 liter cukup untuk 40 km. Makin besar angkanya, makin irit. "
                    "Tidak perlu hafal rumus, cukup isi angka yang kamu tahu."
                )
                st.radio("Pilih cara yang paling kamu bisa:", METODE_BANTU, key="bantu_metode")

                if ss["bantu_metode"] == M_BIASA:
                    st.caption("Cukup ingat kebiasaanmu sehari-hari. Tidak perlu mencatat apa pun.")
                    st.number_input("Biasanya sekali isi bensin berapa rupiah?", min_value=1000, step=5000, key="bantu_rp_isi")
                    st.number_input("Bensin segitu biasanya habis dalam berapa hari?", min_value=1, max_value=60, step=1, key="bantu_hari")
                    st.number_input(
                        "Kira-kira sehari kamu menempuh berapa km?", min_value=1.0, step=5.0, format="%.2f", key="bantu_km_hari",
                        help="Hitung semua perjalanan dalam sehari, misalnya rumah ke kantor lalu pulang.",
                    )

                elif ss["bantu_metode"] == M_PENUH:
                    st.info(
                        "**Tiga langkah:**\n"
                        "1. Isi bensin **sampai penuh** (sampai pompa berhenti sendiri). Kalau di dashboard ada angka "
                        "kilometer perjalanan yang biasa kamu reset, **reset ke 0 sekarang**.\n"
                        "2. Pakai kendaraan seperti biasa beberapa hari.\n"
                        "3. Isi **sampai penuh lagi**. Catat berapa km yang sudah ditempuh, dan berapa liter (atau rupiah) "
                        "bensin yang **masuk saat isi penuh kedua ini**."
                    )
                    st.radio("Bagaimana kamu tahu jarak yang sudah ditempuh?", CARA_JARAK, key="bantu_cara_jarak")
                    if ss["bantu_cara_jarak"] == J_LANGSUNG:
                        st.number_input(
                            "Berapa km sudah ditempuh sejak isi penuh pertama?", min_value=1.0, step=10.0,
                            format="%.2f", key="bantu_km",
                            help="Pakai angka kilometer perjalanan yang kamu reset ke 0 saat isi penuh pertama. "
                                 "Kalau tidak direset, boleh perkiraan: jarak per hari dikali jumlah hari, "
                                 "atau jarak rute dari Google Maps.",
                        )
                    elif ss["bantu_cara_jarak"] == J_PERKIRAAN:
                        st.caption(
                            "Cukup perkirakan jarak rute yang biasa kamu tempuh. Jarak bisa dilihat di Google Maps. "
                            "Hasilnya hanya sebagus perkiraanmu, tapi jauh lebih baik daripada menebak konsumsi."
                        )
                        r1, r2, r3 = st.columns(3)
                        with r1:
                            st.number_input("Jarak sekali jalan (km)", min_value=0.5, step=1.0, format="%.2f", key="bantu_rute_km")
                        with r2:
                            st.number_input("Berapa kali jalan per hari", min_value=1, max_value=20, step=1, key="bantu_rute_kali",
                                            help="Berangkat dan pulang dihitung 2 kali.")
                        with r3:
                            st.number_input("Berapa hari dipakai", min_value=1, max_value=60, step=1, key="bantu_rute_hari",
                                            help="Sejak isi penuh pertama sampai isi penuh kedua.")
                        st.caption(
                            f"Berarti sekitar {angka(ss['bantu_rute_km'] * ss['bantu_rute_kali'] * ss['bantu_rute_hari'], 1)} km "
                            "yang ditempuh di antara dua isi penuh itu."
                        )
                    else:
                        st.caption("Pilih ini kalau angka kilometer di dashboard tidak kamu reset. Belum punya catatan? Mulai dari sekarang: catat angka km saat kamu isi penuh berikutnya, lalu catat lagi saat isi penuh sesudahnya.")
                        o1, o2 = st.columns(2)
                        with o1:
                            st.number_input("Angka km saat isi penuh PERTAMA", min_value=0, step=10, key="bantu_odo_awal")
                        with o2:
                            st.number_input("Angka km saat isi penuh KEDUA", min_value=0, step=10, key="bantu_odo_akhir")
                        _jarak = ss["bantu_odo_akhir"] - ss["bantu_odo_awal"]
                        if _jarak > 0:
                            st.caption(f"Berarti kendaraanmu sudah menempuh {angka(_jarak)} km di antara dua isi penuh itu.")
                    st.radio("Bensin yang masuk di isi penuh kedua", ["Liter", "Rupiah"], horizontal=True, key="bantu_satuan")
                    if ss["bantu_satuan"] == "Liter":
                        st.number_input("Berapa liter yang masuk?", min_value=0.1, step=0.5, format="%.2f", key="bantu_liter")
                    else:
                        st.number_input(
                            "Berapa rupiah yang dibayar?", min_value=1000, step=5000, key="bantu_rupiah",
                            help="Diubah jadi liter memakai kolom Harga per liter di bawah. Pastikan harganya sama dengan harga saat kamu isi.",
                        )

                else:
                    st.caption("Banyak motor dan mobil punya layar yang menampilkan rata-rata konsumsi. Salin angkanya ke sini.")
                    st.radio("Satuan yang tampil di dashboard", ["km/liter", "liter/100 km"], horizontal=True, key="bantu_dash_satuan")
                    st.number_input("Angka di dashboard", min_value=0.1, step=0.5, format="%.2f", key="bantu_dash")

                nilai, galat, rumus = konsumsi_dari_bantuan()
                if galat:
                    st.warning(galat)
                else:
                    banding = ""
                    rata = MODEL[ss["kendaraan"]][ss["model"]][0]
                    if ss["model"] != "Isi sendiri":
                        beda = (nilai / rata - 1) * 100
                        if abs(beda) < 5:
                            banding = " Itu hampir sama dengan rata-rata kelas kendaraanmu."
                        elif beda > 0:
                            banding = f" Itu lebih irit {angka(beda)}% dari rata-rata kelas kendaraanmu."
                        else:
                            banding = f" Itu lebih boros {angka(-beda)}% dari rata-rata kelas kendaraanmu."
                    st.success(
                        f"Konsumsimu sekitar **{angka(nilai, 1)} km per liter**. "
                        f"Artinya 1 liter bensin cukup untuk {angka(nilai)} km.{banding}"
                    )
                    st.caption(f"Cara hitungnya: {rumus} = {angka(nilai, 1)} km per liter.")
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
            st.number_input("Jarak sekali jalan (km)", min_value=0.1, step=1.0, format="%.2f", key="jarak")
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
                st.toggle(
                    "AC menyala (mobil)", key="ac",
                    disabled=ss["kendaraan"] != "Mobil",
                )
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
            ("Konsumsi awal", f"{angka(ss['konsumsi'], 2)} km/liter"),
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

        ringkasan = f"{NAMA_APP} - ringkasan perjalanan\n" + "\n".join(f"{k}: {v}" for k, v in baris)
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
                file_name="tankie-ringkasan.txt", mime="text/plain",
            )

        st.markdown("#### Simpan perjalanan ini")
        st.text_input(
            "Nama perjalanan", key="nama_trip", placeholder="Contoh: Jakarta ke Bandung",
        )
        if ss["nama_trip"].strip():
            if cari_indeks(ss["nama_trip"]) is not None:
                st.caption("Nama ini sudah ada di riwayat. Kalau disimpan, data lama akan ditimpa.")
            else:
                st.caption("Nama baru. Akan disimpan sebagai perjalanan baru.")
        else:
            st.caption("Kosongkan nama untuk memakai nama otomatis (Perjalanan 1, 2, dst). Pakai nama yang sama untuk menimpa data lama.")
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
                file_name="tankie-riwayat.csv", mime="text/csv",
            )
        with d2:
            st.download_button(
                "Unduh cadangan (JSON)", data=json.dumps(riwayat, ensure_ascii=False, indent=2),
                file_name="tankie-riwayat.json", mime="application/json",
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
                baru = diperbarui = 0
                for r in data:
                    if not isinstance(r, dict) or not KUNCI_WAJIB.issubset(r):
                        continue
                    idx = cari_indeks(r["nama"])
                    if idx is None:
                        ss["riwayat"].append(r)
                        baru += 1
                    elif ss["riwayat"][idx] != r:
                        ss["riwayat"][idx] = r  # nama sama: timpa
                        diperbarui += 1
                st.toast(f"{baru} perjalanan baru, {diperbarui} diperbarui (menimpa nama yang sama)")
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
            "- **Isi bensin sampai penuh:** paling akurat. Isi jarak yang sudah ditempuh (dari angka kilometer yang direset, dua catatan angka km, atau perkiraan) dan bensin yang masuk saat isi penuh kedua.\n"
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
    f'<div class="kaki">{NAMA_APP}. Hasil berupa perkiraan, bukan angka pasti.</div>',
    unsafe_allow_html=True,
)
