"""Deterministic synthetic portfolio accounting and data-quality controls.

Run: python investment-operations/run_controls.py
No third-party packages, system credentials or production data.
All monetary calculations use Decimal and explicit rounding.
"""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import csv
import json
import sqlite3

HERE = Path(__file__).resolve().parent
CENT = Decimal("0.01")
D = Decimal
def money(v): return D(v).quantize(CENT, rounding=ROUND_HALF_UP)
def num(v): return D(str(v))
def bp(v): return (D(v)*10000).quantize(D("0.01"), rounding=ROUND_HALF_UP)
def pct(v): return (D(v)*100).quantize(D("0.0001"), rounding=ROUND_HALF_UP)
def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
def annual_fee(assets, tiers):
    remaining = num(assets)
    lower = D(0)
    fee = D(0)
    for t in tiers:
        upper = num(t["upper"]) if t["upper"] is not None else None
        band = remaining if upper is None else min(remaining,upper-lower)
        if band < 0:
            raise ValueError("Invalid fee tiers")
        fee += band * num(t["annual_rate"])
        remaining -= band
        if remaining == 0: break
        if upper is None: raise ValueError("Unbounded tier did not cover assets")
        lower = upper
    if remaining != 0: raise ValueError("Fee schedule does not cover assets")
    return fee
def twr(start, pre_flow, flow, end):
    start,pre_flow,flow,end = map(num,(start,pre_flow,flow,end))
    post_flow = pre_flow+flow
    if start<=0 or post_flow<=0: raise ValueError("Return denominator is non-positive")
    return (pre_flow/start)*(end/post_flow)-1
def main():
    cases=json.loads((HERE/"scenarios.json").read_text())
    rows=[]
    def check(id,domain,account,control,expected,observed,unit,action,tolerance=0,blocked=False):
        if blocked:
            status="BLOCKED"; delta=""
        else:
            expected=num(expected); observed=num(observed); variance=observed-expected
            status="PASS" if abs(variance)<=num(tolerance) else "EXCEPTION"
            delta=str(variance)
        rows.append(dict(control_id=id,domain=domain,account=account,control=control,expected=str(expected),observed=str(observed),variance_observed_minus_expected=delta,unit=unit,status=status,operational_action=action))
    f=cases["fixed_income"]
    x=f["coupon"]; accrued=money(num(x["face"])*num(x["annual_coupon_rate"])*num(x["accrual_days"])/num(x["day_count_basis"])); coupon=money(num(x["face"])*num(x["annual_coupon_rate"])/num(x["payments_per_year"]))
    assert accrued==coupon==D("22500.00")
    check("FI-01","Fixed income",x["account"],"Coupon cash vs projection",coupon,x["custodian_cash"],"USD","Verify position entitlement, coupon and pay-date terms; record received cash only under approved procedure; retain unexplained shortfall for investigation.")
    x=f["mbs"]; original=num(x["original_face"]); current=money(original*num(x["end_factor"])); previous=money(original*num(x["begin_factor"])); expected_principal=previous-current
    assert current==D("960000") and expected_principal==D("10000")
    check("FI-02","Fixed income",x["account"],"MBS principal distribution",expected_principal,x["custodian_principal"],"USD","Reconcile factor dates, original face, principal allocation and actual custodian paydown; validate position and tax-lot adjustments.")
    for key,id in [("discount","FI-03"),("premium","FI-04")]:
        x=f[key]; book=num(x["begin_book_value"]); cash_coupon=money(num(x["face"])*num(x["annual_coupon_rate"])/num(x["payments_per_year"])); interest_income=money(book*num(x["periodic_effective_yield"])); adjustment=interest_income-cash_coupon
        assert adjustment==(D("2540.00") if key=="discount" else D("-1640.00"))
        check(id,"Fixed income",x["account"],"Effective-interest book adjustment ("+key+")",adjustment,x["system_book_adjustment"],"USD","Validate acquisition book value, yield, coupon, day-count and accounting policy; reconcile carrying value and accrued-income postings before approval.")
    x=f["maturity"]; book_after=num(x["pre_final_book_value"])+num(x["final_accretion"]); assert book_after==num(x["face"])
    check("FI-05","Fixed income",x["account"],"Bond maturity principal receipt",num(x["face"]),x["custodian_principal"],"USD","Confirm maturity event, principal entitlement, final book accretion and separate tax-lot basis.")
    check("FI-06","Fixed income",x["account"],"Position after full maturity",D(0),x["system_position_after"],"face USD","Investigate unclosed position and validate duplicate prevention before approved lot/position closure.")
    b=cases["billing"]
    for x in b["fee_cases"]:
        expected=money(annual_fee(x["billable_assets"],b["schedules"][x["schedule"]])/num(x["periods_per_year"]))
        check(x["id"],"Advisory billing",x["account"],x["billing"]+" / "+x["valuation_basis"],expected,x["charged"],"USD","Validate effective-dated signed fee agreement, billable assets and billing period; review fee setup and reconcile deductions before approved credit/rebill.")
    p=cases["performance"];x=p["time_weighted"]
    result=twr(x["open_market_value"],x["value_before_external_flow"],x["external_contribution"],x["close_market_value"]); assert result==D("0.0302")
    check("PERF-01","Performance QA",x["account"],"Cash-flow-adjusted linked return",bp(result),bp(x["reported_return"]),"bp","Trace contribution date and prior/post-flow valuations; correct cash-flow classification and independently rerun returns.",x["tolerance_bp"])
    x=p["sleeves"]; sleeves=x["sleeves"];tot=lambda field:sum(num(y[field]) for y in sleeves)
    assert tot("transfer")==0
    returns={y["name"]:twr(y["opening"],y["before_transfer"],y["transfer"],y["closing"]) for y in sleeves}
    assert returns["Equity"]==D("0.0302") and returns["Fixed Income"]==D("0.0201")
    account_return=twr(tot("opening"),tot("before_transfer"),D(0),tot("closing"));assert account_return==D("0.02616")
    check("PERF-02","Performance QA",x["account"],"Sleeve market values sum to account",tot("closing"),x["account_reported_close"],"USD","Reconcile sleeve positions and cash to account total; avoid double-counting internal transfers.")
    check("PERF-03","Performance QA",x["account"],"Account-level external flow for sleeve transfer",tot("transfer"),x["account_reported_external_flow"],"USD","Treat transfers across sleeves as sleeve-level flows, not external capital into the consolidated account; rerun affected return periods.")
    x=p["pricing"]
    if x["current_price"] is None:
        check("PERF-04","Performance QA",x["account"],"Missing current security price","Valid as-of price","Missing","price","Block return approval; investigate price source/identifier/corporate action; validate an authorized price and recompute. Prior price is not a substitute.",blocked=True)
    else:
        check("PERF-04","Performance QA",x["account"],"Current market value",money(num(x["quantity"])*num(x["current_price"])),x["reported_current_value"],"USD","Validate price as of valuation date and reconcile market value before approving return.")
    d=cases["data_quality"]; feed=d["feed"];counts=Counter(x["source_id"] for x in feed)
    check("DATA-01","Data quality","BATCH-DEMO","Incoming row count control",d["feed_expected_count"],len(feed),"rows","Confirm source delivery and manifest; a passing row count alone does not establish completeness.")
    check("DATA-02","Data quality","DEMO-402","Duplicate event identifiers",0,sum(v-1 for v in counts.values() if v>1),"rows","Quarantine duplicate group; compare source metadata and replay lineage before deduplicating.")
    candidates={y["source_id"] for y in feed if d["approved_mapping"].get(y["source_code"])!=y["mapped_type"]}
    check("DATA-03","Data quality","DEMO-402","Distinct transactions with invalid mapping",0,len(candidates),"events","Assess account impact, verify effective-dated mapping, stage remediation with approval and preserve an audit record.")
    check("DATA-04","Data quality","DEMO-403","Unpriced feed events requiring review",0,sum(x["price"] is None for x in feed),"rows","Validate source system pricing requirements and missing reference data; quarantine affected events until approved.")
    # Regression checks: faults have expected outcomes; this is not a claim that the
    # intentionally broken business controls all pass.
    expect={"FI-01":"EXCEPTION","FI-02":"EXCEPTION","FI-03":"EXCEPTION","FI-04":"PASS","FI-05":"PASS","FI-06":"EXCEPTION","FEE-01":"EXCEPTION","FEE-02":"PASS","FEE-03":"EXCEPTION","FEE-04":"PASS","PERF-01":"EXCEPTION","PERF-02":"PASS","PERF-03":"EXCEPTION","PERF-04":"BLOCKED","DATA-01":"PASS","DATA-02":"EXCEPTION","DATA-03":"EXCEPTION","DATA-04":"EXCEPTION"}
    assert len(rows)==len(expect) and {r["control_id"]:r["status"] for r in rows}==expect
    expected_deltas={"FI-01":"-1000","FI-02":"-1000","FI-03":"-140","FI-04":"0","FI-05":"0","FI-06":"500000","FEE-01":"312.50","FEE-02":"0","FEE-03":"468.75","FEE-04":"0","PERF-01":"1010","PERF-02":"0","PERF-03":"50000","DATA-01":"0","DATA-02":"1","DATA-03":"1","DATA-04":"1"}
    assert all(num(r["variance_observed_minus_expected"])==num(expected_deltas[r["control_id"]]) for r in rows if r["status"]!="BLOCKED")
    out=HERE/"results";out.mkdir(exist_ok=True);write_csv(out/"control_results.csv",rows)
    sleeve_rows=[{"sleeve":y["name"],"opening_value":y["opening"],"pre_transfer_value":y["before_transfer"],"transfer":y["transfer"],"closing_value":y["closing"],"linked_return_pct":str(pct(returns[y["name"]]))} for y in sleeves]
    sleeve_rows.append({"sleeve":"Consolidated account","opening_value":str(tot("opening")),"pre_transfer_value":str(tot("before_transfer")),"transfer":"0","closing_value":str(tot("closing")),"linked_return_pct":str(pct(account_return))})
    write_csv(out/"sleeve_return_detail.csv",sleeve_rows)
    print("Synthetic operations control lab | 2026-08-15 | no production data")
    for row in rows: print(f"{row['control_id']:>7} | {row['status']:<9} | {row['control']}")
    print("Scenario regression results:",dict(Counter(r["status"] for r in rows)))
    print("All expected control outcomes and variances verified.")
    print("Equity:",pct(returns["Equity"]),"%; Fixed Income:",pct(returns["Fixed Income"]),"%; Account:",pct(account_return),"%")
if __name__=="__main__": main()
