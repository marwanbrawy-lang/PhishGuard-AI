# 🛡️ PhishGuard AI
### Local-First Hybrid Explainable AI (XAI) Cybersecurity Triage System

**PhishGuard AI** is a lightweight, offline-capable cybersecurity triage application built to detect phishing URLs, social-engineering emails, and suspicious files in real time—with **zero cloud dependency** and **zero data leakage**.

---

## 🚀 Key Capabilities

* **Hybrid URL Threat Detection (ML + Deterministic Rules):**
  * **Supervised Ensemble ML:** Powered by a **300-tree Random Forest Classifier** (`n_estimators=300`, `max_features='sqrt'`, `min_samples_leaf=2`) trained on **22 lexical and structural URL features** (including Shannon entropy, domain/path lengths, special symbol ratios, IP-in-URL patterns, and subdomain depth).
  * **IDN Homograph & Punycode Defense:** Detects internationalized domain spoofing (`xn--` encoding) and visual brand impersonation tricks.
  * **Threat Feed Integration:** Matches URLs against a live **OpenPhish** blacklist (`live_blacklist.txt`) with seamless local fallback when offline.
  * **Explainable AI (XAI) Verdict:** Outputs calibrated risk probabilities alongside clear, human-readable reasons explaining *why* a URL was flagged.
* **Email Social-Engineering Analyzer:**
  * Scans email bodies for psychological manipulation triggers (artificial urgency, credential-harvesting lures, financial pretexting) and extracts embedded links for immediate inspection.
* **Safe In-Memory File Hash Inspector:**
  * Computes cryptographic **`SHA-256`** and **`MD5`** file digests directly in memory without executing or writing untrusted binaries to disk.

---

## 🏗️ System Architecture & Design Principles

| Dimension | Specification |
| :--- | :--- |
| **AI Paradigm** | Supervised Classical Machine Learning (Non-Parametric Ensemble — Bagging) + Explainable AI (XAI) |
| **Architecture** | Hybrid Neuro-Symbolic (Deterministic Security Rules + Probabilistic ML Inference) |
| **Execution Model** | **100% Local-First / Air-Gapped Ready** (Runs on standard CPUs; optional internet only for threat-feed sync) |
| **Privacy & Cost** | Zero cloud API calls, zero token/context limits, and zero inference cost per scan |

---

## 🛠️ Tech Stack

* **Language:** Python 3.x
* **Frontend UI:** `Streamlit`
* **Machine Learning & Data:** `scikit-learn`, `pandas`, `joblib`
* **Security & Parsing (Standard Library):** `urllib.parse`, `re`, `math` (Shannon Entropy), `hashlib` (`MD5` / `SHA-256`)

---

## 📂 Project Structure

```text
PhishGuard-AI/
├── app.py                  # Main Streamlit web application & triage dashboard
├── train_model.py          # Feature engineering pipeline & Random Forest training script
├── phishing_model.pkl      # Serialized 300-tree Random Forest model
├── live_blacklist.txt      # Local cached OpenPhish threat feed
├── run.bat                 # One-click Windows launcher script
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## ⚙️ Installation & Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/marwanbrawy-lang/PhishGuard-AI.git
   cd PhishGuard-AI
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   * **Windows (One-Click):** Double-click `run.bat`
   * **Cross-Platform (Terminal):**
     ```bash
     streamlit run app.py
     ```

4. *(Optional)* **Retrain the model from scratch:**
   ```bash
   python train_model.py
   ```

---

## 👨‍💻 Author & Exhibition
Architected and developed by **Marwan Brawy** (Team **ZeroPhish**) — Faculty of Artificial Intelligence & Information, Horus University in Egypt (HUE) | **AXIS Projects Exhibition**.

---

## 🔒 Disclaimer
This tool is developed for educational, defensive triage, and cybersecurity research purposes. Always verify critical security alerts within an isolated environment.