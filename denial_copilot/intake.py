"""Intake layer: CSV rows and synthetic EOB text -> validated ClaimCase.

Why separate intake from rules? Real systems fail at the edges: malformed
money, missing codes, whitespace, NaN. Intake rejects/flags bad records
without crashing the batch, and never lets unvalidated data reach decisions.
"""
import csv, re
from pathlib import Path
from .models import ClaimCase

REQUIRED = ["case_id","procedure_code","adjustment_group","reason_code","billed_amount"]

def validate_row(row):
    errors=[]
    for f in REQUIRED:
        if not str(row.get(f,"")).strip():
            errors.append(f"missing {f}")
    amt=str(row.get("billed_amount","")).replace("$","").replace(",","").strip()
    try:
        v=float(amt)
        if v!=v or v in (float("inf"),float("-inf")):
            errors.append("billed_amount is not finite")
    except ValueError:
        if amt: errors.append("billed_amount is not numeric")
    if str(row.get("adjustment_group","")).strip().upper() not in {"CO","PR","OA","PI",""}:
        errors.append("unknown adjustment_group")
    return errors

def load_csv(path):
    """Return (cases, rejected). Rejected rows carry row number + errors."""
    cases, rejected=[],[]
    with Path(path).open(newline="",encoding="utf-8") as f:
        for i,row in enumerate(csv.DictReader(f),start=2):
            row={k:(v.strip() if isinstance(v,str) else v) for k,v in row.items()}
            if row.get("remark_codes"):
                row["remark_codes"]=[x.strip() for x in row["remark_codes"].split(";") if x.strip()]
            for b in ("prior_auth_on_file","documentation_attached"):
                if b in row: row[b]=str(row[b]).lower() in {"true","yes","1","y"}
            errors=validate_row(row)
            if errors: rejected.append({"row":i,"case_id":row.get("case_id",""),"errors":errors})
            else: cases.append(ClaimCase.from_dict(row))
    return cases,rejected

# --- Synthetic EOB / denial-letter text extraction -------------------------
# Regex extraction is the deterministic baseline. An LLM extractor later must
# beat this on a labeled eval set and pass the same schema validation.
PATTERNS={
 "case_id":r"Case(?: ID)?:\s*(\S+)",
 "procedure_code":r"Procedure(?: Code)?:\s*([A-Z0-9]{5})",
 "diagnosis_code":r"Diagnosis(?: Code)?:\s*([A-Z0-9.]+)",
 "service_date":r"Date of Service:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})",
 "billed_amount":r"Billed:\s*\$?([0-9,]+\.[0-9]{2})",
 "paid_amount":r"Paid:\s*\$?([0-9,]+\.[0-9]{2})",
 "patient_responsibility":r"Patient Responsibility:\s*\$?([0-9,]+\.[0-9]{2})",
 "prior_auth_number":r"Authorization(?: Number)?:\s*(\S+)",
}
CARC_RE=re.compile(r"\b(CO|PR|OA|PI)[- ]([0-9]{1,3})\b")

def extract_eob_text(text):
    fields,found={},[]
    for name,pat in PATTERNS.items():
        m=re.search(pat,text,re.I)
        if m: fields[name]=m.group(1).replace(",",""); found.append(name)
    m=CARC_RE.search(text)
    if m:
        fields["adjustment_group"],fields["reason_code"]=m.group(1),m.group(2); found+=["adjustment_group","reason_code"]
    fields.setdefault("member_alias","Member A"); fields.setdefault("payer","Synthetic Payer")
    fields.setdefault("provider","Synthetic Provider")
    fields["prior_auth_on_file"]=bool(fields.get("prior_auth_number"))
    errors=validate_row(fields)
    confidence=round(len(found)/10,2)
    case=None if errors else ClaimCase.from_dict(fields)
    return {"case":case,"fields":fields,"errors":errors,"extraction_confidence":confidence,
            "needs_human_verification": bool(errors) or confidence<0.8}
