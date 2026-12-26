# Portfolio Data Operations · Capability & Evidence Map

This map connects operational responsibilities to evidence in the repository. It distinguishes professional domain knowledge, synthetic technical demonstrations and potential extensions, rather than implying that every named technology or accounting methodology was used in production.

| Responsibility | Portfolio evidence | Scope |
| --- | --- | --- |
| Custodian-to-accounting reconciliation | [Independent SQL comparison](../sql/reconcile.sql), [Excel dashboard](../Investment_Reconciliation_Operations_Dashboard.xlsx) | Transaction-level synthetic reconciliation, including unmatched rows, duplicates and cash/quantity discrepancies |
| Process and reconcile fixed-income events | [Fixed-income cases](README.md#1-fixed-income-event-processing), [control implementation](run_controls.py) | Coupon pre-balancing, principal paydown, amortization/accretion and maturity; accounting and posting decisions explained |
| Configure and validate advisory fee billing | [Fee billing cases](README.md#2-advisory-fee-billing--revenue-operations) | Blended tiers, effective-dated removal, monthly/quarterly advance and arrears |
| Investigate data quality issues affecting portfolio reporting | [Performance data QA](README.md#3-portfolio-performance-data-quality) | Synthetic TWR, sleeve-level internal flow and missing-price checks; not GIPS compliance or production UMA implementation |
| Assess current and historical client impacts; remediate responsibly | [Impact report](results/remediation_impact.csv), [SQL remediation](sql/controlled_remediation.sql), [audit evidence](results/remediation_audit.csv) | Synthetic account identification, approval-scoped transactions, effective dates and replay safety |
| Batch and application support | [Batch control cases](README.md#4-batch-data-operations-application-support-and-monitoring), [Jenkins reference pipeline](../Jenkinsfile) | Tested local Python/SQL validation; example Jenkins configuration, not deployed scheduling or production Jenkins usage |
| Operational monitoring and visualization | [Interactive reporting](../docs/index.html), [Excel dashboard](../Investment_Reconciliation_Operations_Dashboard.xlsx), [Power BI modernization kit](../power-bi/README.md) | Investigative workflow and spreadsheet report; native BI rebuild guidance, not deployed Redash |
| Translate business rules into durable controls | [Control and data contract](../docs/CONTROL_FRAMEWORK.md), [accounting casebook](README.md) | Explicit calculation assumptions, source accountability, escalation, post-correction validation |

## Recommended next extensions

1. **Daily portfolio balancing** — add separate opening/closing cash and position snapshots, independent unit-price valuation, expected-versus-actual income by pay date, and cash/position/market-value rollforwards. Keep these at account/security/currency grain and distinguish confirmed mismatches from timing differences.
2. **Client onboarding and migration** — map a synthetic legacy accounting feed to the target schema; validate security identifiers, fee configuration, historical transactions, balances and return history; retain a reconciliation and sign-off checklist for the migration. Differentiate conversion errors from legitimate accounting history.
3. **Performance period controls** — extend the return-calculation example to a daily valuation series and independently link month-to-date, year-to-date and inception-to-date results; distinguish missing prices, revised history and external flow timing. GIPS compliance requires separate firm-wide policies and evidence beyond this lab.
4. **Deployed batch and query reporting** — execute the versioned control suite on a configured Jenkins agent with observed logs, demonstrate safe retries for transient intake failures, and publish the read-only SQL control measures in a native reporting environment. The existing Power BI rebuild guide and Jenkins template are starting points; live Redash/Jenkins operation is a future step.

All evidence is constructed from synthetic data. These are examples of business reasoning and technical control design, not statements about a particular employer's systems.
