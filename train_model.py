import pandas as pd
import re
import os
import requests
from urllib.parse import urlparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score
import joblib

def extract_features(url):
    url = str(url).strip()
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    
    try:
        parsed = urlparse(url)
        raw_domain = parsed.netloc.lower()
        scheme = parsed.scheme
        path = parsed.path or ""
    except ValueError:
        return [len(url), 0, url.count("."), url.count("-"), 1, 0, 0, url.count("/"), 0, 1, 10, 1, 1, 1, 0, 0, 1, 3, 0.2, 0.2, len(url), 1]

    has_port = 1 if ":" in raw_domain.split("@")[-1] else 0
    clean_raw = raw_domain.split("@")[-1].split(":")[0]
    try:
        punycode_domain = clean_raw.encode("idna").decode("ascii")
    except Exception:
        punycode_domain = clean_raw

    is_homograph = 1 if ("xn--" in punycode_domain or not clean_raw.isascii()) else 0
    domain = raw_domain
    full_url = url.lower()
    url_len = max(len(url), 1)

    suspicious_words = ["login", "verify", "update", "secure", "bank", "free", "account", "confirm", "wallet", "bonus", "signin", "urgent", "webscr", "ebayisapi"]
    suspicious_tlds = [".xyz", ".tk", ".top", ".info", ".club", ".online", ".site", ".ga", ".ml", ".cf", ".gq", ".pw"]
    shorteners = ["bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "is.gd", "ow.ly", "cutt.ly"]
    
    brands = {
        "paypal": "paypal.com", "google": "google.com", "facebook": "facebook.com",
        "microsoft": "microsoft.com", "apple": "apple.com", "amazon": "amazon.com",
        "netflix": "netflix.com", "binance": "binance.com", "instagram": "instagram.com",
        "whatsapp": "whatsapp.com"
    }

    trusted_roots = (
        "github.com", "google.com", "microsoft.com", "youtube.com",
        "stackoverflow.com", "wikipedia.org", "linkedin.com", "apple.com",
        "amazon.com", "hue.edu.eg", "kaggle.com", "codeforces.com", "lichess.org"
    )

    brand_spoof = 0
    for brand, official_domain in brands.items():
        if brand in full_url and not punycode_domain.endswith(official_domain):
            brand_spoof = 1
            break

    is_shortened = 1 if any(s in punycode_domain for s in shorteners) else 0
    is_trusted = 1 if (url.count("@") == 0 and is_homograph == 0 and any(punycode_domain == t or punycode_domain.endswith("." + t) for t in trusted_roots)) else 0

    digits_count = sum(c.isdigit() for c in url)
    special_chars_count = sum(url.count(c) for c in ["-", "_", "?", "=", "&", "%", "@"])
    subdomain_count = max(punycode_domain.count(".") - 1, 0)

    return [
        len(url),
        len(domain),
        url.count("."),
        url.count("-"),
        url.count("@"),
        url.count("?"),
        url.count("="),
        url.count("/"),
        1 if scheme == "https" else 0,
        1 if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", punycode_domain) else 0,
        digits_count,
        1 if any(w in full_url for w in suspicious_words) else 0,
        1 if any(punycode_domain.endswith(tld) for tld in suspicious_tlds) else 0,
        brand_spoof,
        is_shortened,
        is_trusted,
        is_homograph,
        subdomain_count,
        round(digits_count / url_len, 4),
        round(special_chars_count / url_len, 4),
        len(path),
        has_port
    ]

def fetch_live_phishing_feed():
    feed_url = "https://openphish.com/feed.txt"
    try:
        response = requests.get(feed_url, timeout=10)
        if response.status_code == 200:
            urls = [line.strip() for line in response.text.splitlines() if line.strip()]
            with open("live_blacklist.txt", "w", encoding="utf-8") as f:
                f.write("\n".join(urls))
            return urls
    except Exception:
        pass
    
    if os.path.exists("live_blacklist.txt"):
        with open("live_blacklist.txt", "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    return []

if __name__ == "__main__":
    live_urls = fetch_live_phishing_feed()
    print(f"🌐 تم جلب {len(live_urls)} رابط تصيد نشط من البث الحي (OpenPhish).")

    if os.path.exists("phishing_data.csv"):
        print("📂 جاري تحميل وتنظيف قاعدة بيانات Kaggle (phishing_data.csv)...")
        df = pd.read_csv("phishing_data.csv").dropna().drop_duplicates(subset=["URL"])
        
        good_df = df[df['Label'] == 'good'].sample(n=min(30000, len(df[df['Label'] == 'good'])), random_state=42)
        bad_df = df[df['Label'] == 'bad'].sample(n=min(30000, len(df[df['Label'] == 'bad'])), random_state=42)
        
        urls = list(good_df['URL']) + list(bad_df['URL']) + live_urls
        labels = [0]*len(good_df) + [1]*len(bad_df) + [1]*len(live_urls)
    else:
        safe_defaults = ["https://www.google.com", "https://github.com"] * 50
        urls = safe_defaults + (live_urls[:100] if live_urls else ["http://paypal-login.xyz"])
        labels = [0]*len(safe_defaults) + [1]*(len(urls) - len(safe_defaults))

    print(f"⚙️ جاري استخراج 22 خاصية هندسية من {len(urls)} رابط...")
    X = [extract_features(u) for u in urls]
    y = labels

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, n_jobs=-1, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)

    joblib.dump({
        "model": model,
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "total_samples": len(urls),
        "live_count": len(live_urls)
    }, "phishing_model.pkl")

    print(f"✅ اكتمل التدريب! العينات: {len(urls)} | Accuracy: {acc*100:.2f}% | Precision: {prec*100:.2f}% | Recall: {rec*100:.2f}%")