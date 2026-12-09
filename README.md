# 🛡️ PhishGuard AI — Hybrid Threat Detection & Security Triage

**PhishGuard AI** is a local, offline-capable cybersecurity triage platform that combines **Live Threat Intelligence** with **Explainable Machine Learning** to detect phishing URLs, analyze suspicious emails, and inspect file cryptographic hashes.

---

## ✨ Key Features

1. **🔗 URL AI Scanner (Hybrid Detection + Explainable AI)**
   - **Layer 1 (Live Threat Feed):** Instant `O(1)` lookup against active phishing URLs fetched from **OpenPhish** (cached locally in `live_blacklist.txt` for offline resilience).
   - **Layer 2 (Static ML Engine):** A **Random Forest Classifier** (`300` trees, `22` engineered lexical/structural features) trained on balanced phishing and legitimate URLs (`87.55%` Accuracy, `88.61%` Precision, `86.30%` Recall).
   - **Advanced Attack Detection:** Detects **IDN Homograph / Punycode (`xn--`)** lookalike domains, URL `@` userinfo tricks, brand/subdomain spoofing, and URL shorteners.
   - **Explainable Breakdown:** Displays clear feature indicators alongside risk scores and exports downloadable `.txt` security reports.

2. **📧 Email Phishing Analyzer**
   - Detects psychological social-engineering tactics (urgency, credential harvesting, financial lures, reward scams) and aggressive formatting.
   - Automatically extracts embedded URLs via Regex and evaluates each link using the ML model and live blacklist.

3. **📁 File Hash Inspector**
   - Safely computes **SHA-256** and **MD5** cryptographic hashes in memory without executing the uploaded file.

---

## 🚀 Quick Start (Local Setup)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/marwanbrawy-lang/PhishGuard-AI.git
   cd PhishGuard-AI
   ```

2. **Create a virtual environment, install dependencies, and train/load the model:**
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   python train_model.py

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```
   *(On Windows, you can also double-click `Run_PhishGuard.bat` for 1-click launch.)*

4. **(Optional) Retrain the model from scratch:**
   Place `phishing_data.csv` in the root directory and run:
   ```bash
   python train_model.py
   ```

---

## ⚠️ Disclaimer
This tool is developed for educational, research, and defensive security triage purposes. Static URL analysis should be complemented with dynamic sandboxing and domain/email header checks in production environments.