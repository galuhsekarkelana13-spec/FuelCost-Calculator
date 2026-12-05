import streamlit as st

# =====================================
# KONFIGURASI HALAMAN
# =====================================
st.set_page_config(
    page_title="Kalkulator Biaya BBM",
    page_icon="⛽",
    layout="centered",
)

# =====================================
# DATA DEFAULT
# =====================================
# Konsumsi rata-rata (km per liter). Silakan sesuaikan dengan kendaraanmu.
KONSUMSI_DEFAULT = {"Motor": 40.0, "Mobil": 12.0}

# Harga hanyalah perkiraan awal. Harga BBM berubah, jadi selalu bisa diedit.
HARGA_BBM = {
    "Pertalite": 10000,
    "Pertamax": 12500,
    "Pertamax Turbo": 13500,
    "Dexlite": 13500,
    "Harga sendiri": 10000,
}

DEFAULTS = {
    "kendaraan": "Motor",
    "jenis_bbm": "Pertalite",
    "jarak": 100.0,
    "konsumsi": KONSUMSI_DEFAULT["Motor"],
    "harga": HARGA_BBM["Pertalite"],
    "perjalanan": "Satu arah",
    "biaya_lain": 0,
    "penumpang": 1,
}

for kunci, nilai in DEFAULTS.items():
    st.session_state.setdefault(kunci, nilai)


# =====================================
# CALLBACK
# =====================================
def ganti_kendaraan():
    st.session_state["konsumsi"] = KONSUMSI_DEFAULT[st.session_state["kendaraan"]]


def ganti_bbm():
    st.session_state["harga"] = HARGA_BBM[st.session_state["jenis_bbm"]]


def reset_semua():
    for kunci, nilai in DEFAULTS.items():
        st.session_state[kunci] = nilai


# =====================================
# FORMAT ANGKA GAYA INDONESIA (1.234,5)
# =====================================
def angka(nilai: float, desimal: int = 0) -> str:
    teks = f"{nilai:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def rupiah(nilai: float) -> str:
    return f"Rp {angka(nilai)}"


# =====================================
# TAMPILAN
# =====================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Figtree:wght@400;500;600&display=swap');

:root {
    --tinta: #2a1040;
    --ungu-tua: #4a1d73;
    --magenta: #b8217f;
    --kaca: rgba(255, 255, 255, 0.55);
}

/* Latar: gradasi pink ke ungu */
.stApp {
    background: linear-gradient(145deg, #ffc4de 0%, #e9b3f2 45%, #a98ae8 100%);
    background-attachment: fixed;
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

.block-container { padding-top: 2.5rem; max-width: 640px; }

html, body, .stApp, .stApp p, .stApp label, .stApp span, .stApp li {
    font-family: 'Figtree', sans-serif;
    color: var(--tinta);
}

/* Judul */
.judul {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800;
    font-size: clamp(2rem, 7vw, 2.9rem);
    line-height: 1.05;
    letter-spacing: -0.02em;
    color: var(--tinta);
    margin: 0 0 0.6rem 0;
}
.sublatar {
    font-size: 1.02rem;
    color: var(--ungu-tua);
    max-width: 46ch;
    margin-bottom: 1.6rem;
}

/* Panel input */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--kaca);
    border: 1px solid rgba(255, 255, 255, 0.7);
    border-radius: 14px;
    backdrop-filter: blur(10px);
}

/* Kolom input */
.stApp [data-baseweb="input"],
.stApp [data-baseweb="select"] > div,
.stApp [data-testid="stNumberInput"] input {
    background-color: rgba(255, 255, 255, 0.85) !important;
    color: var(--tinta) !important;
    border-radius: 8px;
}
.stApp [data-testid="stWidgetLabel"] p { font-weight: 600; }

/* Tombol */
.stButton > button, .stDownloadButton > button {
    border-radius: 8px;
    border: 1.5px solid var(--ungu-tua);
    background: transparent;
    color: var(--ungu-tua);
    font-weight: 600;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background: var(--ungu-tua);
    color: #fff;
    border-color: var(--ungu-tua);
}
.stApp :focus-visible { outline: 3px solid var(--magenta) !important; outline-offset: 2px; }

/* Hasil utama: satu-satunya blok gelap, jadi pusat perhatian */
.hasil {
    background: var(--tinta);
    border-radius: 14px;
    padding: 1.6rem 1.6rem 1.4rem;
    margin: 1.4rem 0 1rem;
}
.hasil .label { color: #e9c9f7; font-size: 0.95rem; }
.hasil .nilai {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800;
    font-size: clamp(2.1rem, 9vw, 3.4rem);
    letter-spacing: -0.02em;
    color: #ffffff;
    line-height: 1.1;
    margin: 0.2rem 0 0.8rem;
}
.hasil .turunan { color: #f7d9ff; font-size: 0.95rem; }
.hasil .turunan b { color: #ffffff; font-weight: 600; }

/* Rincian */
.rincian { margin-top: 0.4rem; }
.rincian .baris {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.55rem 0;
    border-bottom: 1px solid rgba(42, 16, 64, 0.18);
}
.rincian .baris span:first-child { color: var(--ungu-tua); }
.rincian .baris span:last-child { font-weight: 600; text-align: right; }

.catatan { font-size: 0.88rem; color: var(--ungu-tua); margin-top: 1rem; }
.stApp h3 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700;
    color: var(--tinta);
}
</style>
""",
    unsafe_allow_html=True,
)

# =====================================
# HEADER
# =====================================
st.markdown('<h1 class="judul">Berapa biaya bensin perjalananmu?</h1>', unsafe_allow_html=True)
st.markdown(
    '<div class="sublatar">Isi jarak, konsumsi, dan harga BBM. '
    "Hasilnya langsung diperbarui saat kamu mengubah angka.</div>",
    unsafe_allow_html=True,
)

# =====================================
# INPUT
# =====================================
with st.container(border=True):
    kol_a, kol_b = st.columns(2)
    with kol_a:
        st.selectbox(
            "Kendaraan",
            list(KONSUMSI_DEFAULT),
            key="kendaraan",
            on_change=ganti_kendaraan,
        )
    with kol_b:
        st.selectbox(
            "Jenis BBM",
            list(HARGA_BBM),
            key="jenis_bbm",
            on_change=ganti_bbm,
        )

    st.number_input(
        "Jarak (km)",
        min_value=0.1,
        step=1.0,
        format="%.1f",
        key="jarak",
    )

    kol_c, kol_d = st.columns(2)
    with kol_c:
        st.number_input(
            "Konsumsi BBM (km per liter)",
            min_value=0.1,
            step=0.5,
            format="%.1f",
            key="konsumsi",
            help="Contoh: 40 berarti 1 liter bensin cukup untuk 40 km.",
        )
    with kol_d:
        st.number_input(
            "Harga BBM per liter (Rp)",
            min_value=0,
            step=500,
            key="harga",
            help="Harga awal hanya perkiraan. Sesuaikan dengan harga di SPBU.",
        )

    st.radio(
        "Rute",
        ["Satu arah", "Pulang-pergi"],
        horizontal=True,
        key="perjalanan",
    )

    with st.expander("Biaya lain dan patungan"):
        st.number_input(
            "Tol, parkir, atau biaya lain (Rp)",
            min_value=0,
            step=5000,
            key="biaya_lain",
        )
        st.number_input(
            "Jumlah orang yang patungan",
            min_value=1,
            max_value=50,
            step=1,
            key="penumpang",
        )

# =====================================
# PERHITUNGAN
# =====================================
s = st.session_state
jarak_total = s["jarak"] * 2 if s["perjalanan"] == "Pulang-pergi" else s["jarak"]
liter = jarak_total / s["konsumsi"]
biaya_bbm = liter * s["harga"]
total = biaya_bbm + s["biaya_lain"]
per_orang = total / s["penumpang"]
per_km = biaya_bbm / jarak_total

# =====================================
# HASIL
# =====================================
turunan = f"BBM <b>{angka(liter, 2)} liter</b> untuk <b>{angka(jarak_total, 1)} km</b>"
if s["penumpang"] > 1:
    turunan += f" &nbsp;|&nbsp; Per orang <b>{rupiah(per_orang)}</b>"

st.markdown(
    f"""
    <div class="hasil" role="status">
        <div class="label">Perkiraan total biaya</div>
        <div class="nilai">{rupiah(total)}</div>
        <div class="turunan">{turunan}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if s["harga"] == 0:
    st.warning("Harga BBM masih Rp 0, jadi biaya bensin dihitung nol.")

st.subheader("Rincian")

baris = [
    ("Kendaraan", s["kendaraan"]),
    ("Rute", s["perjalanan"]),
    ("Total jarak", f"{angka(jarak_total, 1)} km"),
    ("Konsumsi BBM", f"{angka(s['konsumsi'], 1)} km/liter"),
    ("Kebutuhan BBM", f"{angka(liter, 2)} liter"),
    (f"Harga {s['jenis_bbm']}", f"{rupiah(s['harga'])}/liter"),
    ("Biaya BBM", rupiah(biaya_bbm)),
    ("Biaya BBM per km", rupiah(per_km)),
]
if s["biaya_lain"] > 0:
    baris.append(("Tol, parkir, dan lainnya", rupiah(s["biaya_lain"])))
baris.append(("Total", rupiah(total)))
if s["penumpang"] > 1:
    baris.append((f"Per orang ({s['penumpang']} orang)", rupiah(per_orang)))

html_baris = "".join(
    f'<div class="baris"><span>{k}</span><span>{v}</span></div>' for k, v in baris
)
st.markdown(f'<div class="rincian">{html_baris}</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="catatan">Ini hanya perkiraan. Biaya sebenarnya bisa berbeda '
    "tergantung kondisi kendaraan, kemacetan, dan gaya berkendara.</div>",
    unsafe_allow_html=True,
)

# =====================================
# AKSI
# =====================================
ringkasan = "\n".join(f"{k}: {v}" for k, v in baris)

st.write("")
kol_x, kol_y = st.columns(2)
with kol_x:
    st.download_button(
        "Unduh ringkasan",
        data=ringkasan,
        file_name="estimasi-biaya-bbm.txt",
        mime="text/plain",
        use_container_width=True,
    )
with kol_y:
    st.button("Kembalikan ke awal", on_click=reset_semua, use_container_width=True)
