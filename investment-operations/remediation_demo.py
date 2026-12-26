"""Non-production SQL remediation example: impact analysis, approval gate, audit, replay safety."""
import csv
import sqlite3
from pathlib import Path

HERE=Path(__file__).resolve().parent
def main():
    db=sqlite3.connect(":memory:")
    db.row_factory=sqlite3.Row
    db.executescript("""
    CREATE TABLE portfolio_events(event_id TEXT PRIMARY KEY, account TEXT NOT NULL, event_date TEXT,
        source_code TEXT, mapped_type TEXT, currency TEXT, amount_cents INTEGER);
    CREATE TABLE approved_change(change_id TEXT PRIMARY KEY,event_id TEXT UNIQUE, account TEXT, source_code TEXT,
        old_mapping TEXT,new_mapping TEXT,effective_from TEXT, evidence TEXT, approved_by TEXT, approval_status TEXT);
    CREATE TABLE remediation_audit(change_id TEXT,event_id TEXT,account TEXT,old_mapping TEXT,new_mapping TEXT,
        evidence TEXT,approved_by TEXT,PRIMARY KEY(change_id,event_id));
    INSERT INTO portfolio_events VALUES
        ('EVT-7002','DEMO-402','2026-08-15','PRIN_PAYDOWN','Interest','USD',1000000),
        ('EVT-7004','DEMO-405','2026-08-15','PRIN_PAYDOWN','Interest','USD',500000),
        ('EVT-7005','DEMO-406','2026-06-30','PRIN_PAYDOWN','Interest','USD',250000),
        ('EVT-7006','DEMO-407','2026-08-15','PRIN_PAYDOWN','Principal Paydown','USD',300000);
    INSERT INTO approved_change VALUES
        ('CHANGE-001','EVT-7002','DEMO-402','PRIN_PAYDOWN','Interest','Principal Paydown','2026-07-01','Verified synthetic source event, matching entitlement and effective date','DEMO-REVIEWER','APPROVED'),
        ('CHANGE-002','EVT-7004','DEMO-405','PRIN_PAYDOWN','Interest','Principal Paydown','2026-07-01','Synthetic investigation pending',NULL,'PENDING'),
        ('CHANGE-003','EVT-7005','DEMO-406','PRIN_PAYDOWN','Interest','Principal Paydown','2026-07-01','Historical date outside mapping period','DEMO-REVIEWER','APPROVED');
    """)
    impact=[dict(x) for x in db.execute("""SELECT account,currency,COUNT(*) AS affected_events,
        SUM(ABS(amount_cents)) AS gross_cash_cents
        FROM portfolio_events WHERE source_code='PRIN_PAYDOWN' AND mapped_type='Interest'
        GROUP BY account,currency ORDER BY account,currency""")]
    assert len(impact)==3
    sql=(HERE/"sql/controlled_remediation.sql").read_text()
    db.executescript(sql)
    after=[dict(x) for x in db.execute("SELECT event_id,account,mapped_type FROM portfolio_events ORDER BY event_id")]
    assert [x["mapped_type"] for x in after]==["Principal Paydown","Interest","Interest","Principal Paydown"]
    audit=[dict(x) for x in db.execute("SELECT * FROM remediation_audit ORDER BY change_id")]
    assert len(audit)==1 and audit[0]["change_id"]=="CHANGE-001"
    db.executescript(sql)
    assert audit==[dict(x) for x in db.execute("SELECT * FROM remediation_audit ORDER BY change_id")]
    assert after==[dict(x) for x in db.execute("SELECT event_id,account,mapped_type FROM portfolio_events ORDER BY event_id")]
    out=HERE/"results";out.mkdir(exist_ok=True)
    for name,rows in [("remediation_impact.csv",impact),("remediation_audit.csv",audit),("remediation_after.csv",after)]:
        with (out/name).open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print("PASS | Identified 3 impacted synthetic accounts using SQL, grouped by native currency")
    print("PASS | Applied only the approved, evidence-backed, in-period correction")
    print("PASS | Pending, out-of-period and already-correct events remained unchanged")
    print("PASS | One before/after audit record retained; rerun made no additional change")
    print("Demo only: all SQL executed against an in-memory database; no ledger or source file modified.")
if __name__=="__main__": main()
