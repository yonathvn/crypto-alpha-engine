# 🛡️ Institutional-Grade Crypto Alpha Engine (Hybrid Buffett-Simons)

![Python](https://img.shields.io/badge/Python-3.10-blue) ![AI](https://img.shields.io/badge/AI-Gemini%20%2B%20FinBERT-orange) ![Finance](https://img.shields.io/badge/Strategy-Macro%20Swing-green)

## 📋 Executive Summary
Project ini adalah sistem **Algorithmic Trading & Investment Advisor** otonom yang dirancang untuk menangkap peluang *swing trading* jangka menengah (3-Hari) di pasar Cryptocurrency.

Berbeda dengan bot trading konvensional yang hanya mengandalkan indikator teknikal, sistem ini mengadopsi pendekatan **Multi-Modal Data Fusion**, menggabungkan 4 pilar data:
1.  **Valuasi Fundamental** (Logarithmic Regression / "Fair Value").
2.  **Kondisi Makroekonomi Global** (DXY & US Treasury Yields).
3.  **Analisis Sentimen Berita** (NLP dengan FinBERT & LLM Gemini).
4.  **Aktivitas On-Chain** (Deteksi aliran dana "Whale" ke Exchange).

Sistem ini berjalan 24/7 sebagai "Watchdog", mengirimkan sinyal real-time ke Telegram, dan melakukan simulasi trading otomatis (*Paper Trading*) untuk memvalidasi strategi secara forward-testing.

---

## 🧠 The Strategy: "Hybrid Buffett-Simons"

Algoritma pengambilan keputusan didasarkan pada sistem pembobotan skor (*Weighted Scoring System*) 0-100:

| Komponen Strategi | Bobot | Deskripsi Logika |
| :--- | :--- | :--- |
| **1. Valuation (Buffett)** | **30%** | Menggunakan *Logarithmic Regression Bands* (untuk BTC) dan *EMA Mean Reversion* (untuk Altcoins) untuk menentukan apakah harga aset sedang "Undervalued" (Murah) atau "Overvalued" (Mahal). |
| **2. Global Macro** | **30%** | Menganalisis Indeks Dolar AS (DXY). Jika Dolar melemah (Risk-On), skor Crypto meningkat. Jika Dolar menguat (Risk-Off), skor Crypto menurun. |
| **3. Technical Trend** | **25%** | Menganalisis struktur pasar pada timeframe **3-Hari (3D)** menggunakan EMA 21/55 Cross dan RSI Regime untuk mendeteksi momentum. |
| **4. Sentiment & Flow** | **15%** | Menggunakan AI (**FinBERT**) untuk membaca sentimen berita global dan API Blockchain (**Bitquery**) untuk mendeteksi potensi *dump* oleh pemegang besar (Whale). |

**Keputusan:**
* **STRONG BUY (Score > 80):** Eksekusi beli agresif.
* **ACCUMULATE (Score 60-79):** Cicil beli bertahap.
* **HOLD/NEUTRAL (Score 31-59):** Pertahankan posisi.
* **SELL/AVOID (Score < 30):** Jual atau hindari pasar.

---

## 🏗️ Technical Architecture

Sistem dibangun secara modular menggunakan Python:

* **Data Layer:** `ccxt` (Indodax Integration), `yfinance` (Macro Data), `newspaper3k` (News Scraper).
* **Intelligence Layer:**
    * `valuation.py`: Modul matematika SciPy untuk regresi kurva.
    * `sentiment_engine.py`: HuggingFace Transformers (FinBERT).
    * `llm_engine.py`: Google Gemini 1.5 Flash untuk analisis naratif.
* **Execution Layer:**
    * `scheduler.py`: Background service untuk monitoring 24/7.
    * `portfolio_manager.py`: Sistem akuntansi otomatis (CSV/JSON based) untuk mencatat PnL.
* **Presentation Layer:** `Streamlit` Dashboard & Telegram Bot API.

---

## 📊 Features

### 1. Live Dashboard & Backtest Validator
Dashboard interaktif untuk memantau performa 7 aset sekaligus (BTC, ETH, SOL, XRP, BNB, PEPE, SHIB) dengan konversi mata uang otomatis (IDR to USD). Dilengkapi fitur **Time Machine** untuk menguji strategi pada data historis.

### 2. AI Watchdog & Telegram Alerts
Bot berjalan di latar belakang, memindai pasar setiap jam. Jika peluang terdeteksi, bot mengirim notifikasi ke Telegram yang berisi analisis naratif yang ditulis oleh **Generative AI**.

### 3. Automated Paper Trading
Setiap sinyal yang valid dieksekusi dalam simulasi portfolio. Sistem mencatat harga beli, tanggal, dan menghitung Profit/Loss secara otomatis saat sinyal jual muncul.

---

## 🚀 Installation & Setup

1.  **Clone Repository**
    ```bash
    git clone [https://github.com/username/crypto-advisor.git](https://github.com/username/crypto-advisor.git)
    cd crypto-advisor
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Keys**
    Edit file `config.py` dan masukkan API Key untuk:
    * CryptoPanic (News Source)
    * Bitquery (On-Chain Data)
    * Google Gemini (AI Analyst)
    * Telegram Bot Token

4.  **Run the System**
    * *Dashboard:* `streamlit run app.py`
    * *Watchdog:* `python scheduler.py`

---

## 📈 Future Roadmap
* [ ] Integrasi Trading Eksekusi Riil (Live API Trading).
* [ ] Penambahan Model Prediksi Harga LSTM/Prophet.
* [ ] Penerapan Stop Loss Dinamis berbasis Volatilitas (ATR) pada Auto-Trader.

---

*Disclaimer: Project ini dibuat untuk tujuan edukasi dan portofolio Data Science. Bukan saran finansial.*