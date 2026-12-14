import json
from datetime import datetime, timezone
from pathlib import Path


class ReviewQueue:
    """Human-in-the-loop queue with an append-only audit log (JSONL)."""

    def __init__(self, audit_path="audit_log.jsonl"):
        self.audit_path = Path(audit_path)
        self.items = {}

    def enqueue(self, analysis):
        self.items[analysis.case_id] = {"analysis": analysis.to_dict(), "status": "pending"}
        self._log(analysis.case_id, "enqueued", analysis.category)
        return self.items[analysis.case_id]

    def decide(self, case_id, decision, reviewer, note=""):
        if decision not in {"approve", "edit", "reject"}:
            raise ValueError("decision must be approve, edit, or reject")
        if case_id not in self.items:
            raise KeyError(f"unknown case {case_id}")
        self.items[case_id]["status"] = decision
        self.items[case_id]["reviewer"] = reviewer
        self.items[case_id]["note"] = note
        self._log(case_id, decision, note, reviewer)
        return self.items[case_id]

    def pending(self):
        return [v for v in self.items.values() if v["status"] == "pending"]

    def _log(self, case_id, event, detail="", reviewer="system"):
        row = {"ts": datetime.now(timezone.utc).isoformat(), "case_id": case_id,
               "event": event, "detail": detail, "reviewer": reviewer}
        with self.audit_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
