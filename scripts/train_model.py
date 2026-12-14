"""Train a reproducible demonstration classifier on SYNTHETIC data only.
Replace this dataset with authorised historical leads and verified outcomes before business use.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.utils import check_random_state

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic_leads.csv"
MODEL = ROOT / "models" / "conversion_model.joblib"
METRICS = ROOT / "models" / "synthetic_model_metrics.json"


def make_data(n=1200, seed=42):
    rng = check_random_state(seed)
    segments = np.array(["Individual", "Small business", "Sales team", "Enterprise", "Other"])
    segment = rng.choice(segments, n, p=[.18, .25, .30, .17, .10])
    sizes = np.array([rng.randint(1, 4) if s == "Individual" else
                      rng.randint(2, 15) if s == "Small business" else
                      rng.randint(5, 80) if s == "Sales team" else
                      rng.randint(50, 1500) if s == "Enterprise" else rng.randint(1, 30)
                      for s in segment])
    intents = rng.choice(["basic scheduling", "team routing and CRM integration",
                          "enterprise security and SSO", "pricing and implementation",
                          "meeting scheduling"], n, p=[.20, .24, .16, .20, .20])
    companies = np.where(np.isin(segment, ["Small business", "Sales team", "Enterprise"]), "Business", "Personal")
    # Synthetic label mechanism is deliberately documented and not representative of real buyers.
    logit = (-2.0 + 0.018 * np.minimum(sizes, 100) +
             0.75 * np.isin(segment, ["Sales team", "Enterprise"]) +
             0.55 * np.isin(intents, ["team routing and CRM integration", "pricing and implementation"]) +
             0.45 * (intents == "enterprise security and SSO") + rng.normal(0, 0.9, n))
    probability = 1 / (1 + np.exp(-logit))
    converted = rng.binomial(1, probability)
    return pd.DataFrame({"business_type": segment, "team_size": sizes,
                         "requirement": intents, "company": companies,
                         "converted": converted})


def main():
    df = make_data()
    DATA.parent.mkdir(parents=True, exist_ok=True); MODEL.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA, index=False)
    X = df[["business_type", "team_size", "requirement", "company"]]
    y = df["converted"]
    categorical = ["business_type", "requirement", "company"]
    numeric = ["team_size"]
    prep = ColumnTransformer([
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                           ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical),
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                           ("scale", StandardScaler())]), numeric),
    ])
    model = Pipeline([("prep", prep), ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))])
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.25, random_state=42, stratify=y)
    model.fit(X_train, y_train)
    pred = model.predict(X_test); prob = model.predict_proba(X_test)[:, 1]
    metrics = {"dataset": "synthetic_leads.csv", "rows": len(df), "test_rows": len(y_test),
               "accuracy": round(float(accuracy_score(y_test, pred)), 4),
               "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
               "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
               "f1": round(float(f1_score(y_test, pred, zero_division=0)), 4),
               "roc_auc": round(float(roc_auc_score(y_test, prob)), 4),
               "warning": "Illustrative metrics on synthetic data only; not evidence of real-world predictive performance."}
    joblib.dump(model, MODEL)
    METRICS.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2)); print(f"Saved model: {MODEL}")

if __name__ == "__main__": main()
