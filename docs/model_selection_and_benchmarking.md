# Model Selection and Benchmarking

- Conversational reasoning: configurable OpenAI chat model, default `gpt-4o-mini`; selected for a practical cost/latency baseline for sales dialogue.
- Embeddings: configurable `text-embedding-3-small`; supports semantic retrieval across product knowledge, FAQs and objections.
- Retrieval: cosine similarity with keyword fallback when embedding service is unavailable.
- Lead qualification: transparent deterministic 0–100 heuristic for the current prototype; it is not a conversion probability.
- Conversion ML: scikit-learn Logistic Regression pipeline is included as a workflow demonstration trained on synthetic data only. It is not validated for real Calendly prospects. No real-world ML benchmark is claimed.

Compare alternatives using the same authorised labelled test set. For chat, measure grounded answer accuracy, task completion, p50/p95 latency, token usage, API cost and failure rate. For conversion models, use chronological holdouts, precision, recall, F1, PR-AUC, ROC-AUC, calibration and business lift. Record actual results; do not report synthetic metrics as business performance.
