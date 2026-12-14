# Build notes — what each layer teaches

1. **Rules before AI.** The category decision is deterministic and testable.
   An LLM explaining a rule can be checked; an LLM inventing a category cannot.
2. **Intake is a safety boundary.** Malformed rows are rejected with reasons
   and never reach the decision engine. One bad row must not crash a batch.
3. **Extraction needs confidence.** EOB text extraction reports what it found
   and flags low-confidence results for human verification instead of
   silently trusting parsed fields.
4. **Grounding = retrieve, then cite.** Explanations quote a retrieved
   synthetic policy passage with its ID. No retrieved passage, no explanation.
5. **Drafts are not decisions.** Appeal packets are watermarked drafts with an
   evidence checklist; a human must approve before anything is sent.
6. **Audit everything.** JSONL log + SQLite store record analyses and human
   decisions, so every outcome can be traced and reviewed later.
7. **Baselines before fancy.** Regex extraction and keyword retrieval are
   transparent baselines. LLM extraction and embedding RAG must *beat* them
   on labeled evals to earn their place — that is the AI engineering skill.
8. **Synthetic data only.** No real member, patient, or employer data, ever,
   in this repo. That boundary is part of the portfolio story.
