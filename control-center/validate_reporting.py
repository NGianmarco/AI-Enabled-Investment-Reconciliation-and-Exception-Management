"""Execute the read-only reporting query pack against generated synthetic CSVs.
Optional --database PATH creates a SQLite reporting copy for local inspection.
No live data sources, credentials, or proprietary tools required.
"""
import argparse,csv,sqlite3,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--database",type=Path);args=p.parse_args()
if args.database and args.database.exists():raise SystemExit("Refusing to overwrite existing database")
db=sqlite3.connect(str(args.database) if args.database else ":memory:")
tables=["projection_after","projection_before","reference_audit","daily_balancing","migration_controls","performance_periods","performance_daily","batch_log","reference_requests"]
for name in tables:
    with (HERE/"results"/(name+".csv")).open(encoding="utf-8",newline="") as f:
        r=csv.DictReader(f);keys=r.fieldnames;rows=list(r)
    db.execute(f'CREATE TABLE "{name}" ('+",".join('"'+k+'" TEXT' for k in keys)+")")
    db.executemany(f'INSERT INTO "{name}" VALUES ('+",".join("?" for _ in keys)+")",[[r[k] for k in keys] for r in rows])
db.commit()
db.execute("PRAGMA query_only=ON")
parts=re.split(r"^-- name: (\w+)\s*$",(HERE/"reporting_queries.sql").read_text(),flags=re.M)
queries=dict(zip(parts[1::2],parts[2::2]));results={}
for name,query in queries.items():
    rows=db.execute(query).fetchall();results[name]=rows
    print("PASS",name,len(rows),"rows")
assert dict((r[0],r[1]) for r in results["projection_status"])=={"MATCHED":9,"EXCEPTION":4,"BLOCKED":2}
assert sum(r[3] for r in results["client_impact"])==5
assert len(results["outstanding_investigation"])==6 and len(results["approval_audit"])==4
assert len(results["balance_exceptions"])==4 and len(results["performance_discrepancies"])==1 and len(results["migration_exceptions"])==2
assert round(sum(r[1] for r in results["payment_calendar"]),2)==86505.00
assert round(sum(r[2] for r in results["payment_calendar"]),2)==510000.00
print("PASS | SQL control totals and exception populations independently verified.")
db.close()
