"""Reconcile the project's two original synthetic CSVs, then verify the published snapshot.

Uses only the Python standard library and SQLite. No credentials, network or packages.
Run from any directory: python scripts/validate_snapshot.py
"""
import csv
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 8, 15)

def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def cents(value):
    return int(Decimal(value or "0") * 100)

def check(condition, name):
    if not condition:
        raise AssertionError(name)
    print(f"PASS  {name}")

def load_source(db, table):
    rows = read_csv(ROOT / f"{table}.csv")
    db.execute(f"""CREATE TABLE {table} (
      source_row INTEGER PRIMARY KEY, transaction_id TEXT NOT NULL,
      account TEXT, cusip TEXT, security_name TEXT, asset_type TEXT,
      transaction_type TEXT, currency TEXT, pay_date TEXT,
      quantity_face INTEGER, cash_cents INTEGER
    )""")
    db.executemany(f"INSERT INTO {table} VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
      (i, r["transaction_id"], r["account"], r["cusip"], r["security_name"],
       r["asset_type"], r["transaction_type"], r["currency"], r["pay_date"],
       int(Decimal(r["quantity_face"])), cents(r["cash_amount"]))
      for i,r in enumerate(rows,1)
    ])
    return rows

def main():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    internal = load_source(db, "internal_books")
    custodian = load_source(db, "custodian_records")
    results = read_csv(ROOT / "data/reconciliation_results.csv")
    queue = read_csv(ROOT / "data/exception_queue.csv")
    recomputed = [dict(r) for r in db.execute((ROOT / "sql/reconcile.sql").read_text())]
    actual = {r["transaction_id"]: r for r in recomputed}
    expected = {r["transaction_id"]: r for r in results}
    check(len(internal)==1000 and len(custodian)==1005, "Original input totals: 1,000 internal / 1,005 custodian rows")
    check(len(actual)==len(expected)==len(results)==1010 and actual.keys()==expected.keys(), "Union of unique transaction IDs covers all 1,010 result records")
    check(all(actual[k]["internal_count"]==int(v["internal_count"]) and actual[k]["custodian_count"]==int(v["custodian_count"]) for k,v in expected.items()), "Source multiplicities match every result row")
    check(all(actual[k]["exception_category"]==v["exception_category"] for k,v in expected.items()), "Independent SQL classification agrees for all 1,010 rows")
    check(all(actual[k]["cash_variance_cents"]==cents(v["cash_variance"]) and actual[k]["quantity_variance"]==int(Decimal(v["quantity_variance"])) for k,v in expected.items()), "Cash and quantity variances agree for all 1,010 rows")
    matched = Counter(r["exception_category"] for r in recomputed)
    breaks = {k:v for k,v in expected.items() if v["exception_category"]!="Matched"}
    check(matched["Matched"]==940 and len(breaks)==70, "940 matched + 70 exceptions = 1,010 records")
    queue_ids={r["Transaction ID"] for r in queue}
    check(len(queue)==len(queue_ids)==70 and queue_ids==breaks.keys(), "Exactly one queue record for each exception")
    check(all(r["Exception Category"]==breaks[r["Transaction ID"]]["exception_category"] and r["Priority"]==breaks[r["Transaction ID"]]["severity"] and r["Currency"]==breaks[r["Transaction ID"]]["currency"] and cents(r["Cash Variance"])==cents(breaks[r["Transaction ID"]]["cash_variance"]) for r in queue), "Queue categories, recorded severity, currencies and cash reconcile to result detail")
    check(all((AS_OF-date.fromisoformat(r["Detected Date"])).days==int(r["Age (Days)"]) for r in queue), "Aging reconciles to the historical snapshot date")
    open_items=[r for r in queue if r["Status"]!="Resolved"]
    gross=defaultdict(int)
    for r in open_items:
        gross[r["Currency"]]+=abs(cents(r["Cash Variance"]))
    check(dict(gross)=={"USD":162734614,"EUR":625082,"GBP":7491684}, "Gross cash variances reconcile independently for USD, EUR, GBP")
    check(len(open_items)==70 and sum(int(r["Age (Days)"])>3 for r in open_items)==30 and sum(r["Priority"] in ("P1","P2") for r in open_items)==3 and sum(not r["Owner"] for r in open_items)==70, "Open, aged, high-priority and unassigned control KPIs reconcile")
    print("\nControl snapshot")
    print(f"Match rate: {matched['Matched']/len(results):.2%}")
    for cat,n in sorted(matched.items(),key=lambda kv:(-kv[1],kv[0])):
        print(f"  {cat:<29} {n:>4}")
    print("Gross cash variance by currency (not FX-converted):")
    for k in ("USD","EUR","GBP"):
        print(f"  {k}: {Decimal(gross[k])/100:,.2f}")
    print("\nAll snapshot controls passed.")

if __name__=="__main__":
    main()
