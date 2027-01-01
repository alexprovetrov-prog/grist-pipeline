#!/usr/bin/env python3
"""Локальный контроль сроков по CSV. Печатает JSON, ничего не отправляет."""
import argparse
import csv
import json
from datetime import date
from pathlib import Path

CLOSED = {"closed", "done", "cancelled", "закрыта", "закрыто", "выполнено", "отмена"}

def inspect(rows, today):
    seen = set()
    result, errors = [], []
    for n, row in enumerate(rows, 2):
        ident = (row.get("id") or "").strip()
        status = (row.get("status") or "").strip().lower()
        raw = (row.get("due") or "").strip()
        if not ident or ident in seen:
            errors.append(f"Строка {n}: пустой или повторный id")
            continue
        seen.add(ident)
        if not status:
            errors.append(f"Строка {n}: не указан status")
            continue
        if status in CLOSED:
            continue
        try:
            due = date.fromisoformat(raw)
        except ValueError:
            errors.append(f"Строка {n}: due должен быть датой YYYY-MM-DD")
            continue
        days = (due - today).days
        if days <= 0:
            result.append({"id": ident, "due": raw, "days_left": days,
                           "state": "overdue" if days < 0 else "today"})
    return {"due": sorted(result, key=lambda x: (x["days_left"], x["id"])), "errors": errors}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_file", type=Path)
    p.add_argument("--today", type=date.fromisoformat, default=date.today())
    a = p.parse_args()
    try:
        with a.csv_file.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not {"id", "status", "due"} <= set(reader.fieldnames or []):
                p.error("Нужны столбцы id,status,due")
            out = inspect(reader, a.today)
    except (OSError, UnicodeError, csv.Error) as e:
        p.error(str(e))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if out["errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
