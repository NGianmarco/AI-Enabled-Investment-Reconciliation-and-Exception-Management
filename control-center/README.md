# Portfolio Operations Control Center

**Gianmarco Napolitano · Investment operations, portfolio accounting, data quality and process automation**

[Interactive operations center](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html) · [Original reconciliation dashboard](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview) · [Accounting casebook](../investment-operations/README.md)

![Executive control center summary](../docs/assets/control-center-overview.png)

This integrated demonstration is designed around a business-led operations workflow: understand investment events and process them correctly, independently reconcile source data, assess client impacts, develop preventative controls, and improve the underlying systems. It extends the existing transaction-level reconciliation project without changing its original source populations or workbooks.

All accounts, securities, notices, amounts, reviewers and batch identifiers here are synthetic. The as-of snapshot is August 14, 2026; the projection horizon ends September 15, 2026. The custodian feed represents **announced entitlements/expected payments**, not received or settled cash. Daily balance and migration examples are separate synthetic control populations, not a claim that they reconcile to the original 1,010-row exercise. The performance series is illustrative, not actual investment performance.

## Executive results

| Control | Verified evidence |
| --- | --- |
| Independent income and principal pre-balancing | $86,505 projected income and $510,000 projected principal; 15 distinct comparison event keys, including one custodian-only notice |
| Security master updates and mapping | Four independently supported, simulated approved updates; one pending held; five discrepancies resolved |
| Pre-balance outcomes | Before: 4 matched, 8 exceptions, 3 blocked. After: 9 matched, 4 exceptions, 2 blocked. |
| Daily portfolio balances | 12 cash, position and market-value checks; 8 matched, 3 exceptions, 1 blocked |
| Performance periods | Daily, MTD, YTD and inception-to-date time-weighted-return QA; seeded 50 bp MTD discrepancy |
| Client onboarding | 5 migration rows; 3 matched, 1 valuation exception, 1 unmapped/blocked |
| Accounting & advisory billing | Companion lab: 18 expected outcomes verified; 6 pass, 11 intentional exceptions, 1 blocked |
| SQL reporting | Eight executable read-only report queries; impact, calendar, approval and exception checks independently verified |
| Batch assurance | Manifest count, as-of and stipulated checksum; simulated transient retrieval retry; checksum negative test; zero additional reference updates on replay |

No financial discrepancy represents actual loss, production impact, client fees, or operational productivity gains.

## 1. Lifecycle and operating decisions

| Stage | Investment operations responsibility | Technical implementation |
| --- | --- | --- |
| Intake | Confirm arrival, as-of date and completeness | Manifest count, checksum, bounded transient retrieval retry |
| Map and validate | Establish account/security identity, source code and entitlement | Custodian identifier cross-reference and transaction code mapping |
| Pre-balance | Project coupon, dividend, principal and maturity payments using security terms and position entitlement | Independent Decimal calculations; account/security/event grain; compare amounts and dates |
| Investigate | Identify reference-data, timing, duplicate, mapping and payment discrepancies | Union of source keys, duplicate guard, field-level details and SQL impact |
| Correct under approval | Validate notice, effective date, old/new values, impacted accounts and authorization | Simulated approval-gated updates, before/after audit, pending requests held |
| Reproject and process | Verify revised entitlements; later reconcile actual receipt and position/cost-basis postings | Pre/post comparison, cash/position/value rollforward and accounting casebook |
| Release and report | Check downstream balances; escalate unresolved items and retain evidence | Performance, migration QA, batch logs and control reporting |

Matching a pre-balance notice does not constitute settlement or a posted transaction. Principal is distinct from investment income. Missing market prices can block valuation/performance without preventing an independently determinable coupon entitlement.

## 2. Security master: investigation, correction, re-projection

Independent synthetic issuer and custodian reference notices support proposed effective-dated changes. A custodian cash difference by itself is **not** an acceptable basis for editing reference data. The correction routine checks the evidence tuple, approval and reviewer, effective date, exact prior value and factor range. The original fixture is immutable; approved changes apply only to a separate in-memory copy.

| Example | Operational reasoning | Actual demo result |
| --- | --- | --- |
| Treasury coupon rate | Verify issuer notice, affected face, schedule and all account impacts. | 4.00% → 4.50%; $1m face coupon $20,000 → $22,500; second account also corrected |
| Agency MBS factor | Verify original face, beginning/end factors and effective month. Keep principal and interest separate. | 0.965 → 0.960 end factor; principal $5,000 → $10,000 on $1m original face; interest calculated from beginning-factor face |
| New custodian identifier | Independently establish identity and maintain mapping rather than modifying accounting balance to force a match. | Approved EXT-X → SEC-X01 enables event match |
| Distribution amount | Evidence indicates revised rate, but approval is pending. | $0.40 remains the master value; $500 discrepancy retained |
| Payment calendar | Verify revised pay date, effective date and source, then rerun. | Aug 20 → Aug 24; notice matches after approval |

[Original projections](results/projection_before.csv) and [revised projections](results/projection_after.csv) show actual pre/post calculations. [Reference audit](results/reference_audit.csv) records evidence, old/new values, dates, reviewer and account counts. [SQL impact](results/client_impact.csv) is calculated independently. Duplicate notices are blocked; missing and custodian-only events remain visible.

Projection assumptions: regular fixed-rate coupon periods, known entitlement units, supplied payment frequency, simplified MBS beginning/end factors, per-share dividends and par redemption. Production needs instrument-specific day counts, ex/record dates, withholding, FX, variable rates, partial periods, unsettled trades, tax basis, call terms, and policy-specific rounding. All values here are USD.

## 3. Business-domain companion controls

The [accounting casebook](../investment-operations/README.md) details income receivables, paydowns, amortization/accretion, maturity, book-vs-tax basis and fee processing. It includes blended fee tiers, tier removal, monthly/quarterly advance and arrears, and independent variance checks. Its controlled SQL remediation is distinct from this center's reference-data change example.

Daily balancing derives expected closing cash and units from opening balances plus signed movements. Expected market value uses the expected closing position and as-of price. Performance QA independently links a synthetic weekday valuation series with explicitly stipulated beginning-of-day flows; it detects a seeded 50 bp MTD discrepancy. These are limited methodologies, not GIPS compliance or production UMA administration. Client onboarding maps synthetic legacy IDs, recomputes valuations and quarantines discrepancies before release; no live migration is represented.

## 4. Investigation assistant and controlled remediation

Select an event in the interactive workbench to inspect identifiers, original and reprojected values, formula, source issue, approved evidence and recommended investigation/action. Filter by account/security/event/status, toggle baseline vs revised view, export filtered records, or download an investigation brief. **Copy AI review prompt** prepares structured evidence for an authorized AI assistant. Guidance is deterministic, not live model output; there is no network transmission, autonomous correction or ledger writeback. AI hypotheses are not verified evidence. Actual posting and reference-data changes require authorization, scoped transactions, evidence and rollback/reprocessing controls.

## 5. Reproduce and validate

From the repository root (Python 3 standard library; Node optional):

    python scripts/validate_snapshot.py
    python investment-operations/run_controls.py
    python investment-operations/remediation_demo.py
    python control-center/run_center.py
    python control-center/validate_reporting.py
    python control-center/build_dashboard.py
    node control-center/test_dashboard.js

The [live portfolio control center](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html) is publicly hosted and opens directly in a browser. The [standalone source HTML](../docs/control-center.html) embeds verified data for offline reproduction. No external JS, model, credentials or backend needed. The Node test uses a minimal DOM stub to validate rendering logic, filtering and selection; it is not a browser rendering test. Optionally regenerate the static visual with matplotlib using python control-center/render_summary.py.

### Batch monitoring and Redash-ready reporting

The [Jenkinsfile](../Jenkinsfile) is a reference pipeline for a configured Jenkins agent with Git and Python. It runs the original reconciliation, accounting/remediation, integrated portfolio controls and report query checks; retains logs, fails on regression errors, and archives results. The source-fetch retry is simulated locally; there is no deployed Jenkins server, live schedule or production access.

The [reporting query pack](reporting_queries.sql) contains eight read-only SELECT queries. The standard-library SQLite validation actually executes them. Optionally create a new local SQLite reporting database:

    python control-center/validate_reporting.py --database portfolio_demo.sqlite

A Redash administrator could provision an authorized read-only data source, stage these synthetic results in appropriately typed reporting tables, and adapt schema and dialect to the target. This pack is transferable to Redash, Power BI or Excel; Redash itself has not been deployed or connected. No public data source or shared credentials are configured.

## 6. Reproducible artifacts

| Artifact | Role |
| --- | --- |
| [Synthetic fixtures and notices](fixtures.json) | Master, independent source evidence, approvals, entitlements, mappings, balances, onboarding |
| [Calculation & control engine](run_center.py) | Projection, reconciliation, approved update simulation, replay, balance, migration and return QA |
| [Dashboard template](dashboard_template.html) / [builder](build_dashboard.py) | Standalone visual workbench from verified outputs |
| [Projection before](results/projection_before.csv) / [after](results/projection_after.csv) | Full event population and independent comparisons |
| [Reference audit](results/reference_audit.csv) / [client impact](results/client_impact.csv) | Approval scope and evidence |
| [Closing balance controls](results/daily_balancing.csv) | Cash, position and market value |
| [Performance periods](results/performance_periods.csv) / [daily series](results/performance_daily.csv) | Return controls |
| [Migration controls](results/migration_controls.csv) | Legacy → target balance verification |
| [Batch log](results/batch_log.csv) | Run outcomes and evidence |
| [Reporting validation](validate_reporting.py) | SQL execution and independent assertions |
| [Professional experience & walkthrough](professional-experience.md) | Business evidence and interview presentation guide |
