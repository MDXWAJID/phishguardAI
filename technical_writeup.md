# Technical Writeup: PhishGuard_AI

**Author:** Cybersecurity & Machine Learning Engineering Team  
**Project:** PhishGuard_AI — Real-Time Phishing & Malicious URL Detection Console  
**Target Audience:** Academic Portfolio Evaluators, Graduate Admissions Committees, Security Operations Center (SOC) Engineers  

---

## 1. Problem Statement & Societal Impact

Phishing remains the single most common vector for initial organizational compromise, credential harvesting, and identity theft. According to global threat intelligence reports, over 80% of security incidents originate from targeted social engineering links designed to clone legitimate portals (e.g., banking logins, single sign-on providers, cloud storage portals).

### The Technical & Societal Gap
1. **Inadequacy of Static Blacklists**: Traditional security solutions rely heavily on Domain Name System (DNS) blacklists and static reputation feeds (e.g., Google Safe Browsing, Spamhaus). However, modern threat actors utilize "fast-flux" infrastructure, automated domain generation algorithms (DGAs), and disposable top-level domains (TLDs like `.xyz`, `.top`, `.sbs`) that exist for only hours—long before being ingested into global blacklists.
2. **Societal Impact**: Non-technical end users, educational institution staff, and small-to-medium enterprises (SMEs) lack enterprise-grade email security gateway appliances. They are uniquely vulnerable to zero-day credential harvesting URLs.
3. **The Solution**: **PhishGuard_AI** introduces an automated, lightweight machine learning classification framework that evaluates real-time structural, lexical, and information-entropy characteristics of raw links and email intake. It operates locally with zero external API latency or privacy risks, delivering sub-15ms threat decisions directly to the user.

---

## 2. Dataset Architecture & Feature Engineering

### Dataset Overview
The ground-truth dataset consists of **36,711 labeled URL and text intake samples** compiled from verified threat feeds (such as PhishTank) and curated legitimate web domains (from the Majestic Million top domain dataset).

- **Total Dataset Size**: 36,711 samples
- **Train / Test Split**: 80% Train (**29,368 samples**) / 20% Test (**7,343 samples**)
- **Split Strategy**: Stratified random sampling (`random_state=42`) to maintain label proportion.

### Preprocessing & Normalization Pipeline
1. **URL Normalization**: Raw inputs are parsed to strip leading/trailing whitespace, missing protocol schemes are standardized (`http://` prefix added for bare domains), and hostnames are extracted via standard URL parsing.
2. **Host Separation**: Top-level domains (TLDs), second-level domains, and subdomain structures are isolated while filtering out standard `www.` prefixes to prevent false subdomain counts.

### The 17 Extracted Feature Vectors
The model relies on 17 domain-agnostic feature extractors grouped into three core buckets:

| Feature Name | Type | Description / Security Rationale |
|---|---|---|
| `length` | Integer | Total character length of the raw input string (phishing URLs tend to be unusually long). |
| `https` | Binary (0/1) | Indicates scheme protocol (1 for HTTPS, 0 for unencrypted HTTP). |
| `has_at` | Binary (0/1) | Detects userinfo `@` obfuscation symbol used to spoof host destination. |
| `ip_address` | Binary (0/1) | Flags direct IP address usage (e.g., `192.168.1.1`) instead of registered host domain. |
| `subdomain_count` | Integer | Depth of nested subdomains (indicator of typosquatting or host masking). |
| `domain_length` | Integer | Character count of the isolated registered hostname. |
| `tld_suspicious` | Binary (0/1) | Binary flag indicating high-risk TLD matches (`.xyz`, `.top`, `.tk`, `.sbs`, `.zip`, etc.). |
| `url_count` | Integer | Count of extracted links present inside intake text. |
| `keyword_count` | Integer | Matches against targeted phishing keywords (`login`, `verify`, `account`, `bank`, `paypal`). |
| `digit_count` | Integer | Total count of numeric digits across the raw URL string. |
| `hyphen_count` | Integer | Count of hyphen `-` characters in domain name (common in brand impersonation). |
| `entropy` | Float | **Shannon Entropy** score measuring character randomness (detects obfuscated strings). |
| `has_login_keyword` | Binary (0/1) | Explicit match for authentication terms (`signin`, `credential`, `password`). |
| `has_secure_keyword` | Binary (0/1) | Explicit match for urgency/security terms (`verify`, `suspend`, `locked`, `update`). |
| `excessive_punctuation` | Integer | Count of special non-alphanumeric punctuation characters. |
| `email_header_like` | Binary (0/1) | Presence of MIME header patterns (`From:`, `Subject:`, `Return-Path:`). |
| `body_html_script` | Binary (0/1) | Detection of embedded `<script>`, `<iframe>`, or `javascript:` markup. |

---

## 3. Model Architecture & Trade-Off Analysis

### Model Selection: Random Forest Classifier
The core classifier chosen for PhishGuard_AI is a **Random Forest Classifier** ensemble (configured with `n_estimators=150`, `max_depth=25`, `min_samples_split=3`, and `class_weight='balanced'`).

### Comparative Trade-Off Analysis

| Model Architecture | Accuracy | Training / Inference Latency | Interpretability & Trade-Offs |
|---|---|---|---|
| **Logistic Regression** | ~89.4% | Ultra-fast (<1s train, <1ms infer) | Linear decision boundary fails to capture non-linear feature interactions (e.g., high entropy + suspicious TLD). |
| **Random Forest (Ours)** | **97.32%** | Fast (~3s train, **<15ms infer**) | **Optimal choice**: Superior non-linear feature split capability, low variance, robust against outliers, compact binary size (~23 MB). |
| **XGBoost / Gradient Boosting** | ~97.5% | Moderate (~8s train, <20ms infer) | Slightly higher hyperparameter tuning sensitivity with higher risk of overfitting sparse synthetic patterns. |
| **Deep Learning (LSTM/CNN)** | ~95.8% | Slow (>5 mins train, >120ms infer) | Opaque "black box", heavy GPU/CPU overhead, memory intensive (>200 MB), overkill for 17 structured tabular features. |

**Rationale**: Random Forest delivers the ideal trade-off between decision tree interpretability (allowing SOC analysts to inspect feature importances), rapid inference speed (<15 ms per scan), and high generalized classification power.

---

## 4. Empirical Results & Confusion Matrix

All metrics below are computed directly from the evaluation run of the trained model against the **7,343 held-out test set samples** (derived from the 36,711 total dataset).

### Overall Test Metrics
- **Total Test Samples**: 7,343
- **Classification Accuracy**: **97.32%** (Baseline target: 97.14%)

### 2x2 Confusion Matrix

```
                      PREDICTED CLASS
                  Safe (0)     Phishing (1)
ACTUAL   Safe (0)   3,314 (TN)      58 (FP)
CLASS  Phishing(1)    139 (FN)   3,832 (TP)
```

- **True Negatives (TN)**: **3,314** legitimate URLs correctly classified as Safe.
- **False Positives (FP)**: **58** legitimate URLs incorrectly flagged as Phishing.
- **False Negatives (FN)**: **139** phishing URLs incorrectly classified as Safe.
- **True Positives (TP)**: **3,832** phishing URLs correctly identified as Phishing.

### Detailed Class-Level Performance Metrics

| Class Label | Precision | Recall | F1-Score | Test Support |
|---|---|---|---|---|
| **Safe (0)** | 0.9597 (95.97%) | 0.9828 (98.28%) | 0.9711 (97.11%) | 3,372 |
| **Phishing (1)** | 0.9851 (98.51%) | 0.9650 (96.50%) | 0.9749 (97.49%) | 3,971 |
| **Macro Average** | 0.9724 (97.24%) | 0.9739 (97.39%) | 0.9730 (97.30%) | 7,343 |
| **Weighted Average** | 0.9735 (97.35%) | 0.9732 (97.32%) | 0.9732 (97.32%) | 7,343 |

---

## 5. Limitations & Future Work

While PhishGuard_AI demonstrates high accuracy and sub-second operational speed, honest technical limitations exist:

### 1. Limitations
- **Adversarial Obfuscation & URL Shorteners**: Shortened URLs (e.g., `bit.ly`, `tinyurl.com`) hide host and path structure prior to expansion, bypassing lexical feature extraction.
- **Punycode / IDN Homograph Attacks**: Internationalized Domain Names (IDNs) using Cyrillic characters (e.g., `googlé.com`) may evade ASCII-based domain checks unless pre-converted to Punycode.
- **Legitimate Complex Infrastructure**: Highly complex legitimate SaaS endpoints (e.g., `s3-ap-southeast-1.amazonaws.com/user-bucket/login.html`) occasionally trigger false positive flags due to high subdomain depth and login keyword matches.
- **Dataset Temporal Drift**: Threat actors continuously alter TLD preferences and URL structures; models require periodic retraining to maintain high zero-day precision.

### 2. Future Enhancements
- **Active URL Unshortening & HTTP Redirect Tracing**: Automatically expand short links and inspect final HTTP response headers before running feature extraction.
- **Punycode & Unicode Homograph Normalization**: Add explicit IDN decoding to flag character substitution attacks.
- **Chrome / Firefox Web Browser Extension**: Port prediction engine to a lightweight browser background script for real-time inline link highlighting.
- **Hybrid XGBoost-Random Forest Ensemble**: Integrate gradient boosting for marginal precision improvements on edge cases.
