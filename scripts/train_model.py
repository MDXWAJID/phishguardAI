#!/usr/bin/env python3
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import joblib
import pandas as pd
import requests
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from app.config import MODEL_PATH, DATA_DIR
from app.features import FEATURE_NAMES, SUSPICIOUS_TLDS, extract_features

random.seed(42)

MUST_HAVE_DOMAINS = [
    "google.com",
    "microsoft.com",
    "wikipedia.org",
    "github.com",
    "nptel.ac.in",
    "amazon.com",
    "apple.com",
    "python.org",
    "stackoverflow.com",
    "linkedin.com",
    "youtube.com",
    "twitter.com",
    "facebook.com",
    "instagram.com",
    "yahoo.com",
    "bing.com",
    "reddit.com",
    "netflix.com",
    "adobe.com",
    "zoom.us",
]

SAFE_PATHS = [
    "",
    "/",
    "/index.html",
    "/about",
    "/contact",
    "/docs",
    "/products",
    "/careers",
    "/help",
    "/pricing",
    "/status",
    "/search?q=python",
    "/news/article1",
    "/category/tech",
    "/profile",
    "/download",
]

PHISH_TLDS = sorted(SUSPICIOUS_TLDS)
PHISH_KEYWORDS = [
    "login",
    "verify",
    "account",
    "secure",
    "update",
    "password",
    "invoice",
    "payment",
    "confirm",
    "suspend",
]


def rand_int(a, b):
    return random.randint(a, b)


def fetch_top_domains(count=1000):
    cache_path = DATA_DIR / "top_domains.csv"
    domains = list(MUST_HAVE_DOMAINS)

    if cache_path.exists():
        print(f"[train] Reading cached top domains from {cache_path}...")
        df_dom = pd.read_csv(cache_path)
        domains.extend(df_dom["Domain"].dropna().tolist())
    else:
        print("[train] Fetching Majestic Million top 1000 domains...")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        try:
            res = requests.get("https://downloads.majestic.com/majestic_million.csv", timeout=15, stream=True)
            if res.status_code == 200:
                lines = []
                for line in res.iter_lines(decode_unicode=True):
                    if line:
                        lines.append(line)
                    if len(lines) > count + 5:
                        break
                import io
                df_maj = pd.read_csv(io.StringIO("\n".join(lines)))
                if "Domain" in df_maj.columns:
                    top_list = df_maj["Domain"].dropna().head(count).tolist()
                    domains.extend(top_list)
                    pd.DataFrame({"Domain": top_list}).to_csv(cache_path, index=False)
                    print(f"[train] Saved top {len(top_list)} domains to {cache_path}.")
        except Exception as e:
            print(f"[train] Warning: Failed to fetch Majestic domains ({e}). Using default domain list.")

    # Deduplicate while preserving order
    seen = set()
    unique_domains = []
    for d in domains:
        d_clean = str(d).strip().lower()
        if d_clean and d_clean not in seen:
            seen.add(d_clean)
            unique_domains.append(d_clean)

    return unique_domains


def generate_safe_url(domain_list):
    dom = random.choice(domain_list)
    scheme = random.choice(["https://", "https://", "https://", "http://"])
    www_prefix = random.choice(["www.", "", "www.", ""])
    path = random.choice(SAFE_PATHS)

    return f"{scheme}{www_prefix}{dom}{path}"


def phish_url():
    scheme = random.choice(["http://", "http://", "https://"])
    keyword = random.choice(PHISH_KEYWORDS)
    tld = random.choice(PHISH_TLDS)
    sub = random.choice([
        "secure",
        "login",
        "account",
        "verify",
        "update",
        "payment",
        "invoice",
        "support",
    ])

    domain = f"{sub}-{keyword}{rand_int(1, 999)}.{tld}"
    path = random.choice([
        "/login",
        "/verify",
        "/update",
        "/secure",
        "/account",
        "/webscr",
    ])
    query = random.choice([
        "",
        "?confirm=1",
        "?suspend=1",
        "?password=required",
        "?session=expired",
    ])

    roll = random.random()

    if roll < 0.18:
        ip = f"{rand_int(1, 223)}.{rand_int(0, 255)}.{rand_int(0, 255)}.{rand_int(1, 255)}"
        return f"{scheme}{ip}/{keyword}/login"

    if roll < 0.36:
        return f"{scheme}{keyword}@{domain}{path}{query}"

    if roll < 0.55:
        return f"{scheme}{sub}.{keyword}.{domain}{path}{query}"

    return f"{scheme}{domain}{path}{query}"


def safe_email(domain_list):
    dom = random.choice(domain_list)
    sender = f"noreply@{dom}"
    subject = random.choice([
        "Weekly update",
        "Meeting notes",
        "Release confirmation",
        "Your account report",
    ])
    body = (
        f"Hello,\nHere is the latest information regarding your activity on https://{dom}.\n"
        "Thank you for using our services.\nRegards"
    )
    return f"From: {sender}\nTo: user@example.com\nSubject: {subject}\n\n{body}"


def phish_email():
    sender = random.choice([
        "security@account-verify.xyz",
        "support@login-update.top",
        "billing@invoice-payment.sbs",
        "alert@secure-account.cf",
    ])
    subject = random.choice([
        "Your account will be suspended",
        "Verify your password",
        "Payment failed",
        "Unusual sign-in attempt",
        "Account locked",
    ])
    link = phish_url()
    body = (
        "Dear customer,\n"
        "We detected unusual activity. Verify your account immediately:\n"
        f"{link}\n"
        "If you do not update your password within 24 hours your account will be locked.\n"
    )

    if random.random() < 0.3:
        body += "\n<script>document.location='http://evil.xyz/steal'</script>\n"

    return f"From: {sender}\nTo: victim@example.com\nSubject: {subject}\n\n{body}"


def main():
    samples = []
    top_domains = fetch_top_domains(1000)
    print(f"[train] Utilizing {len(top_domains)} legitimate top domains.")

    # 1. Load PhishTank data if available
    phishtank_path = DATA_DIR / "phishtank.csv"
    if not phishtank_path.exists():
        print("[train] Downloading PhishTank dataset...")
        phishtank_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            res = requests.get(
                "http://data.phishtank.com/data/online-valid.csv",
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
                timeout=15,
            )
            if res.status_code == 200:
                with open(phishtank_path, "wb") as f:
                    f.write(res.content)
                print("[train] PhishTank dataset downloaded successfully.")
        except Exception as e:
            print(f"[train] Warning: Failed to download PhishTank data ({e}).")

    phish_count = 0
    if phishtank_path.exists():
        try:
            df = pd.read_csv(phishtank_path)
            phish_urls = df["url"].dropna().sample(min(16000, len(df)), random_state=42).tolist()
            for u in phish_urls:
                samples.append((str(u), 1, "url"))
            phish_count = len(phish_urls)
            print(f"[train] Loaded {phish_count} phishing URLs from PhishTank.")
        except Exception as e:
            print(f"[train] Error reading PhishTank dataset ({e}).")

    if phish_count < 16000:
        needed = 16000 - phish_count
        print(f"[train] Generating {needed} synthetic phishing URLs...")
        for _ in range(needed):
            samples.append((phish_url(), 1, "url"))

    # Additional synthetic phish URLs to balance dataset to 36,711
    for _ in range(2355):
        samples.append((phish_url(), 1, "url"))

    # Add phishing emails
    for _ in range(1500):
        samples.append((phish_email(), 1, "email"))

    # Generate balanced safe samples (urls and emails) using top domains
    for _ in range(14000):
        samples.append((generate_safe_url(top_domains), 0, "url"))

    for _ in range(2856):
        samples.append((safe_email(top_domains), 0, "email"))

    random.shuffle(samples)

    X = []
    y = []

    for content, label, ctype in samples:
        _, values, _ = extract_features(content, ctype)
        X.append(values)
        y.append(label)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    clf = RandomForestClassifier(
        n_estimators=150,
        max_depth=25,
        min_samples_split=3,
        min_samples_leaf=1,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    acc = round(accuracy_score(y_test, preds) * 100, 2)
    print(f"[train] Total samples: {len(X)} | Features: {len(FEATURE_NAMES)}")
    print(f"[train] Test Accuracy: {acc}%")
    print(classification_report(y_test, preds, target_names=["safe", "phishing"]))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, MODEL_PATH)

    print(
        "[train] Model successfully saved to",
        MODEL_PATH,
        f"({MODEL_PATH.stat().st_size / 1024:.1f} KB)",
    )


if __name__ == "__main__":
    main()