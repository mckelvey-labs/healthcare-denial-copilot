"""Deterministic denial rules.

IMPORTANT: These are educational, synthetic rules for a portfolio project.
They are not payer policy, legal advice, or a substitute for the actual
remittance, provider contract, plan documents, and human review.
"""

RULES = {
    ("CO", "197"): dict(
        category="PRIOR_AUTHORIZATION",
        root_cause="Service denied for absent or invalid prior authorization.",
        evidence=["Authorization record / auth number", "Referral or order", "Clinical notes supporting urgency/necessity", "Proof auth was obtained before service, if applicable"],
        actions=["Verify whether an authorization exists under a different number, provider, or date range", "If auth exists, submit corrected claim / reconsideration with auth evidence", "If no auth exists, check retro-authorization and appeal rights in plan/provider documents", "Do not bill the member until contractual responsibility is verified"],
        appealability="medium", confidence=0.92, review=True,
        review_reason="Authorization disputes depend on plan and contract terms; a human must verify dates, provider, and service scope.",
    ),
    ("CO", "16"): dict(
        category="MISSING_INFORMATION",
        root_cause="Claim lacks information or has a submission/billing error (see remark codes).",
        evidence=["Remark code detail from remittance", "Corrected claim fields", "Supporting documentation named in the remark"],
        actions=["Identify the exact missing/invalid field from the remark code", "Submit a corrected claim rather than an appeal when the error is clerical", "Track timely-filing deadline for the corrected claim"],
        appealability="high", confidence=0.90, review=False,
        review_reason="Clerical correction path; human spot-check before submission.",
    ),
    ("CO", "18"): dict(
        category="DUPLICATE_CLAIM",
        root_cause="Claim denied as an exact or possible duplicate of a previously processed claim.",
        evidence=["Original claim number and payment/remittance", "Comparison of dates, codes, units, and provider"],
        actions=["Confirm whether the original claim paid, denied, or is pending", "If truly duplicate, close the duplicate and work the original", "If services were distinct, submit records proving distinct encounters/units"],
        appealability="medium", confidence=0.93, review=False,
        review_reason="Verify distinct-service evidence before disputing.",
    ),
    ("CO", "29"): dict(
        category="TIMELY_FILING",
        root_cause="Claim denied because the filing/appeal time limit expired.",
        evidence=["Proof of timely submission (clearinghouse acceptance, portal confirmation)", "Payer timely-filing rule from contract/plan", "Evidence of payer or clearinghouse error, if any"],
        actions=["Search for proof of original timely submission", "If proof exists, request reconsideration with that evidence", "If no proof exists, review contract write-off rules; do not shift to member without verification"],
        appealability="low", confidence=0.91, review=True,
        review_reason="Timely-filing exceptions are contract-specific and deadline-sensitive.",
    ),
    ("CO", "50"): dict(
        category="MEDICAL_NECESSITY",
        root_cause="Payer determined the service was not medically necessary under its policy.",
        evidence=["Clinical notes", "Relevant medical policy / coverage criteria", "Diagnosis and procedure code linkage", "Physician statement addressing the criteria"],
        actions=["Compare documentation against the cited coverage criteria, point by point", "Ask the treating clinician to address gaps in their own words", "Prepare an appeal packet only with clinician review", "Check peer-to-peer and external-review rights and deadlines"],
        appealability="medium", confidence=0.86, review=True,
        review_reason="Medical-necessity appeals require clinician judgment; AI must not invent clinical facts.",
    ),
    ("CO", "97"): dict(
        category="BUNDLED_SERVICE",
        root_cause="Service denied as bundled into / incidental to another paid service.",
        evidence=["Operative/procedure note", "Coding guidance for the code pair", "Modifier justification, if a distinct service is claimed"],
        actions=["Verify whether the service was truly distinct and separately identifiable", "If distinct, submit corrected claim/appeal with note and appropriate modifier", "If bundled correctly, adjust per contract and close"],
        appealability="medium", confidence=0.88, review=True,
        review_reason="Bundling/modifier decisions require coding review.",
    ),
    ("CO", "4"): dict(
        category="CODING_MODIFIER",
        root_cause="Procedure code is inconsistent with the modifier used, or a required modifier is missing.",
        evidence=["Procedure note", "Correct modifier rationale", "Coding reference for the procedure"],
        actions=["Have coding review the note and modifier", "Submit corrected claim with the supported modifier", "Educate the billing team to prevent repeat denials"],
        appealability="high", confidence=0.89, review=False,
        review_reason="Coding spot-check before corrected claim.",
    ),
    ("PR", "1"): dict(
        category="PATIENT_DEDUCTIBLE",
        root_cause="Amount applied to the member's deductible; this is patient responsibility, not a provider denial to appeal.",
        evidence=["Benefit verification showing deductible status", "EOB showing deductible application"],
        actions=["Verify deductible was applied correctly and in the right order", "Explain the deductible to the member in plain English", "Offer payment-plan / financial-assistance information where applicable"],
        appealability="not_an_appeal", confidence=0.94, review=False,
        review_reason="Verify benefits before collecting from the member.",
    ),
    ("PR", "2"): dict(
        category="PATIENT_COINSURANCE",
        root_cause="Amount is member coinsurance under the plan; verify the percentage and allowed amount.",
        evidence=["Benefit verification showing coinsurance rate", "EOB with allowed amount and coinsurance math"],
        actions=["Recalculate coinsurance from the allowed amount", "Explain the math to the member", "Correct and rebill only if the payer math or benefit is wrong"],
        appealability="not_an_appeal", confidence=0.94, review=False,
        review_reason="Verify math before collecting from the member.",
    ),
    ("PR", "3"): dict(
        category="PATIENT_COPAY",
        root_cause="Amount is a member copayment under the plan.",
        evidence=["Benefit verification showing copay", "EOB showing copay application"],
        actions=["Verify copay amount for the service/setting", "Explain to the member and collect per policy"],
        appealability="not_an_appeal", confidence=0.93, review=False,
        review_reason="Verify benefit before collecting.",
    ),
}

UNKNOWN = dict(
    category="NEEDS_INVESTIGATION",
    root_cause="Reason code is not in the copilot's rule library; the remittance and plan documents must be reviewed.",
    evidence=["Full remittance/EOB", "Remark code definitions", "Plan/provider contract terms"],
    actions=["Route to a human biller/advocate for investigation", "Add a reviewed rule to the library only after the outcome is known"],
    appealability="medium", confidence=0.40, review=True,
    review_reason="Unknown reason code: never guess. Human investigation required.",
)
