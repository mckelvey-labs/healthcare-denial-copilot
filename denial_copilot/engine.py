from decimal import Decimal
from .models import ClaimCase, DenialAnalysis
from .rules import RULES, UNKNOWN


def analyze_case(case: ClaimCase) -> DenialAnalysis:
    trace = [f"Parsed adjustment {case.carc} with remarks {case.remark_codes or '[]'}"]
    rule = RULES.get((case.adjustment_group, case.reason_code))
    if rule is None:
        rule = UNKNOWN
        trace.append("No matching deterministic rule -> NEEDS_INVESTIGATION (no guessing)")
    else:
        trace.append(f"Matched rule {case.carc} -> {rule['category']}")

    confidence = rule["confidence"]
    actions = list(rule["actions"])
    evidence = list(rule["evidence"])
    review = rule["review"]
    reasons = [rule["review_reason"]]

    # Context checks that change the work queue, not the category.
    if case.carc == "CO-197" and case.prior_auth_on_file:
        trace.append("Context: prior_auth_on_file=True contradicts denial -> likely payer/auth mismatch")
        actions.insert(0, f"Lead with the authorization on file ({case.prior_auth_number or 'number to confirm'}) and ask the payer to reprocess")
        confidence = min(0.97, confidence + 0.04)
    if case.carc == "CO-18" and case.duplicate_of:
        trace.append(f"Context: duplicate_of={case.duplicate_of}")
        actions.insert(0, f"Pull original claim {case.duplicate_of} first and work that claim's outcome")
    if case.timely_filing_days > 0:
        trace.append(f"Context: timely_filing_days={case.timely_filing_days}")
    if not case.documentation_attached and rule["category"] in {"MEDICAL_NECESSITY", "PRIOR_AUTHORIZATION", "BUNDLED_SERVICE"}:
        trace.append("Context: no documentation attached yet")
        actions.append("Gather documentation before contacting the payer; do not appeal on assertions alone")
    if case.paid_amount > 0 and case.patient_responsibility == 0:
        trace.append("Context: paid_amount > 0 and no patient responsibility -> confirm this is not a partial-payment adjustment")

    amount_at_risk = max(case.billed_amount - case.paid_amount, Decimal("0.00"))
    if case.adjustment_group == "PR":
        amount_at_risk = case.patient_responsibility

    plain = (
        f"{case.member_alias}, your claim for {case.procedure_code} on {case.service_date} "
        f"was processed by {case.payer} with code {case.carc}. In plain English: {rule['root_cause']} "
        f"The amount in question is ${amount_at_risk}. "
        + ("This is normally handled between the provider and the payer first; do not pay a disputed provider-denial amount until responsibility is verified."
           if case.adjustment_group == "CO" else
           "This amount was assigned to you under your plan benefits, so the first step is verifying the benefit math is correct.")
    )
    provider = (
        f"Case {case.case_id}: {case.carc} / remarks {', '.join(case.remark_codes) or 'none'}; "
        f"billed ${case.billed_amount}, allowed ${case.allowed_amount}, paid ${case.paid_amount}, "
        f"patient responsibility ${case.patient_responsibility}. Category: {rule['category']}. "
        f"Root cause: {rule['root_cause']} Appealability: {rule['appealability']}. "
        f"Human review: {'required' if review else 'spot-check'}."
    )

    return DenialAnalysis(
        case_id=case.case_id, category=rule["category"], root_cause=rule["root_cause"],
        plain_english=plain, provider_explanation=provider,
        evidence_needed=evidence, next_actions=actions,
        appealability=rule["appealability"], confidence=round(confidence, 2),
        human_review_required=review, review_reason=" ".join(reasons),
        rule_trace=trace, amount_at_risk=amount_at_risk,
    )
