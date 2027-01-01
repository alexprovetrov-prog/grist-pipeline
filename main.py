"""Validate a local sales pipeline and export a Grist-ready CSV."""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path

STAGES = {"lead": 10, "qualified": 30, "proposal": 60, "won": 100, "lost": 0}
FIELDS = ["DealId", "Company", "Stage", "Value", "Probability", "WeightedValue"]

def rows(data):
    if not isinstance(data, list):
        raise ValueError("Input must be an array")
    seen = set()
    out = []
    for item in data:
        key = str(item.get("id", "")).strip()
        company = str(item.get("company", "")).strip()
        stage = item.get("stage", "lead")
        value = Decimal(str(item.get("value", 0)))
        if not key or key in seen or not company or stage not in STAGES:
            raise ValueError("Invalid or duplicate deal: " + key)
        if not value.is_finite() or value < 0:
            raise ValueError("Invalid value: " + key)
        seen.add(key)
        probability = STAGES[stage]
        out.append(dict(zip(FIELDS, [key, company, stage, str(value), probability,
                                     str((value * probability / 100).quantize(Decimal(".01")))])))
    return out

def export(data, dest):
    result = rows(data)
    with open(dest, "x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(result)
    return sum((Decimal(r["WeightedValue"]) for r in result), Decimal(0))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    try:
        total = export(json.loads(a.input.read_text(encoding="utf-8")), a.output)
        print("Weighted scenario total:", total)
    except (ValueError, ArithmeticError, OSError, TypeError, AttributeError) as exc:
        p.error(str(exc))
if __name__ == "__main__":
    main()
