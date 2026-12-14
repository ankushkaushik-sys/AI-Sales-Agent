# Calendly AI Sales Agent – FDE Assignment

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Add your API key to `.env`. Never upload `.env`.

## Run
```powershell
streamlit run app.py
```

## Lead qualification and conversion-model demonstration

- Every new lead receives a transparent rule-based qualification score (0–100). This is a fit/intent score, **not** a conversion probability.
- No authorised historical lead/outcome data was supplied. The optional Logistic Regression pipeline therefore trains on generated synthetic data solely to demonstrate the ML workflow.
- To create the demo dataset, train and save the model, run:

```powershell
python scripts/train_model.py
```

This creates `data/synthetic_leads.csv`, `models/conversion_model.joblib` and `models/synthetic_model_metrics.json`. The app labels the model output as synthetic/demo-only. Do not use it for actual sales decisions or claim its metrics as real-world performance. Replace the synthetic dataset with authorised historical leads and verified conversion labels, then retrain and evaluate on a time-based holdout before production use.

## Test
```powershell
python -m unittest discover -s tests -v
```

## Generate report
```powershell
python scripts/daily_report.py
```

## GitHub and Streamlit Cloud
Upload project files to GitHub, excluding `.env`, databases and customer data. Deploy `app.py` on Streamlit Community Cloud and add API credentials as deployment secrets. SQLite on ephemeral hosting may not persist; use managed PostgreSQL for production.

The GitHub Actions daily report workflow is a scaffold. Add repository secrets for SMTP. It requires a shared persistent database to report on production records.

Use synthetic or authorized data. Do not enable external messaging without explicit consent and a verified opt-out mechanism.
