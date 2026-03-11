# Phishing Email Detector 🎣

ML-powered phishing email classifier using Random Forest + TF-IDF. Analyzes email subject, body, and sender to determine if an email is a phishing attempt, with confidence scoring and HTML report generation.

---

## Features

- **Random Forest classifier** trained on text + heuristic features
- **TF-IDF vectorization** with bigram support (5000 features)
- **17 heuristic features** — URL count, urgency keywords, caps ratio, sender domain mismatch, and more
- **Risk levels** — Critical / High / Medium / Low
- **HTML report generation** — styled analysis reports per email
- **Interactive CLI mode** — analyze emails one by one in the terminal
- **No external API required** — fully offline after training

---

## Installation

```bash
git clone https://github.com/Toshi-hub834/phishing-detector.git
cd phishing-detector
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

---

## Usage

### Step 1 — Train the model
```bash
python3 train.py
```

### Step 2 — Analyze an email
```bash
python3 detector.py analyze \
  --subject "URGENT: Your account has been suspended" \
  --sender "security@paypa1.com" \
  --body "Click here to verify your account immediately or it will be deleted."
```

### Step 3 — Generate HTML report
```bash
python3 detector.py analyze \
  --subject "Claim your prize now" \
  --body "You have won $1,000,000. Click http://bit.ly/claim to collect." \
  --report reports/analysis.html
```

### Interactive mode
```bash
python3 detector.py interactive
```

---

## Example Output

```
============================================================
  VERDICT      : PHISHING
  RISK LEVEL   : CRITICAL
  CONFIDENCE   : 94.2%
  PHISHING     : 94.2%
  LEGITIMATE   : 5.8%

  HEURISTIC FLAGS:
    - Keyword Count: 4
    - Has Urgent Subject: 1
    - Url Count: 2
    - Has Shortened Url: 1
    - Exclamation Count: 3
    - Sender Has Numbers: 1
============================================================
```

---

## Project Structure

```
phishing-detector/
├── detector.py         # Main CLI entry point
├── train.py            # Model training script
├── requirements.txt
├── README.md
├── model/              # Saved model files (generated after training)
│   ├── phishing_model.pkl
│   └── vectorizer.pkl
└── modules/
    ├── preprocessor.py # Email cleaning & normalization
    ├── features.py     # Heuristic feature extraction
    ├── model.py        # ML model (RandomForest + TF-IDF)
    └── report.py       # HTML report generation
```

---

## How It Works

1. **Preprocessing** — cleans email text, replaces URLs/IPs/emails with tokens
2. **TF-IDF vectorization** — converts text to numerical features (unigrams + bigrams)
3. **Heuristic features** — 17 hand-crafted features (urgency keywords, URL patterns, sender analysis)
4. **Random Forest** — combines both feature sets, outputs prediction + probability
5. **Report** — generates a styled HTML report with all flags and scores

---

## Author

**George Skhirtladze** — IT Specialist & Security Analyst  
[LinkedIn](https://www.linkedin.com/in/george-skhirtladze-04b726272) | [Portfolio](https://toshi-hub834.github.io)