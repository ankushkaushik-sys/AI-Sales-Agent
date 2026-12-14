"""Explainable rule-based qualification plus an explicitly demo-only ML model."""
from pathlib import Path
import joblib
import pandas as pd
from src.config import ROOT

MODEL_PATH = ROOT / "models" / "conversion_model.joblib"


def score_lead(*, business_type="Other", team_size=1, requirement="", company=""):
    """Return a transparent 0-100 fit/intent score; this is not a conversion probability."""
    score = 10
    reasons = ["Base score: 10"]
    size = max(1, int(team_size or 1))
    if size >= 50:
        score += 25; reasons.append("+25: team size 50+")
    elif size >= 10:
        score += 20; reasons.append("+20: team size 10–49")
    elif size >= 3:
        score += 12; reasons.append("+12: team size 3–9")
    else:
        reasons.append("+0: individual/small team")

    segment = (business_type or "").lower()
    if "enterprise" in segment:
        score += 20; reasons.append("+20: enterprise segment")
    elif "sales team" in segment or "business" in segment:
        score += 15; reasons.append("+15: business/sales segment")

    text = f"{requirement or ''} {company or ''}".lower()
    signals = {
        "routing": ("routing", "round robin", "lead assignment"),
        "team collaboration": ("team", "collaboration", "shared", "collective"),
        "integrations": ("integration", "crm", "salesforce", "hubspot", "api"),
        "enterprise needs": ("sso", "scim", "audit", "security", "compliance", "admin"),
        "purchase intent": ("pricing", "buy", "purchase", "implement", "subscribe", "rollout"),
    }
    matched = []
    for label, terms in signals.items():
        if any(term in text for term in terms):
            score += 10; matched.append(label)
    if matched:
        reasons.append("+" + str(10 * len(matched)) + ": detected " + ", ".join(matched))
    else:
        reasons.append("+0: no explicit solution/purchase signals detected")
    score = min(100, score)
    band = "high" if score >= 70 else "medium" if score >= 40 else "low"
    return {"score": score, "band": band, "reasons": reasons,
            "label": "Rule-based qualification score (not conversion probability)"}


def load_demo_model():
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


def demo_conversion_prediction(*, business_type="Other", team_size=1, requirement="", company=""):
    """Illustrative prediction from synthetic training data; never use for real decisions."""
    model = load_demo_model()
    if model is None:
        return None
    frame = pd.DataFrame([{
        "business_type": business_type or "Other",
        "team_size": max(1, int(team_size or 1)),
        "requirement": requirement or "",
        "company": company or "",
    }])
    probability = float(model.predict_proba(frame)[0][1])
    return {"probability": probability, "class": "higher-likelihood" if probability >= 0.5 else "lower-likelihood",
            "warning": "DEMO ONLY: model trained on synthetic records. This is not a validated business conversion probability."}
