from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation


def money(value) -> Decimal:
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return Decimal("0.00")


@dataclass
class ClaimCase:
    case_id: str
    member_alias: str
    payer: str
    provider: str
    service_date: str
    procedure_code: str
    diagnosis_code: str
    billed_amount: Decimal
    allowed_amount: Decimal
    paid_amount: Decimal
    patient_responsibility: Decimal
    adjustment_group: str  # CO, PR, OA, PI
    reason_code: str       # e.g. 197, 16, 50
    remark_codes: list = field(default_factory=list)
    prior_auth_on_file: bool = False
    prior_auth_number: str = ""
    timely_filing_days: int = 0
    duplicate_of: str = ""
    documentation_attached: bool = False
    notes: str = ""

    @classmethod
    def from_dict(cls, d):
        return cls(
            case_id=str(d.get("case_id", "")).strip(),
            member_alias=str(d.get("member_alias", "Member A")).strip(),
            payer=str(d.get("payer", "Synthetic Payer")).strip(),
            provider=str(d.get("provider", "Synthetic Provider")).strip(),
            service_date=str(d.get("service_date", "")).strip(),
            procedure_code=str(d.get("procedure_code", "")).strip(),
            diagnosis_code=str(d.get("diagnosis_code", "")).strip(),
            billed_amount=money(d.get("billed_amount", 0)),
            allowed_amount=money(d.get("allowed_amount", 0)),
            paid_amount=money(d.get("paid_amount", 0)),
            patient_responsibility=money(d.get("patient_responsibility", 0)),
            adjustment_group=str(d.get("adjustment_group", "")).strip().upper(),
            reason_code=str(d.get("reason_code", "")).strip(),
            remark_codes=[str(x).strip().upper() for x in d.get("remark_codes", [])],
            prior_auth_on_file=bool(d.get("prior_auth_on_file", False)),
            prior_auth_number=str(d.get("prior_auth_number", "")).strip(),
            timely_filing_days=int(d.get("timely_filing_days", 0) or 0),
            duplicate_of=str(d.get("duplicate_of", "")).strip(),
            documentation_attached=bool(d.get("documentation_attached", False)),
            notes=str(d.get("notes", "")).strip(),
        )

    @property
    def carc(self):
        return f"{self.adjustment_group}-{self.reason_code}" if self.adjustment_group else self.reason_code


@dataclass
class DenialAnalysis:
    case_id: str
    category: str
    root_cause: str
    plain_english: str
    provider_explanation: str
    evidence_needed: list
    next_actions: list
    appealability: str  # high / medium / low / not_an_appeal
    confidence: float
    human_review_required: bool
    review_reason: str
    rule_trace: list
    amount_at_risk: Decimal

    def to_dict(self):
        d = self.__dict__.copy()
        d["amount_at_risk"] = str(self.amount_at_risk)
        return d
