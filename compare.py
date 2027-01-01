"""Compare two local Grist pipeline snapshots. No network access."""
import argparse
import json
from decimal import Decimal
from pathlib import Path
from main import rows

def compare(before, after):
    old = {r["DealId"]: r for r in rows(before)}
    new = {r["DealId"]: r for r in rows(after)}
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = []
    for key in sorted(old.keys() & new.keys()):
        if old[key] != new[key]:
            changed.append({"id": key, "before": old[key], "after": new[key]})
    def total(records):
        return sum((Decimal(r["WeightedValue"]) for r in records.values()), Decimal(0))
    return {"added": added, "removed": removed, "changed": changed,
            "weighted_delta": str((total(new) - total(old)).quantize(Decimal(".01")))}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    a = p.parse_args()
    try:
        read = lambda path: json.loads(path.read_text(encoding="utf-8"))
        print(json.dumps(compare(read(a.before), read(a.after)), ensure_ascii=False, indent=2))
    except (ValueError, ArithmeticError, OSError, TypeError, AttributeError) as exc:
        p.error(str(exc))

if __name__ == "__main__":
    main()
