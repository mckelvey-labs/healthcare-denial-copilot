"""Appeal packet DRAFT builder. Human approval gate is mandatory."""
from .policy import grounded_explanation

def build_appeal_draft(case,analysis):
    if analysis.appealability=="not_an_appeal":
        return {"status":"not_an_appeal","draft":"","checklist":analysis.evidence_needed,
                "warning":"Patient-responsibility case: verify benefits/math; do not draft a provider appeal."}
    grounded=grounded_explanation(analysis)
    draft=(f"DRAFT - HUMAN REVIEW REQUIRED BEFORE SENDING\n\n"
           f"Re: Request for reconsideration - Case {case.case_id}\n"
           f"Service: {case.procedure_code} on {case.service_date}; adjustment {case.carc}; amount in question ${analysis.amount_at_risk}.\n\n"
           f"Basis: {grounded['explanation']}\n"
           f"Citations: {', '.join(grounded['citations']) or 'none retrieved'}\n\n"
           f"Evidence enclosed/to be enclosed:\n" + "\n".join(f"- [ ] {e}" for e in analysis.evidence_needed) +
           "\n\n[Reviewer: verify every fact against the remittance, contract, and clinical record. Remove this banner only after approval.]")
    return {"status":"draft_requires_human_approval","draft":draft,"checklist":analysis.evidence_needed,
            "citations":grounded["citations"]}
