# System Architecture

```mermaid
flowchart TD
 U[Customer] --> UI[Streamlit]
 UI --> CRM[SQLite CRM and Conversation History]
 UI --> AG[Conversational Agent]
 AG --> LLM[OpenAI Responses API]
 AG --> RAG[Semantic Retrieval]
 RAG --> EMB[OpenAI Embeddings]
 RAG --> KB[Product, FAQ and Objection JSON]
 CRM --> FU[Consent-aware Follow-up Queue]
 CRM --> BI[Analytics and Management Reports]
 BI --> SMTP[Optional SMTP Delivery]
 EVAL[Evaluation Harness] --> RAG
```

SQLite stores leads, messages, follow-ups, events, embedding cache and model telemetry. Embeddings use cosine similarity with lexical fallback. GitHub Actions provides a scheduled-report scaffold. Production requires managed persistence, authentication, audit controls and approved communication integrations.
