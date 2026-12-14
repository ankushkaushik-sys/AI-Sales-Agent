# AI Evaluation Framework
| Dimension | Measurement |
|---|---|
| Product knowledge | Human-labelled grounded answer accuracy |
| Hallucination | Unsupported claims / audited claims |
| Conversation quality | Task completion and human review |
| Rule-based qualification | Score rationale reviewed against defined business rules |
| ML conversion prediction | Precision, recall, F1, PR-AUC, ROC-AUC and calibration on authorised chronological holdout |
| Objection handling | Resolved objection cases / total objection cases |
| Conversion | Verified conversions / leads |
| Reliability | Successful recoveries / injected failures |
| Performance | p50/p95 latency |
| Economics | Cost per interaction and verified conversion |
| Experience | Customer satisfaction rating |

**Data note:** no historical lead/outcome data was provided. Synthetic-model metrics are demonstration-only and cannot validate conversion prediction. Do not use synthetic predictions for operational decisions.

Mandatory tests: undecided customer, competitor comparison, unauthorized discount, returning customer, incomplete/contradictory information, model/API failure and opt-out.

Improvement loop: audit failures → label cause → update knowledge/prompt/rules → add regression test → rerun evaluation → compare results.
