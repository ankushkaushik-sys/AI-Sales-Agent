# Known Limitations
- Re-verify Calendly features from official sources before the demo; prices are intentionally not hardcoded.
- Follow-ups are queued but outbound messages are not sent.
- Real demo booking is not integrated.
- Lead score and disposition are manually assigned; no predictive model is trained.
- SQLite is a prototype database; use managed PostgreSQL for production.
- Embeddings are cached in SQLite and searched in app memory; use a vector database for large corpora.
- GitHub Actions scheduled reports use runner-local storage; production needs shared persistent data.
- Add authentication, role-based access, encryption, retention policies, monitoring and audit logs before real customer data.
