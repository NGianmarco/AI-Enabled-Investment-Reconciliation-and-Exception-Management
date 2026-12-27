"""Reproduce the synthetic portfolio operations center (Python 3, standard library).
Read-only fixture inputs; all corrections are simulated in memory. Output is deterministic.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date,timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import csv, hashlib, json, sqlite3
D=Decimal
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def money(x): return D(x).quantize(D(".01"),rounding=ROUND_HALF_UP)
def number(x): return D(str(x))
def value(x): return str(money(x))
def dateval(x): return date.fromisoformat(x)
def csvout(path,rows):
    if not rows: raise ValueError(f"Empty dataset {path}")
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def verify_manifest(f,rows):
    manifest=f["manifest"]
    if manifest["expected_as_of"]!=f["as_of"] or len(rows)!=manifest["expected_notice_rows"] or sha(rows)!=manifest["expected_notice_sha256"]:
        raise ValueError("Intake rejected: manifest as-of, count or checksum mismatch")
    return rows
def retry_intake(fetch,attempt_limit=2):
    """Retry only a transient retrieval error, never a validation or ledger mutation."""
    for i in range(attempt_limit):
        try: return fetch(),i+1
        except TimeoutError:
            if i+1==attempt_limit: raise
    raise RuntimeError("No retrieval attempts")
def projection(e,s):
    units=number(e["units"]);kind=e["kind"]
    if kind=="Coupon":
        return money(units*number(s["rate"])/s["frequency"]), f'{units:,.0f} × {number(s["rate"])*100:.2f}% ÷ {s["frequency"]}'
    if kind=="MBS interest":
        return money(units*number(s["begin_factor"])*number(s["rate"])/s["frequency"]), f'{units:,.0f} × {s["begin_factor"]} × {number(s["rate"])*100:.2f}% ÷ {s["frequency"]}'
    if kind=="Principal paydown":
        return money(units*(number(s["begin_factor"])-number(s["end_factor"]))),f'{units:,.0f} × ({s["begin_factor"]} − {s["end_factor"]})'
    if kind=="Dividend": return money(units*number(s["dividend"])),f'{units:,.0f} shares × ${s["dividend"]}'
    if kind=="Maturity principal":
        if s["maturity_date"]!=s["pay_date"]: raise ValueError("Maturity date mismatch")
        return money(units),f'{units:,.0f} face × 100% redemption'
    raise ValueError(kind)
def compare(f,master,aliases):
    events={e["event"]:e for e in f["entitlements"]};feeds=defaultdict(list)
    for x in f["custodian_feed"]: feeds[x["event"]].append(x)
    assert len(events)==len(f["entitlements"])
    out=[]
    for eid in sorted(set(events)|set(feeds)):
        e=events.get(eid); fs=feeds[eid]; x=fs[0] if len(fs)==1 else None
        if e:
            s=master[e["security"]]; amt, formula=projection(e,s);pay=s["pay_date"]; account=e["account"]; sec=e["security"];kind=e["kind"];desc=s["description"]
            assert f["as_of"]<=pay<=f["projection_end"]
        else:
            amt=None;formula="No internal entitlement";pay=x["pay_date"];account=x["account"];sec=aliases.get(x["external_id"],"Unmapped");kind=f["transaction_codes"].get(x["code"],"Unmapped");desc=master.get(sec,{}).get("description","Unmapped")
        actual=number(x["amount"]) if x else None
        diff=None
        if not e: status,reason="EXCEPTION","Custodian-only notice"
        elif len(fs)>1: status,reason="BLOCKED","Duplicate custodian notice"
        elif not fs: status,reason="EXCEPTION","Missing custodian notice"
        elif not aliases.get(x["external_id"]): status,reason="BLOCKED","Unmapped security identifier"
        elif aliases[x["external_id"]]!=sec or x["account"]!=account: status,reason="BLOCKED","Account/security identity mismatch"
        elif f["transaction_codes"].get(x["code"])!=kind: status,reason="BLOCKED","Transaction code mismatch"
        elif x["pay_date"]!=pay: status,reason="EXCEPTION","Payment date mismatch"
        else:
            diff=actual-amt;status,reason=("MATCHED","Matched entitlement") if abs(diff)<=D(".01") else ("EXCEPTION","Projected cash variance")
        out.append(dict(event=eid,account=account,security=sec,description=desc,kind=kind,pay_date=pay,custodian_pay_date=x["pay_date"] if x else "",projected=value(amt) if amt is not None else "",custodian=value(actual) if actual is not None else "",variance=value(diff) if diff is not None else "",notice_count=len(fs),external_id=x["external_id"] if x else "",source_code=x["code"] if x else "",status=status,reason=reason,formula=formula))
    return out
def changes(f,master,aliases,audit):
    evidence={n["notice"]:n for n in f["reference_notices"]};done={a["request"] for a in audit}
    for r in f["change_requests"]:
        n=evidence.get(r["notice"]);s=master[r["security"]]
        if r["request"] in done: continue
        if not r["approved"] or not r["reviewer"]: continue
        if not n or (n["security"],n["field"],n["value"])!=(r["security"],r["field"],r["after"]) or n["effective_date"]>f["as_of"]: continue
        if r["field"]=="alias":
            if aliases.get(r["after"])!=r["before"]: continue
            aliases[r["after"]]=r["security"]
        else:
            if s.get(r["field"])!=r["before"]: continue
            if r["field"]=="end_factor" and not D("0")<=number(r["after"])<=number(s["begin_factor"]):continue
            s[r["field"]]=r["after"]
        audit.append(dict(request=r["request"],security=r["security"],field=r["field"],before=r["before"],after=r["after"],effective_date=n["effective_date"],evidence=n["notice"],source=n["source"],reviewer=r["reviewer"],impacted_accounts=len({e["account"] for e in f["entitlements"] if e["security"]==r["security"]}),disposition="APPROVED / SIMULATED"))
def balance(f,master):
    rows=[]
    for x in f["daily_balances"]:
        s=master[x["security"]]; cash=number(x["opening_cash"])+number(x["cash_activity"]);units=number(x["opening_units"])+number(x["unit_activity"])
        mv=money(units*number(s["price"])/s["price_basis"]) if s["price"] is not None else None
        for control,exp,obs,unit in [("Closing cash",cash,x["custodian_close_cash"],"USD"),("Closing position",units,x["custodian_close_units"],"units"),("Market value",mv,x["custodian_market_value"],"USD")]:
            delta=money(number(obs)-exp) if exp is not None and obs is not None else None
            rows.append(dict(account=x["account"],security=x["security"],control=control,expected=value(exp) if exp is not None else "",observed=value(obs) if obs is not None else "",variance=value(delta) if delta is not None else "",unit=unit,status="BLOCKED" if delta is None else ("MATCHED" if delta==0 else "EXCEPTION")))
    return rows
def migration(f,master,aliases):
    rows=[]
    for x in f["onboarding_rows"]:
        sec=aliases.get(x["external_id"]);s=master.get(sec);mv=money(number(x["units"])*number(s["price"])/s["price_basis"]) if s and s["price"] else None
        diff=mv-number(x["legacy_market_value"]) if mv is not None else None
        rows.append(dict(account=x["legacy_account"],external_id=x["external_id"],security=sec or "Unmapped",units=x["units"],legacy_market_value=x["legacy_market_value"],target_market_value=value(mv) if mv is not None else "",variance=value(diff) if diff is not None else "",status="BLOCKED" if diff is None else ("MATCHED" if diff==0 else "EXCEPTION")))
    return rows
def performance(f):
    # Synthetic weekday series; external contributions at beginning of period.
    # All valuations rounded to cents, then independent return calculated.
    start=date(2025,12,29);end=dateval(f["as_of"]);day=start;opening=D("1000000");rows=[];idx=0
    while day<=end:
        if day.weekday()<5:
            flow=D("50000") if day in (date(2026,1,5),date(2026,8,3)) else D(0)
            rate=D(["0.0011","-0.0007","0.0020","-0.0013","0.0004"][idx%5])
            close=money((opening+flow)*(1+rate));ret=close/(opening+flow)-1
            rows.append(dict(date=str(day),opening=value(opening),external_flow=value(flow),closing=value(close),daily_return=str(ret)))
            opening=close;idx+=1
        day+=timedelta(days=1)
    periods=[]
    for label,pred in [("Daily",lambda r:r["date"]==str(end)),("MTD",lambda r:r["date"][:7]==str(end)[:7]),("YTD",lambda r:r["date"][:4]==str(end)[:4]),("ITD",lambda r:True)]:
        selected=[r for r in rows if pred(r)];linked=D(1)
        for r in selected: linked*=1+number(r["daily_return"])
        ret=(linked-1)*100
        # Inject only the MTD feed defect (percent, not decimal return).
        reported=ret+(D("0.50") if label=="MTD" else D(0))
        actual=ret.quantize(D(".0001"));reported=reported.quantize(D(".0001"))
        periods.append(dict(period=label,start=selected[0]["date"],end=selected[-1]["date"],observations=len(selected),expected_pct=str(actual),reported_pct=str(reported),variance_bp=str((reported-actual)*100),status="MATCHED" if abs(reported-actual)<=D(".01") else "EXCEPTION"))
    return rows,periods
GUIDANCE={
 "Projected cash variance":("Compare original face or shares, coupon/dividend terms, factor and entitlement dates. Inspect notice and independently validate terms.","Review authorized reference data or missing entitlement; record received cash only under approved policy. Reproject and compare; never edit a rate solely to force a match."),
 "Duplicate custodian notice":("Check source file lineage, event identifiers, replay history and whether amounts represent a legitimate split.","Quarantine the duplicate group until source evidence establishes the valid event. Do not sum duplicated notices."),
 "Missing custodian notice":("Check notice delivery schedule, batch completeness, account entitlement and pay-date timing.","Contact the custodian if notice is due; retain the projection as unreconciled. Never substitute zero."),
 "Custodian-only notice":("Check security/account identifier, corporate action history and entitlement position.","Confirm entitlement before creating a missing internal event; escalate unmatched notice."),
 "Transaction code mismatch":("Verify source transaction code, approved mapping, event type and principal versus income classification.","Require effective-dated mapping approval, assess other impacted accounts, replay validated records."),
 "Unmapped security identifier":("Compare custodian identifier with independent instrument identity, currency, issue and maturity terms.","Stage cross-reference only with approved identity evidence."),
 "Account/security identity mismatch":("Verify cross-reference and account ownership using independent sources.","Quarantine and correct mapping only with approved scope."),
 "Payment date mismatch":("Compare effective-dated issuer notice, entitlement and payment date with both systems.","Approve verified calendar update; rerun impacted projections."),
 "Matched entitlement":("Verify correct pay-date, account, identity and event classification before settlement.","Continue to actual receipt reconciliation; match does not represent posted cash.")
}
def main():
    f=json.loads((HERE/"fixtures.json").read_text());m={r["security"]:deepcopy(r) for r in f["security_master"]};a=deepcopy(f["aliases"]);input_hash=sha(f)
    # A deterministic transient-fetch test: no network, no side effects, same source hash.
    attempts=[]
    def simulated_fetch():
        attempts.append(1)
        if len(attempts)==1: raise TimeoutError("Simulated transient feed timeout")
        return deepcopy(f["custodian_feed"])
    received,retrieval_attempts=retry_intake(simulated_fetch)
    assert retrieval_attempts==2 and verify_manifest(f,received)==f["custodian_feed"]
    tampered=deepcopy(received);tampered[0]["amount"]="1"
    try: verify_manifest(f,tampered)
    except ValueError: pass
    else: raise AssertionError("Checksum failed to reject altered source")
    before=compare(f,m,a);original=deepcopy(m);audit=[];changes(f,m,a,audit);after=compare(f,m,a);replay=len(audit);changes(f,m,a,audit);assert len(audit)==replay==4
    assert f["security_master"]==list(original.values()) and sha(f)==input_hash
    assert m["SEC-D01"]["dividend"]=="0.40" and a["EXT-X"]=="SEC-X01"
    b={r["event"]:r for r in before};z={r["event"]:r for r in after}
    resolved=[r["event"] for r in after if r["status"]=="MATCHED" and b[r["event"]]["status"]!="MATCHED"]
    assert set(resolved)=={"EV-001","EV-002","EV-004","EV-012","EV-014"}
    assert Counter(r["status"] for r in before)=={"MATCHED":4,"EXCEPTION":8,"BLOCKED":3}
    assert Counter(r["status"] for r in after)=={"MATCHED":9,"EXCEPTION":4,"BLOCKED":2}
    assert z["EV-001"]["projected"]=="22500.00" and b["EV-001"]["projected"]=="20000.00"
    assert z["EV-004"]["projected"]=="10000.00" and b["EV-004"]["projected"]=="5000.00"
    assert z["EV-006"]["status"]=="EXCEPTION" and z["EV-006"]["variance"]=="500.00"
    assert z["EV-010"]["status"]=="BLOCKED" and z["EV-010"]["custodian"]==""
    assert z["EV-013"]["status"]=="MATCHED" # income projection does not require a market price
    bal=balance(f,m);mig=migration(f,m,a);series,periods=performance(f)
    assert Counter(r["status"] for r in bal)=={"MATCHED":8,"EXCEPTION":3,"BLOCKED":1}
    assert Counter(r["status"] for r in mig)=={"MATCHED":3,"EXCEPTION":1,"BLOCKED":1}
    assert Counter(r["status"] for r in periods)=={"MATCHED":3,"EXCEPTION":1} and next(r for r in periods if r["period"]=="MTD")["variance_bp"]=="50.0000"
    expected_count=f["manifest"]["expected_notice_rows"];actual_count=len(f["custodian_feed"])
    assert expected_count==actual_count==15
    log=[{"stage":"01 Intake","outcome":"PASS","detail":f"{actual_count}/{expected_count} source rows; manifest count and checksum verified; simulated transient retrieval recovered in two attempts; SHA-256 {sha(f['custodian_feed'])[:16]}…"},
         {"stage":"02 Pre-balance","outcome":"REVIEW","detail":f"{len(before)} union events; preserve missing and duplicate notices."},
         {"stage":"03 Reference maintenance","outcome":"PASS","detail":f"{len(audit)} approved and independently evidenced simulated updates; one pending held."},
         {"stage":"04 Reprojection","outcome":"REVIEW","detail":f"{len(resolved)} events now match; unresolved exceptions retained."},
         {"stage":"05 Position / cash / valuation","outcome":"REVIEW","detail":"12 checks; missing price blocks valuation, not coupon entitlement."},
         {"stage":"06 Performance / onboarding","outcome":"REVIEW","detail":"Four return periods and five migration rows; discrepancies retained."},
         {"stage":"07 Regression / replay","outcome":"PASS","detail":"All expected fault outcomes verified; second correction pass makes no additional updates."}]
    requests=[dict(r,disposition="Applied in simulation" if r["request"] in {a["request"] for a in audit} else "Held — pending approval") for r in f["change_requests"]]
    for r in after:
        r["baseline_status"]=b[r["event"]]["status"];r["baseline_projected"]=b[r["event"]]["projected"];r["baseline_reason"]=b[r["event"]]["reason"]
        r["investigation"],r["recommended_action"]=GUIDANCE[r["reason"]]
    # SQLite impact query is independent of UI; includes both baseline and updated event results.
    out=HERE/"results";out.mkdir(exist_ok=True)
    datasets={"projection_before":before,"projection_after":after,"reference_audit":audit,"daily_balancing":bal,"migration_controls":mig,"performance_daily":series,"performance_periods":periods,"batch_log":log,"reference_requests":requests}
    for name,rows in datasets.items():csvout(out/(name+".csv"),rows)
    db=sqlite3.connect(":memory:")
    for name,rows in datasets.items():
        columns=list(rows[0]);db.execute("CREATE TABLE "+name+" ("+",".join('"'+k+'" TEXT' for k in columns)+")");db.executemany("INSERT INTO "+name+" VALUES ("+",".join("?" for _ in columns)+")",[[r[k] for k in columns] for r in rows])
    cols=["security","affected_accounts","affected_events","resolved_events"]
    impact=[dict(zip(cols,r)) for r in db.execute("""SELECT security,COUNT(DISTINCT account),COUNT(*),SUM(CASE WHEN status='MATCHED' THEN 1 ELSE 0 END) FROM projection_after WHERE baseline_status!='MATCHED' GROUP BY security ORDER BY security""")]
    assert sum(r["resolved_events"] for r in impact)==5
    csvout(out/"client_impact.csv",impact)
    domain_path=ROOT/"investment-operations/results/control_results.csv"
    with domain_path.open(newline="",encoding="utf-8") as fp: domain=list(csv.DictReader(fp))
    report={"as_of":f["as_of"],"end":f["projection_end"],"currency":f["currency"],"batch_id":f["manifest"]["batch_id"],"fingerprint":input_hash,"before":before,"after":after,"audit":audit,"requests":requests,"balances":bal,"migration":mig,"performance":periods,"daily":series,"batch":log,"impact":impact,"accounting":domain,"resolved":resolved,"notice_rows":actual_count}
    (out/"dashboard_data.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Synthetic portfolio operations center |",f["as_of"])
    print("Baseline",dict(Counter(r["status"] for r in before)),"After",dict(Counter(r["status"] for r in after)))
    print("Resolved events",", ".join(resolved),"| Approved reference updates",len(audit),"| Additional replay updates",len(audit)-replay)
    print("Balancing",dict(Counter(r["status"] for r in bal)),"Onboarding",dict(Counter(r["status"] for r in mig)),"Performance",dict(Counter(r["status"] for r in periods)))
    print("PASS | All regression expectations, source immutability, control outcomes and replay verified.")
if __name__=="__main__":main()
