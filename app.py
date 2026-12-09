import streamlit as st
import joblib
import hashlib
import os
import re
from datetime import datetime
from train_model import extract_features, fetch_live_phishing_feed

st.set_page_config(page_title="PhishGuard AI", page_icon="🛡️", layout="wide")

saved_data = joblib.load("phishing_model.pkl")
model = saved_data["model"]
model_accuracy = saved_data["accuracy"]
total_samples = saved_data.get("total_samples", 60)

def load_blacklist():
    if os.path.exists("live_blacklist.txt"):
        with open("live_blacklist.txt", "r", encoding="utf-8") as f:
            return set(line.strip().lower() for line in f if line.strip())
    return set()

live_blacklist = load_blacklist()

with st.sidebar:
    st.title("🛡️ PhishGuard AI")
    st.markdown("**Hybrid Threat Detection System**")
    st.divider()
    st.metric("Model Algorithm", "Random Forest")
    st.metric("Training Dataset", f"{total_samples:,} URLs")
    st.metric("Validation Accuracy", f"{model_accuracy * 100:.1f}%")
    st.metric("Live Threat Feed", f"{len(live_blacklist):,} Active Threats")
    st.divider()
    
    if st.button("🔄 Update Live Threat Feed"):
        with st.spinner("Fetching latest phishing URLs from OpenPhish..."):
            new_urls = fetch_live_phishing_feed()
            if new_urls:
                st.success(f"Updated! Loaded {len(new_urls):,} active threats.")
                st.rerun()
            else:
                st.warning("Offline mode: Using cached threat feed.")

st.title("🛡️ PhishGuard AI — Threat Detection & Triage")
st.write("Dual-layer protection combining **Live Threat Intelligence** and **Machine Learning (17 URL Features)**.")

tab1, tab2, tab3 = st.tabs(["🔗 URL AI Scanner", "📧 Email Phishing Analyzer", "📁 File Hash Inspector"])

# ================= TAB 1: URL SCANNER =================
with tab1:
    url_input = st.text_input("Enter Target URL:", placeholder="e.g., https://paypal.com.security-check-account.xyz/login")

    if st.button("Scan URL with AI", type="primary"):
        if not url_input.strip():
            st.warning("Please enter a URL first.")
        else:
            clean_url = url_input.strip()
            is_known_live_threat = clean_url.lower() in live_blacklist

            features = extract_features(clean_url)
            prob = model.predict_proba([features])[0][1]
            is_homograph = features[16] == 1
            
            if is_known_live_threat:
                risk_score = 100.0
            elif is_homograph:
                risk_score = max(round(prob * 100, 1), 92.0)
            else:
                risk_score = round(prob * 100, 1)

            st.divider()
            col_res1, col_res2 = st.columns([1, 2])

            with col_res1:
                st.metric("Final Risk Score", f"{risk_score}%")
                st.progress(risk_score / 100)

            with col_res2:
                if is_known_live_threat:
                    verdict = "CONFIRMED ACTIVE THREAT (Found in Live Phishing Feed)"
                    st.error(f"🚨 Verdict: **{verdict}**")
                elif is_homograph:
                    verdict = "HIGH RISK (IDN Homograph / Lookalike Attack Detected)"
                    st.error(f"🚨 Verdict: **{verdict}**")
                elif risk_score >= 60:
                    verdict = "HIGH RISK (AI Phishing Detection)"
                    st.error(f"🚨 Verdict: **{verdict}**")
                elif risk_score >= 35:
                    verdict = "SUSPICIOUS (Proceed with Caution)"
                    st.warning(f"⚠️ Verdict: **{verdict}**")
                else:
                    verdict = "SAFE (Legitimate URL)"
                    st.success(f"✅ Verdict: **{verdict}**")

            st.subheader("🔍 Feature Breakdown (Explainable AI)")
            row1_c1, row1_c2, row1_c3 = st.columns(3)
            row1_c1.metric("Trusted Domain", "Verified ✅" if features[15] == 1 else "Unknown ❓")
            row1_c2.metric("HTTPS Encryption", "Yes ✅" if features[8] == 1 else "No ❌")
            row1_c3.metric("Brand Spoofing", "Detected 🚨" if features[13] == 1 else "None ✅")

            row2_c1, row2_c2, row2_c3 = st.columns(3)
            row2_c1.metric("Homograph (IDN)", "Detected 🚨" if is_homograph else "None ✅")
            row2_c2.metric("Shortened URL", "Yes ⚠️" if features[14] == 1 else "No ✅")
            row2_c3.metric("Live Feed Match", "MATCH 🚨" if is_known_live_threat else "Clean ✅")

            report_text = (
                f"=== PHISHGUARD AI SECURITY REPORT ===\n"
                f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Target URL: {clean_url}\n"
                f"Risk Score: {risk_score}%\n"
                f"Verdict: {verdict}\n"
                f"Trusted Domain: {'Yes' if features[15] == 1 else 'No'}\n"
                f"Homograph Attack: {'Yes' if is_homograph else 'No'}\n"
                f"Live Feed Match: {'Yes' if is_known_live_threat else 'No'}\n"
                f"HTTPS Enabled: {'Yes' if features[8] == 1 else 'No'}\n"
                f"Brand Spoofing: {'Yes' if features[13] == 1 else 'No'}\n"
                f"=====================================\n"
            )
            st.download_button("📥 Download Security Report (.txt)", data=report_text, file_name="phishguard_report.txt")

# ================= TAB 2: ADVANCED EMAIL ANALYZER =================
with tab2:
    email_text = st.text_area("Paste Full Email (Subject + Body):", height=180,
                              placeholder="Paste suspicious email content here...")

    if st.button("Analyze Email with AI", type="primary"):
        if not email_text.strip():
            st.warning("Please paste some text to analyze.")
        else:
            text_lower = email_text.lower()
            
            tactics = {
                "Urgency & Pressure": ["urgent", "immediately", "24 hours", "expire", "act now", "final notice", "deadline", "asap"],
                "Account & Credential Harvesting": ["suspended", "verify", "password", "otp", "pin", "login", "account locked", "unusual activity", "security alert", "confirm your identity"],
                "Financial & Invoice Lures": ["bank", "invoice", "unauthorized", "transaction", "billing", "payment declined", "refund", "tax", "wire transfer"],
                "Greed & Reward Scams": ["winner", "prize", "free", "bonus", "gift card", "crypto", "airdrop", "claim", "congratulations"]
            }

            detected_tactics = []
            matched_keywords = []
            for category, words in tactics.items():
                hits = [w for w in words if w in text_lower]
                if hits:
                    detected_tactics.append(category)
                    matched_keywords.extend(hits)

            extracted_urls = re.findall(r'(https?://[^\s<>"\]\)\(]+|www\.[^\s<>"\]\)\(]+)', email_text)
            malicious_urls = []
            max_url_risk = 0.0

            for u in extracted_urls:
                if u.lower() in live_blacklist:
                    malicious_urls.append((u, 100.0))
                    max_url_risk = 100.0
                else:
                    feats = extract_features(u)
                    u_prob = round(model.predict_proba([feats])[0][1] * 100, 1)
                    if feats[16] == 1:
                        u_prob = max(u_prob, 92.0)
                    if u_prob >= 55:
                        malicious_urls.append((u, u_prob))
                    max_url_risk = max(max_url_risk, u_prob)

            caps_words = [w for w in email_text.split() if len(w) >= 4 and w.isupper()]
            excessive_caps = len(caps_words) >= 3

            nlp_score = len(detected_tactics) * 20 + len(matched_keywords) * 5 + (15 if excessive_caps else 0)
            final_email_score = min(max(nlp_score, max_url_risk), 100.0)

            st.divider()
            col_e1, col_e2 = st.columns([1, 2])
            with col_e1:
                st.metric("Email Threat Score", f"{final_email_score:.1f}%")
                st.progress(final_email_score / 100)
            with col_e2:
                if final_email_score >= 60:
                    st.error("🚨 Verdict: **HIGH RISK PHISHING EMAIL**")
                elif final_email_score >= 30:
                    st.warning("⚠️ Verdict: **SUSPICIOUS EMAIL (Verify Sender)**")
                else:
                    st.success("✅ Verdict: **SAFE / LEGITIMATE MESSAGE**")

            if detected_tactics:
                st.error(f"🧠 **Psychological Tactics Detected:** {', '.join(detected_tactics)}")
                st.write(f"**Trigger Phrases:** `{', '.join(set(matched_keywords))}`")
            if excessive_caps:
                st.warning(f"📢 **Aggressive Formatting:** Excessive ALL-CAPS words detected ({', '.join(caps_words[:5])}).")
            
            if extracted_urls:
                st.subheader(f"🔗 Embedded Links Analyzed by ML ({len(extracted_urls)} found)")
                for u, r in malicious_urls:
                    st.error(f"🚨 Malicious Link ({r}% risk): `{u}`")
                if not malicious_urls:
                    st.success("✅ All embedded links passed ML safety checks.")

# ================= TAB 3: FILE HASH INSPECTOR =================
with tab3:
    uploaded_file = st.file_uploader("Upload a file to generate cryptographic hashes (Safe local inspection — file is not executed):")

    if uploaded_file is not None:
        file_bytes = uploaded_file.read()
        md5_hash = hashlib.md5(file_bytes).hexdigest()
        sha256_hash = hashlib.sha256(file_bytes).hexdigest()

        st.success(f"File **{uploaded_file.name}** analyzed successfully ({len(file_bytes)} bytes).")
        st.code(f"SHA-256: {sha256_hash}\nMD5:     {md5_hash}", language="text")
        st.info("💡 You can cross-check this SHA-256 hash against threat intelligence databases like VirusTotal.")