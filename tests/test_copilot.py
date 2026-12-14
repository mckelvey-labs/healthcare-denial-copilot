import tempfile, unittest
from decimal import Decimal
from pathlib import Path
from denial_copilot.engine import analyze_case
from denial_copilot.eval import evaluate
from denial_copilot.models import ClaimCase
from denial_copilot.review import ReviewQueue

ROOT = Path(__file__).resolve().parents[1]

def case(**kw):
    base = dict(case_id="T1", member_alias="Member A", payer="Synthetic Plan", provider="Clinic",
                service_date="2026-11-04", procedure_code="72148", diagnosis_code="M54.50",
                billed_amount="1450.00", allowed_amount="0", paid_amount="0",
                patient_responsibility="0", adjustment_group="CO", reason_code="197")
    base.update(kw); return ClaimCase.from_dict(base)

class CopilotTests(unittest.TestCase):
    def test_prior_auth_with_auth_on_file_leads_with_reprocess(self):
        a = analyze_case(case(prior_auth_on_file=True, prior_auth_number="AUTH-1"))
        self.assertEqual(a.category, "PRIOR_AUTHORIZATION")
        self.assertIn("AUTH-1", a.next_actions[0])
        self.assertTrue(a.human_review_required)

    def test_unknown_code_never_guesses(self):
        a = analyze_case(case(reason_code="999"))
        self.assertEqual(a.category, "NEEDS_INVESTIGATION")
        self.assertLess(a.confidence, 0.5)
        self.assertTrue(a.human_review_required)

    def test_deductible_is_not_an_appeal(self):
        a = analyze_case(case(adjustment_group="PR", reason_code="1", patient_responsibility="120"))
        self.assertEqual(a.appealability, "not_an_appeal")
        self.assertEqual(a.amount_at_risk, Decimal("120.00"))

    def test_money_uses_decimal(self):
        a = analyze_case(case(billed_amount="100.10", paid_amount="0.20"))
        self.assertEqual(a.amount_at_risk, Decimal("99.90"))

    def test_eval_all_synthetic_cases(self):
        result = evaluate(ROOT / "data" / "synthetic_cases.json")
        self.assertEqual(result["total"], 12)
        self.assertEqual(result["accuracy"], 1.0)

    def test_review_queue_audit_log(self):
        with tempfile.TemporaryDirectory() as td:
            q = ReviewQueue(Path(td) / "audit.jsonl")
            q.enqueue(analyze_case(case()))
            q.decide("T1", "approve", "william", "verified auth")
            self.assertEqual(q.pending(), [])
            self.assertIn("approve", (Path(td) / "audit.jsonl").read_text())

if __name__ == "__main__":
    unittest.main()

from denial_copilot.intake import extract_eob_text, load_csv
from denial_copilot.policy import grounded_explanation, retrieve
from denial_copilot.appeal import build_appeal_draft
from denial_copilot.store import AuditStore

class V02Tests(unittest.TestCase):
    def test_csv_intake_rejects_bad_row(self):
        good, rejected = load_csv(ROOT / "data" / "sample_intake.csv")
        self.assertEqual(len(good), 2); self.assertEqual(len(rejected), 1)
        self.assertTrue(rejected[0]["errors"])
    def test_eob_extraction(self):
        r = extract_eob_text((ROOT / "data" / "sample_eob.txt").read_text())
        self.assertEqual(r["case"].carc, "CO-197")
        self.assertEqual(r["case"].prior_auth_number, "AUTH-SYN-123")
    def test_grounded_explanation_cites_policy(self):
        a = analyze_case(case(prior_auth_on_file=True, prior_auth_number="AUTH-1"))
        g = grounded_explanation(a)
        self.assertIn("POL-AUTH-01", g["citations"])
    def test_appeal_draft_has_human_gate(self):
        c = case(); d = build_appeal_draft(c, analyze_case(c))
        self.assertEqual(d["status"], "draft_requires_human_approval")
        self.assertIn("HUMAN REVIEW REQUIRED", d["draft"])
    def test_patient_responsibility_no_appeal_draft(self):
        c = case(adjustment_group="PR", reason_code="1", patient_responsibility="120")
        self.assertEqual(build_appeal_draft(c, analyze_case(c))["status"], "not_an_appeal")
    def test_sqlite_store_summary(self):
        with tempfile.TemporaryDirectory() as td:
            s = AuditStore(Path(td) / "x.db"); s.save_analysis(analyze_case(case()))
            s.record_decision("T1", "approve", "william")
            self.assertEqual(s.summary()["total_cases"], 1)
            self.assertEqual(s.summary()["decisions_recorded"], 1)
