import json
from collections import Counter, defaultdict
from pathlib import Path
from .engine import analyze_case
from .models import ClaimCase


def load_cases(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate(path):
    rows = load_cases(path)
    correct = 0
    by_category = defaultdict(lambda: [0, 0])
    failures = []
    for row in rows:
        expected = row.pop("expected_category")
        analysis = analyze_case(ClaimCase.from_dict(row))
        by_category[expected][1] += 1
        if analysis.category == expected:
            correct += 1
            by_category[expected][0] += 1
        else:
            failures.append({"case_id": row.get("case_id"), "expected": expected, "got": analysis.category})
    total = len(rows)
    return {
        "total": total, "correct": correct,
        "accuracy": round(correct / total, 4) if total else 0,
        "by_category": {k: {"correct": v[0], "total": v[1]} for k, v in sorted(by_category.items())},
        "failures": failures,
        "note": "Synthetic labeled cases only. Accuracy here measures rule coverage, not real-world payer outcomes.",
    }
