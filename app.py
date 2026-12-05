import streamlit as st

# =====================================
# KONFIGURASI HALAMAN
# =====================================
st.set_page_config(
    page_title="FuelCost Calculator",
    page_icon="⛽",
    layout="centered"
)

# =====================================
# DESAIN TAMPILAN
# =====================================
st.markdown("""
<style>
    .stApp {
        background-color: #f4f8fc;
    }
    .main-title {
        text-align: center;
        color: #155e9b;
        font-size: 36px;
        font-weight: bold;
    }
    .subtitle {
        text-align: center;
        color: #64748b;
        font-size: 15px;
    }
    .result-box {
        background-color: #e5f1ff;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #bfdbfe;
    }
    .result-label {
        color: #475569;
        font-size: 14px;
    }
    .result-value {
        color: #155e9b;
        font-size: 27px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def reset_data():
    """Hapus hasil perhitungan yang tersimpan."""
    st.session_state.pop("hasil", None)


# =====================================
# HEADER APLIKASI
# =====================================
st.markdown(
    '<div class="main-title">⛽ FuelCost Calculator</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">'
    'Hitung estimasi biaya bahan bakar perjalananmu dengan mudah!'
    '</div>',
    unsafe_allow_html=True
)
st.write("")
st.divider()

# =====================================
# FORM INPUT DATA
# =====================================
st.subheader("📝 Data Perjalanan")

with st.form("form_perjalanan"):
    kendaraan = st.selectbox(
        "Jenis Kendaraan",
        ["Motor", "Mobil"]
    )

    jarak = st.number_input(
        "Jarak Perjalanan (KM)",
        min_value=0.1,
        value=100.0,
        step=1.0
    )

    konsumsi_default = 40.0 if kendaraan == "Motor" else 12.0
    konsumsi = st.number_input(
        "Konsumsi BBM (KM/Liter)",
        min_value=0.1,
        value=konsumsi_default,
        step=0.5,
        help="Masukkan efisiensi kendaraan. Contoh: 40 berarti 1 liter untuk 40 km."
    )

    harga = st.number_input(
        "Harga BBM per Liter (Rp)",
        min_value=0,
        value=10000,
        step=500
    )

    perjalanan = st.radio(
        "Jenis Perjalanan",
        ["Satu Arah", "Pulang-Pergi"],
        horizontal=True
    )

    hitung = st.form_submit_button(
        "🧮 Hitung Estimasi Biaya",
        use_container_width=True
    )

# =====================================
# PROSES PERHITUNGAN
# =====================================
if hitung:
    total_jarak = jarak * 2 if perjalanan == "Pulang-Pergi" else jarak
    kebutuhan_bbm = total_jarak / konsumsi
    total_biaya = kebutuhan_bbm * harga

    st.session_state["hasil"] = {
        "kendaraan": kendaraan,
        "jarak": total_jarak,
        "konsumsi": konsumsi,
        "harga": harga,
        "bbm": kebutuhan_bbm,
        "biaya": total_biaya,
        "perjalanan": perjalanan
    }

# =====================================
# MENAMPILKAN HASIL
# =====================================
if "hasil" in st.session_state:
    hasil = st.session_state["hasil"]

    st.divider()
    st.subheader("📊 Hasil Estimasi Perjalanan")
    st.success("Perhitungan berhasil dilakukan!")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Jarak", f"{hasil['jarak']:,.1f} KM")
    with col2:
        st.metric("Kebutuhan BBM", f"{hasil['bbm']:,.2f} Liter")

    st.markdown(
        f"""
        <div class="result-box">
            <div class="result-label">
                Estimasi Total Biaya Bahan Bakar
            </div>
            <div class="result-value">
                Rp {hasil['biaya']:,.0f}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")
    st.subheader("📋 Rincian Perhitungan")
    st.write(f"**Jenis kendaraan:** {hasil['kendaraan']}")
    st.write(f"**Jenis perjalanan:** {hasil['perjalanan']}")
    st.write(f"**Total jarak:** {hasil['jarak']:,.1f} KM")
    st.write(f"**Konsumsi BBM:** {hasil['konsumsi']:,.1f} KM/Liter")
    st.write(f"**Harga BBM:** Rp {hasil['harga']:,.0f}/Liter")
    st.write(f"**Kebutuhan BBM:** {hasil['bbm']:,.2f} Liter")
    st.write(f"**Total biaya:** Rp {hasil['biaya']:,.0f}")

    st.info(
        "Catatan: Hasil perhitungan merupakan estimasi. Biaya sebenarnya "
        "dapat berbeda tergantung kondisi kendaraan, lalu lintas, dan perjalanan."
    )

st.write("")
st.button(
    "🔄 Reset Perhitungan",
    use_container_width=True,
    on_click=reset_data
)

st.divider()
st.markdown(
    "<center>FuelCost Calculator | Aplikasi Estimasi Biaya BBM</center>",
    unsafe_allow_html=True
)
