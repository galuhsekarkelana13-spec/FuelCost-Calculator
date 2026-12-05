# FuelCost Calculator

Aplikasi web sederhana untuk menghitung estimasi kebutuhan bahan bakar dan biaya perjalanan.

## Fitur
- Pilihan kendaraan motor atau mobil
- Input jarak perjalanan
- Input konsumsi BBM (KM/liter)
- Input harga BBM per liter
- Pilihan perjalanan satu arah atau pulang-pergi
- Hasil estimasi kebutuhan BBM dan biaya

## Menjalankan di komputer
1. Install Python.
2. Buka terminal pada folder project.
3. Jalankan `py -m pip install -r requirements.txt`.
4. Jalankan `py -m streamlit run app.py`.
5. Buka alamat lokal yang ditampilkan Streamlit (biasanya http://localhost:8501).

## Rumus
- Kebutuhan BBM = total jarak / konsumsi BBM
- Estimasi biaya = kebutuhan BBM x harga BBM per liter

Hasil merupakan estimasi dan dapat berbeda dari pemakaian sebenarnya.
