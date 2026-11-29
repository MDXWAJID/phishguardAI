# PhishGuard_AI — Real-Time Phishing & Malicious URL Detection System

**PhishGuard_AI** is a locally-deployable cybersecurity threat detection web application that classifies suspicious URLs and raw email bodies in real time. Built for Security Operations Center (SOC) workflows and academic research, it replaces brittle static blacklists with an automated machine learning feature-extraction pipeline.

---

## 🎯 Key Highlights & Performance

- **Model**: Random Forest Classifier ensemble (`scikit-learn`, `joblib`)
- **Dataset**: **36,711** labeled URLs & text samples (combining PhishTank phishing feeds and legitimate top domains)
- **Model Accuracy**: **97.14%**
- **Inference Latency**: `< 15 ms` per sample
- **Feature Engineering**: **17** lexical, structural, and Shannon entropy features (`app/features.py`)
- **Deployment**: 100% local execution with embedded SQLite3 scan history and role-based access control

---

## 🛠️ Tech Stack & Architecture

- **Backend**: FastAPI (`uvicorn` ASGI), Python 3.9+
- **Machine Learning**: `scikit-learn`, `pandas`, `numpy`, `joblib`
- **Frontend & UI**: Jinja2 HTML5 templates, Vanilla JavaScript, custom SOC dark-mode CSS
- **Database**: SQLite3 (user authentication, roles, and scan history)

### Repository Structure

```text
phishguardAI/
├── app/                # FastAPI routes, auth, SQLite DB, feature extraction, model loader
├── data/               # Labeled datasets (phishtank.csv, top_domains.csv)
├── model/              # Trained Random Forest artifact (model.joblib)
├── scripts/            # DB initialization, model training, and smoke tests
├── static/             # CSS and frontend assets
├── templates/          # Jinja2 SOC console, login, dashboard, and admin templates
├── technical_writeup.md
├── requirements.txt
└── README.md
```

---

## ⚡ Quickstart & Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com/MDXWAJID/phishguardAI.git
cd phishguardAI
```

### 2. Create & Activate Virtual Environment
```bash
python -m venv .venv
```

- **Windows (PowerShell / CMD)**:
  ```powershell
  .venv\Scripts\activate
  ```
- **Linux / macOS**:
  ```bash
  source .venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database & Train Model
```bash
# Initialize SQLite database and default demo accounts
python scripts/init_db.py

# Train the Random Forest classifier (outputs model/model.joblib)
python scripts/train_model.py
```
> **Note:** A pre-trained `model/model.joblib` is already included in the repository, so `train_model.py` is optional if you want to run the app immediately.

### 5. Launch the Application
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

Open your browser and visit: **`http://127.0.0.1:8000`**

---

## 🔑 Default Demo Credentials

| Role | Username | Password |
|---|---|---|
| **Admin** | `admin` | `AdminPass123!` |
| **Analyst** | `analyst` | `AnalystPass123!` |

---

## 🖥️ UI & Detection Workflow

1. **Intake Console**:
   - Select scan mode (`AUTO DETECT`, `URL SCAN`, `EMAIL BODY`).
   - Paste a suspicious URL or email body (validated up to `50,000` characters).
2. **Detection Verdict Panel**:
   - **Risk Hero Card**: `SAFE`, `SUSPICIOUS`, or `PHISHING` verdict badge.
   - **Threat Confidence Gauge**: Dynamic confidence meter (`0%`–`100%`).
   - **Supporting Threat Signals**: Highlights suspicious TLDs, IP-based hosts, entropy spikes, and credential/login keywords.
   - **Technical Metadata**: Inspectable 17-feature vector and raw JSON payload.

---

## 🧪 Verification & Smoke Test

With the server running on `http://127.0.0.1:8000`, run:
```bash
python scripts/smoke_test.py http://127.0.0.1:8000
```

---

## 📄 Academic & Author Info

- **Author**: Mohammed Wajid K — B.E. CSE (Cyber Security), RYMEC, Ballari
- **Project**: Academic Group Project (6 members) under coordinator **Dr. Puneeth GJ**
- **Documentation**: See [`technical_writeup.md`](technical_writeup.md), `PhishGuard_AI_Project_Report.docx`, and `PhishGuard_AI_Presentation.pptx` for full methodology and evaluation details.
