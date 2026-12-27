# Business Expertise & Technical Execution

**Gianmarco Napolitano — Investment operations, reconciliation and data quality**

The analyst who understands and performs investment operations can also translate the process into reliable data controls, exception workflows and technical automation.

The following are professional responsibilities described by the author; linked artifacts are independent demonstrations using synthetic data. They are not employer work products or production metrics.

| Professional operations experience | Technical approach | Independent evidence |
| --- | --- | --- |
| Daily custodial reconciliation across trust and brokerage environments | Compare independent datasets; preserve unmatched and duplicate records; investigate actionable breaks | [Original reconciliation](../README.md), [daily balancing](../docs/control-center.html#balance) |
| Fixed-income and global/domestic income processing: coupon, dividends, paydowns, maturities, redemption, accruals and book adjustments | Project expected activity from security terms and entitlement positions; compare to custody data ahead of posting | [Income pre-balancing](../docs/control-center.html#prebalance), [accounting casebook](../investment-operations/README.md) |
| Security master maintenance and research; incorrect terms and transaction mappings | Query internal data, map external and internal identifiers, verify effective-dated terms, scope affected accounts and reproject | [Reference audit](../docs/control-center.html#reference), [SQL impact](results/client_impact.csv) |
| Advisory fee billing, including setup and removal of tiered fees | Independently evaluate fee configuration and reconcile deductions | [Fee billing QA](../docs/control-center.html#accounting) |
| SQL-based exception investigation and remediation; current and historical client impact | Impact analysis, scoped approved corrections, before/after evidence and replay validation | [Controlled SQL remediation](../investment-operations/README.md#5-data-foundation--controlled-remediation) |
| Advanced Excel, Power Query, AI-assisted development and Power BI | Automate routine comparisons, focus analyst time on exceptions, surface operational workload and control quality | [Excel dashboard](../Investment_Reconciliation_Operations_Dashboard.xlsx), [control center](../docs/control-center.html) |
| Cross-functional process improvement, UAT and application support | Translate business rules into tests; escalate issues and validate proposed changes | [Validation suite](run_center.py), [batch assurance](../docs/control-center.html#batch) |

The project also demonstrates transferable capabilities in return and sleeve QA, client conversion controls, batch orchestration and SQL reporting. These do not claim prior GIPS compliance, live UMA implementation, Redash or Jenkins administration.

## Five-minute interview walkthrough

1. **0:00–0:45 | Operating problem:** Show the overview. Explain independent reconciliation, why discrepancies cannot be hidden, and the distinction between controls and business outcomes.
2. **0:45–2:00 | Pre-balancing:** Select EV-001. Explain the $1m face, original 4% coupon and independently supported 4.5% coupon; semiannual payment and $2,500 difference. Discuss the second affected account and notice vs settlement.
3. **2:00–2:50 | Master-data maintenance and impact:** Show audit, source evidence, effective date, approval, before/after fields. Explain why the pending dividend request remains held.
4. **2:50–3:40 | Investigation and processing:** Select duplicate EV-010, discuss quarantine. Open daily balancing and explain cash, position and unavailable price checks and implications for actual posting.
5. **3:40–4:25 | Investment accounting knowledge:** Explain one premium/discount or principal example, blended vs flat advisory fees, and a flow-adjusted return calculation. 
6. **4:25–5:00 | Technology as force multiplier:** Show SQL client impact, batch validation, safe replay and the AI-ready investigation brief. Explain how the principles transfer to Redash/Jenkins when configured.

A recorded walkthrough is a recommended next step for the author. This guide is not a fabricated recording, employment result or production deployment claim.
