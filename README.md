# Healthcare Denial Copilot

A portfolio-grade, synthetic-data copilot that turns a claim denial into a
plain-English explanation, an evidence checklist, prioritized next actions,
and a human-review decision — built by mckelvey-labs with AI assistance, combining Medicare
payer-operations experience with applied AI engineering.

> **Safety boundary:** All data is synthetic. This is an educational prototype,
> not payer policy, legal/medical advice, or a production billing system.
> Deterministic rules decide the category; language generation only explains
> the rule and the case fields. Unknown codes route to a human — the system
> never guesses. Medical-necessity and authorization cases always require
> human/clinician review.

## Why this design
- **Deterministic first:** CARC-style adjustment + reason code maps to a reviewed rule.
- **Grounded explanations:** member and provider explanations use only case fields + rule text.
- **Human-in-the-loop:** prior-auth, medical-necessity, timely-filing, bundling, and unknown cases require review.
- **Auditability:** every enqueue/decision is append-logged to JSONL.
- **Evaluation:** labeled synthetic cases measure rule coverage by category.
- **Money done right:** `Decimal`, not float.

## Run it
```bash
python app.py demo          # triage all synthetic cases + review queue + SQLite summary
python app.py intake        # CSV intake: valid cases in, malformed rows rejected with reasons
python app.py eob           # extract fields from synthetic EOB text, then analyze
python app.py appeal SYN-001  # draft reconsideration packet (human approval required)
python web.py               # zero-dependency web demo at http://localhost:8000  (/api/cases for JSON)
python app.py show SYN-001  # full JSON analysis for one case
python app.py eval          # accuracy by category on labeled synthetic cases
python -m unittest discover -v
```
No third-party dependencies. Python 3.10+.

## What it covers today
Prior authorization (CO-197), missing information (CO-16), duplicate (CO-18),
timely filing (CO-29), medical necessity (CO-50), bundling (CO-97),
modifier/coding (CO-4), deductible (PR-1), coinsurance (PR-2), copay (PR-3),
and safe unknown-code handling.

## Built so far
- **v0.1:** deterministic rules, explanations, review queue, JSONL audit, eval harness.
- **v0.2:** CSV intake with rejection reasons, synthetic EOB text extraction with confidence + human-verification flag, SQLite audit store.
- **v0.3:** grounded retrieval over a synthetic policy library with citations; appeal-packet drafts behind a human approval gate; zero-dependency web demo + JSON API; GitHub Actions CI.

## Roadmap
1. **v0.4 — LLM extraction:** replace/augment regex EOB extraction with an LLM, schema-validated, measured against the regex baseline on labeled cases.
2. **v0.5 — Embedding RAG:** replace keyword retrieval with embeddings; measure retrieval/citation accuracy against the keyword baseline.
3. **v1.0 — Production shape:** FastAPI backend, review-queue UI with approve/edit/reject, auth, observability, deployment, demo video.

## Portfolio story
Most AI demos start with a chatbot. This project starts where consequential
healthcare work actually lives: rules, evidence, deadlines, audit trails, and
human judgment — then adds AI only where it is grounded and evaluated.
