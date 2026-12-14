#!/usr/bin/env python3
"""CLI: demo | eval | show SYN-001 | intake | eob | appeal SYN-001"""
import json, sys
from pathlib import Path
from denial_copilot.appeal import build_appeal_draft
from denial_copilot.engine import analyze_case
from denial_copilot.eval import evaluate, load_cases
from denial_copilot.intake import extract_eob_text, load_csv
from denial_copilot.models import ClaimCase
from denial_copilot.policy import grounded_explanation
from denial_copilot.review import ReviewQueue
from denial_copilot.store import AuditStore

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "synthetic_cases.json"

def cases():
    out = []
    for row in load_cases(DATA):
        row = dict(row); row.pop("expected_category", None)
        out.append(ClaimCase.from_dict(row))
    return out

def main(argv):
    cmd = argv[1] if len(argv) > 1 else "demo"
    if cmd == "eval":
        print(json.dumps(evaluate(DATA), indent=2)); return 0
    if cmd == "intake":
        good, rejected = load_csv(ROOT / "data" / "sample_intake.csv")
        for c in good:
            a = analyze_case(c); print(c.case_id, a.category, a.amount_at_risk)
        print("Rejected (never reach the rules engine):", json.dumps(rejected, indent=2)); return 0
    if cmd == "eob":
        result = extract_eob_text((ROOT / "data" / "sample_eob.txt").read_text())
        print("Extraction confidence:", result["extraction_confidence"], "| human verification:", result["needs_human_verification"])
        if result["case"]:
            a = analyze_case(result["case"]); print(json.dumps(a.to_dict(), indent=2))
            print("\nGrounded:", grounded_explanation(a))
        return 0
    if cmd in {"show", "appeal"} and len(argv) > 2:
        for c in cases():
            if c.case_id == argv[2]:
                a = analyze_case(c)
                print(json.dumps(build_appeal_draft(c, a) if cmd == "appeal" else a.to_dict(), indent=2)); return 0
        print(f"No synthetic case {argv[2]}"); return 1
    queue = ReviewQueue(ROOT / "audit_log.jsonl")
    store = AuditStore(ROOT / "copilot.db")
    for c in cases():
        a = analyze_case(c); store.save_analysis(a)
        if a.human_review_required: queue.enqueue(a)
        print(f"{a.case_id}  {a.category:<22} ${a.amount_at_risk:>8}  appealability={a.appealability:<13} review={'REQUIRED' if a.human_review_required else 'spot-check'}")
    print(f"\n{len(queue.pending())} cases routed to human review.")
    print("SQLite summary:", store.summary())
    print("\nExample plain-English explanation:\n" + analyze_case(cases()[0]).plain_english)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
