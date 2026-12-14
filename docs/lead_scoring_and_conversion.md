# Lead Qualification and Conversion Prediction

## 1. Rule-based qualification (operational prototype)
Each captured lead receives a deterministic 0–100 score based on declared segment, team size, and explicit requirement/company signals. The UI shows the score band and its contributing reasons. Initial CRM disposition is set to `qualified` (70+), `nurture` (40–69), or `new` (below 40); a human can review and override it. This provides a transparent baseline while no labelled outcomes exist. It is a fit/intent heuristic, not a probability of purchase.

## 2. ML pipeline (demonstration only)
`scripts/train_model.py` creates a reproducible synthetic dataset and trains a scikit-learn Logistic Regression classifier with categorical one-hot encoding and scaled team size. It reports accuracy, precision, recall, F1 and ROC-AUC on a held-out random split. The saved pipeline is loaded by `src/lead_scoring.py` and displayed as an experimental estimate.

**Critical limitation:** the synthetic labels are generated from an illustrative rule with noise. The model learns patterns in that artificial process, not Calendly buyer behaviour. Its test metrics must not be represented as business performance, and its probability must not drive qualification, outreach, discounts or forecasts.

## 3. Production path
Collect authorised historical lead-level features and verified outcomes (converted/not converted), define a consistent conversion window, prevent post-outcome data leakage, split chronologically into train/validation/test periods, compare Logistic Regression with tree-based baselines, calibrate probabilities, inspect subgroup performance, and monitor drift. Use precision/recall, PR-AUC, ROC-AUC, calibration/Brier score and business lift at the chosen operating threshold. Obtain human review before automated actions.

## 4. Why Logistic Regression first
It is fast, inexpensive, interpretable and a useful baseline for binary classification. Random Forest and Gradient Boosting are sensible alternatives once enough representative labelled data exists. Model choice should be based on a time-based holdout and business costs of false positives/negatives, not synthetic demo metrics.
