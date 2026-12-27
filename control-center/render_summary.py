"""Render the static executive portfolio summary (optional: matplotlib)."""
from pathlib import Path
from collections import Counter,defaultdict
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
HERE=Path(__file__).resolve().parent
d=json.loads((HERE/"results/dashboard_data.json").read_text())
after=d["after"];before=d["before"];ink="#142e42";muted="#5e7586";green="#087f74";red="#b94d4d";amber="#d6a043";blue="#407d9f";paper="#f2f5f7";line="#dce6eb"
fig=plt.figure(figsize=(15,9),dpi=120,facecolor=paper)
ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off")
def rect(x,y,w,h,color,edge=None,r=.008):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",linewidth=.7,facecolor=color,edgecolor=edge or color))
def txt(x,y,s,size=12,color=ink,weight="normal",ha="left",va="center"):
    ax.text(x,y,s,ha=ha,va=va,fontsize=size,color=color,fontweight=weight,fontfamily="DejaVu Sans")
ax.add_patch(Rectangle((0,.875),1,.125,facecolor="#112b40"))
rect(.035,.905,.042,.065,"#198e87",r=.009);txt(.056,.937,"GN",16,"white","bold","center")
txt(.092,.949,"INVESTMENT OPERATIONS CONTROL CENTER",23,"white","bold")
txt(.092,.910,"Investment accounting  /  Portfolio data controls  /  Operational assurance",12,"#b7d4df")
txt(.966,.951,"GIANMARCO NAPOLITANO",10,"white","bold","right");txt(.966,.916,"SYNTHETIC · AUG 14, 2026",9,"#b7d4df","normal","right")
# Cards
income=sum(float(r["projected"] or 0) for r in after if r["kind"] not in ("Principal paydown","Maturity principal"))
principal=sum(float(r["projected"] or 0) for r in after if r["kind"] in ("Principal paydown","Maturity principal"))
n=Counter(r["status"] for r in after);b=Counter(r["status"] for r in before)
cards=[("PROJECTED INCOME",f"${income:,.0f}","Coupon, dividend and MBS interest",green),("PROJECTED PRINCIPAL",f"${principal:,.0f}","Principal paydown + maturity",blue),("MATCHED EVENTS",f"{n['MATCHED']}/{len(after)}",f"{b['MATCHED']} → {n['MATCHED']} following approved updates",green),("UNRESOLVED",str(n["EXCEPTION"]+n["BLOCKED"]),f"{n['EXCEPTION']} exceptions · {n['BLOCKED']} blocked",red)]
for i,(label,val,sub,col) in enumerate(cards):
    x=.035+i*.236;rect(x,.722,.222,.126,"white",line);ax.add_patch(Rectangle((x,.839),.222,.006,facecolor=col));txt(x+.014,.819,label,10,muted,"bold");txt(x+.014,.775,val,25,col,"bold");txt(x+.014,.739,sub,8.1,muted)
# left reconciliation
rect(.035,.432,.455,.267,"white",line);txt(.051,.675,"Pre-balance improvement",15,ink,"bold");txt(.051,.645,"Independent entitlement-to-notice comparison",10,muted)
colors=[green,red,amber];states=["MATCHED","EXCEPTION","BLOCKED"]
for iy,(label,counts) in enumerate([("Before approved reference updates",b),("After approved reference updates",n)]):
    y=.596-iy*.072;txt(.051,y,label,9.5,ink,"bold");txt(.474,y,f"{counts['MATCHED']}/{len(after)} matched",9,muted,ha="right");x=.051
    for s,c in zip(states,colors):
        w=.423*counts[s]/len(after)
        ax.add_patch(Rectangle((x,y-.042),w,.027,facecolor=c));txt(x+w/2,y-.0285,str(counts[s]),9,"white" if s!="BLOCKED" else ink,"bold","center");x+=w
for i,(s,c) in enumerate(zip(["Matched","Exception","Blocked"],colors)):
    x=.051+i*.124;ax.add_patch(Rectangle((x,.451),.011,.012,facecolor=c));txt(x+.017,.457,s,8.5,muted)
# right payment schedule
rect(.507,.432,.458,.267,"white",line);txt(.523,.675,"Projected payment calendar",15,ink,"bold");txt(.523,.645,"Income and principal by payment date (USD)",10,muted)
dates=defaultdict(lambda:[0,0])
for r in after:
    if r["projected"]:dates[r["pay_date"]][int(r["kind"] in ("Maturity principal","Principal paydown"))]+=float(r["projected"])
mx=max(sum(v) for v in dates.values())
for i,(date,vals) in enumerate(sorted(dates.items())):
    y=.617-i*.0229;txt(.523,y,date[5:],8.8,muted)
    ax.add_patch(Rectangle((.589,y-.007),.281,.014,facecolor="#e8eef2"));start=.589
    for v,c in zip(vals,[green,blue]):
        w=.281*v/mx;ax.add_patch(Rectangle((start,y-.007),w,.014,facecolor=c));start+=w
    txt(.948,y,f"${sum(vals):,.0f}",8.8,ink,"bold","right")
for x,label,c in [(.523,"Income",green),(.645,"Principal",blue)]:
    ax.add_patch(Rectangle((x,.442),.011,.012,facecolor=c));txt(x+.017,.448,label,8.5,muted)
# coverage table
rect(.035,.096,.93,.313,"white",line);txt(.051,.385,"Independent control populations",15,ink,"bold");txt(.051,.357,"Business-domain controls, exception investigation and evidence-backed remediation",10,muted)
headers=[(.051,"CONTROL DOMAIN"),(.48,"CHECKS"),(.642,"PASS / MATCH"),(.78,"EXCEPTIONS"),(.94,"BLOCKED")]
ax.add_patch(Rectangle((.05,.306),.899,.032,facecolor="#eaf0f4"))
for x,label in headers:txt(x,.322,label,9,muted,"bold","left" if x==.051 else "right")
rows=[("Income projections & pre-balancing",after),("Cash / positions / market value",d["balances"]),("Portfolio performance periods",d["performance"]),("Client onboarding & conversion",d["migration"]),("Investment accounting & advisory fee lab",d["accounting"])]
for i,(label,rs) in enumerate(rows):
    y=.287-i*.036;counts=Counter(r["status"] for r in rs)
    if i%2:ax.add_patch(Rectangle((.05,y-.017),.899,.032,facecolor="#f6f9fa"))
    txt(.051,y,label,10,ink);txt(.48,y,str(len(rs)),10,ink,"bold","right");txt(.642,y,str(counts["PASS"]+counts["MATCHED"]),10,green,"bold","right");txt(.78,y,str(counts["EXCEPTION"]),10,red,"bold","right");txt(.94,y,str(counts["BLOCKED"]),10,ink,"bold","right")
txt(.051,.121,"CONTROL ASSURANCE",8.8,green,"bold");txt(.200,.121,"4 approved reference changes   •   5 corrected events   •   0 additional updates on replay   •   8 SQL report queries independently verified",9.3,muted)
txt(.035,.055,"Independent demonstration  |  No employer or client data  |  Projected notices are not settled cash  |  Not a production ledger or GIPS-compliant platform",9,muted)
txt(.965,.055,"AUG 2026",9,muted,"bold","right")
target=HERE.parent/"docs/assets/control-center-overview.png";target.parent.mkdir(exist_ok=True,parents=True);fig.savefig(target,dpi=120,facecolor=paper);plt.close(fig)
print(target)
