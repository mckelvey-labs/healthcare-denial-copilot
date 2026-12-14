"""SQLite audit store: durable, queryable, append-only decisions."""
import json, sqlite3
from datetime import datetime, timezone
from pathlib import Path

class AuditStore:
    def __init__(self,path="copilot.db"):
        self.path=str(path)
        with sqlite3.connect(self.path) as c:
            c.execute("CREATE TABLE IF NOT EXISTS analyses(case_id TEXT PRIMARY KEY, category TEXT, amount_at_risk TEXT, human_review INTEGER, payload TEXT, created_at TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS decisions(id INTEGER PRIMARY KEY AUTOINCREMENT, case_id TEXT, decision TEXT, reviewer TEXT, note TEXT, created_at TEXT)")
    def save_analysis(self,analysis):
        with sqlite3.connect(self.path) as c:
            c.execute("INSERT OR REPLACE INTO analyses VALUES (?,?,?,?,?,?)",
                (analysis.case_id,analysis.category,str(analysis.amount_at_risk),int(analysis.human_review_required),
                 json.dumps(analysis.to_dict()),datetime.now(timezone.utc).isoformat()))
    def record_decision(self,case_id,decision,reviewer,note=""):
        if decision not in {"approve","edit","reject"}: raise ValueError(decision)
        with sqlite3.connect(self.path) as c:
            c.execute("INSERT INTO decisions(case_id,decision,reviewer,note,created_at) VALUES (?,?,?,?,?)",
                (case_id,decision,reviewer,note,datetime.now(timezone.utc).isoformat()))
    def summary(self):
        with sqlite3.connect(self.path) as c:
            total=c.execute("SELECT COUNT(*) FROM analyses").fetchone()[0]
            review=c.execute("SELECT COUNT(*) FROM analyses WHERE human_review=1").fetchone()[0]
            decisions=c.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
            by_cat=dict(c.execute("SELECT category,COUNT(*) FROM analyses GROUP BY category").fetchall())
        return {"total_cases":total,"human_review_required":review,"decisions_recorded":decisions,"by_category":by_cat}
