# Investment Operations Control Center

**An AI-enabled investment operations, portfolio accounting & reconciliation portfolio | Gianmarco Napolitano**

An integrated investment operations portfolio demonstrating business-domain expertise, event processing, and the ability to translate investment accounting rules into repeatable data controls, SQL investigations, reference-data maintenance and professional reporting.

The project is grounded in hands-on investment operations: processing investment events, reconciling custodial activity, validating security reference data, investigating accounting discrepancies, and translating those responsibilities into repeatable technical controls.

## Launch the live analyst application

**[Open the analyst workbench](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#workbench)** · **[Matched & all records](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#matches)** · **[Management dashboard](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview)** · **[Portfolio operations center](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html)**

The public web application opens directly in a browser — no download, GitHub account or source-code knowledge required. Start in the analyst queue and select an exception to inspect actual synthetic internal and custodian records, assign an owner, enter investigation notes, record evidence and save a simulated case decision. The original reconciliation snapshot remains unchanged.

### Analyst workbench — 70 exceptions / 940 matched records

[![Live analyst exception workbench](docs/assets/analyst-workbench.jpg)](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#workbench)

[**Launch exception queue and work a break**](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#workbench) · [**Browse matched and all 1,010 records**](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#matches)

### What the analyst sees when investigating an exception

[![Live break investigation and source comparison](docs/assets/break-investigation.jpg)](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#workbench)

Select any exception ID to drill down to internal and custodian transaction types, dates, face/quantity and amounts. Inspect every original source row, including duplicates; assign a simulated case owner, add investigation notes and evidence, save a revised case status, or export the audit record. Demo case actions are local to the browser; they do not update a live accounting system.

### Executive reconciliation reporting and portfolio data operations

| Reconciliation management dashboard | Income pre-balancing and portfolio controls |
| --- | --- |
| [![Live reconciliation dashboard](docs/assets/reconciliation-live-dashboard.jpg)](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview) | [![Live income pre-balancing dashboard](docs/assets/income-prebalance-live.jpg)](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html#prebalance) |
| [Open dashboard](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview) | [Open income projection workbench](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html#prebalance) |

[![Live portfolio operations center](docs/assets/portfolio-center-live.jpg)](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html)

[**Launch portfolio operations center**](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html) · [Professional experience and interview walkthrough](control-center/professional-experience.md) · [Casebook and reproducible evidence](control-center/README.md)

The screenshots above are real rendered views of the public application's synthetic-data demonstration, not static interface mockups.

## Portfolio operations control center

The integrated center includes eight connected views spanning the investment operations lifecycle. Each calculation and control is reproducible with synthetic inputs, evidence and retained results.

| Control domain | Implemented evidence |
| --- | --- |
| **Income pre-balancing** | $86,505 projected coupon, MBS interest and dividends; $510,000 principal, compared to independent custodian notices |
| **Security master & mapping** | Effective-dated coupon, MBS factor, identifier and payment-calendar corrections; approval, before/after audit and client impact |
| **Daily portfolio balancing** | Closing cash, positions and market values; missing-price approval gate |
| **Accounting & fees** | Coupon accrual, amortization/accretion, paydowns, maturity, tiered fees, advance/arrears |
| **Performance QA** | Independently linked daily, MTD, YTD and inception-to-date returns; sleeve-level flow check in companion lab |
| **Client data onboarding** | Legacy identifier mapping, target valuation checks and unresolved-record quarantine |
| **Investigation & SQL reporting** | Searchable workbench, exportable evidence, AI-ready investigation prompt and eight executed read-only report queries |
| **Batch & control assurance** | Count/as-of/checksum checks, simulated safe retry, approval-gated correction and repeatable validation |

In the pre-balancing simulation, four approved reference-data updates resolved five of the original discrepancies. Nine of fifteen event keys now match; six remain exceptions or blocked, rather than being forced to reconcile. Source fixtures are preserved and replay produces no additional corrections.

**[Explore the control center](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html)** · [Download/inspect the reproducible controls](control-center/README.md) · [SQL reporting pack](control-center/reporting_queries.sql)

> The live application is publicly hosted; the original standalone HTML files and calculation code remain available for reproducibility and technical review.

All controls use synthetic data. The original reconciliation workflow and its 1,010-row population are separate from the new integrated demonstration.

## Original reconciliation workflow

<details>
<summary><strong>Original transaction reconciliation dashboard preview</strong></summary>

![Investment reconciliation control overview](docs/assets/control-summary.png)

</details>

## Executive summary

| Comparison population | Match rate | Open exceptions | Aged over 3 days |
| :---: | :---: | :---: | :---: |
| **1,010** records | **93.1%** (940 matched) | **70** (3 high priority) | **30** |

*Source: original synthetic workflow snapshot, August 15, 2026. These are demonstration results, not production impact or client data.*

**Explore the project:** [Interactive browser dashboard](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview) · [Excel operations dashboard](Investment_Reconciliation_Operations_Dashboard.xlsx) · [Original reconciliation workflow](Investment_Reconciliation_Workflow.xlsx) · [SQL reconciliation and validation](sql/reconcile.sql) · [Accounting casebook](investment-operations/README.md)

> Open the live dashboard links to view the interactive application immediately. The source HTML is available separately for technical review and offline use.

## Investment operations & portfolio accounting lab

**The analyst’s role goes beyond building reports.** This companion lab connects event entitlement, accounting calculations, posting and reconciliation to preventive controls, independent validation and controlled remediation. Each case explains what to investigate, how to process the event, and how to verify the result.

<details>
<summary><strong>Accounting control lab visual summary</strong></summary>

![Portfolio accounting and operational control cases](docs/assets/accounting-control-lab.png)

</details>

| Business knowledge | Demonstrated control |
| --- | --- |
| Fixed-income interest, principal, amortization and accretion | Independent coupon, factor, carrying-value and maturity calculations |
| Advisory fee setup and billing | Blended tiers, tier removal, advance/arrears, monthly/quarterly billing checks |
| Portfolio performance data quality | Cash-flow-adjusted time-weighted return, sleeve transfer QA, missing-price approval gate |
| Portfolio data operations | Batch completeness, duplicates, transaction mapping and price validation |
| Client impact and remediation | SQL impact analysis, approval-scoped correction, audit trail and safe replay |

The synthetic lab verifies **18 expected control outcomes**: 6 passes, 11 deliberately seeded exceptions, and 1 blocked calculation. A separate SQL remediation example verifies impact identification, a single approved correction, isolation of unrelated records, and idempotent replay.

[Explore the accounting casebook](investment-operations/README.md) · [Control results](investment-operations/results/control_results.csv) · [Portfolio data operations capability map](investment-operations/capability-map.md)

Performance and sleeve examples are independent learning demonstrations, not prior GIPS compliance or UMA implementation experience. The accounting lab uses synthetic data; the existing reconciliation source snapshot is unchanged.

## 01 · From source records to an operational control

| Layer | Purpose | Output |
| --- | --- | --- |
| **Data ingestion** | Establish independent internal and custodian source populations | 1,000 internal rows; 1,005 custodian rows |
| **Comparison** | Align the transaction ID grain and compare accounting attributes without dropping single-sided records | 1,010 distinct comparison records |
| **Exception detection** | Retain duplicates, timing, transaction mapping, face/quantity and cash discrepancies | 70 classified exceptions |
| **Investigation workflow** | Organize by account, security, category, age, priority and ownership | Prioritized exception work queue |
| **Reporting & assurance** | Monitor match rate, operational workload, native-currency variance and the underlying control population | Excel dashboard, interactive report, SQL validation |

The operating principle is simple: **automate the comparison; focus the analyst on investigating the exception.**

## 02 · Reporting & investigation

The reporting experience now includes a self-contained interactive control dashboard and a working Excel workbook built from the original synthetic results.

- **Control overview:** scope the reconciliation by asset class and currency; monitor outcomes, daily exception intake, aging, severity and gross cash variance.
- **Exception workbench:** search or filter the 70 breaks, open a specific exception to compare field-level internal and custodian attributes, and export filtered records.
- **Data and controls:** review the data lineage, control-calculation definitions and snapshot integrity checks.

[Open / download the interactive report](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview) · [Download the Excel operations workbook](Investment_Reconciliation_Operations_Dashboard.xlsx)

<details>
<summary><strong>View the Excel dashboard</strong></summary>

![Excel operations dashboard](Operations_Dashboard.png)

The Excel companion includes the exception queue, full comparison results, reporting measures and a prioritized work list. Owner and status edits recalculate open-workload controls; the source snapshot remains unchanged. For a new snapshot, refresh the input sheets and extend the formula ranges.

</details>

## 03 · Independent SQL reconciliation

The original data is retained, and a reproducible SQLite implementation now independently validates the supplied Excel output.

```text
Internal books ───────┐
                       ├─ Union of transaction IDs → source-count guard → field comparison
Custodian records ────┘                                      │
                                                              ├─ Matched records
                                                              └─ Classified exceptions → work queue
```

- Preserves duplicate source counts and one-sided records instead of relying on an inner join.
- Compares signed quantity/face and cash variances; cash calculations use integer cents.
- Separates income differences from other cash discrepancies.
- Reconciles primary classifications, comparison variances, queue severity, historical aging and currency-specific control measures to the supplied snapshot.

Run the independent validation with Python 3 (standard library only):

```bash
python scripts/validate_snapshot.py
```

**Validation result:** all 11 snapshot controls passed, including SQL classification and variance parity across all 1,010 comparison records.

| Control | Verified result |
| --- | --- |
| Source coverage | 1,000 internal rows + 1,005 custodian rows → 1,010 distinct IDs |
| Comparison completeness | 940 matched + 70 breaks = 1,010 |
| Exception queue coverage | One queue record per unmatched comparison |
| Cash variance by currency | USD 1,627,346.14 · EUR 6,250.82 · GBP 74,916.84 |
| Open workload | 70 open · 30 aged over 3 days · 70 unassigned · 3 P1/P2 |

The cash numbers above are **gross absolute differences in each native currency**, not a combined financial exposure or confirmed loss. Severity and workflow state come from the original source snapshot.

[SQL comparison logic](sql/reconcile.sql) · [Control validation script](scripts/validate_snapshot.py) · [Control and data contract](docs/CONTROL_FRAMEWORK.md)

## 04 · Batch monitoring & operational support

The [Jenkins pipeline template](Jenkinsfile) demonstrates how the independent SQL validation could become a repeatable batch control: retrieve a versioned snapshot, run snapshot, accounting/remediation and the integrated portfolio and reporting validations, preserve the logs, and fail the job if a regression check fails. The same validation runs locally without Jenkins. This is a reference configuration, not a deployed Jenkins instance or an automated remediation tool.

## 05 · Interactive tools & project files

**Start with the functional application.** Source files and code below are labeled separately for technical reviewers.

| Analyst application | What you can do |
| --- | --- |
| [Launch exception workbench](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#workbench) | Search, prioritize, inspect, assign, document and update simulated breaks |
| [Browse matched & all records](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#matches) | View matched transactions and underlying source records |
| [Open reconciliation dashboard](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/#overview) | View management-level KPIs, workloads and exception drivers |
| [Launch income projection workbench](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html#prebalance) | Compare pre-balance and updated projections to custodian entitlements |
| [Launch portfolio operations center](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html) | Security master, daily balance, fees, performance, onboarding, batch controls |

### Supporting data, workbooks and source code

| Artifact | Purpose |
| --- | --- |
| [Portfolio control center](https://gianmarco-investment-operations.closedwarbler256.chatgpt.site/portfolio.html) | Interactive, eight-view investment data operations and accounting workbench |
| [Portfolio control center source](control-center/README.md) | Synthetic fixtures, tested controls, before/after records, and SQL reporting pack |
| [Internal books](internal_books.csv) / [Custodian records](custodian_records.csv) | Original synthetic source populations |
| [Reconciliation results](data/reconciliation_results.csv) | Normalized snapshot extract: comparison attributes and reason |
| [Exception queue](data/exception_queue.csv) | Operational snapshot extract: recorded severity, owner, status and aging |
| [Reconciliation workflow](Investment_Reconciliation_Workflow.xlsx) | Original accounting and reconciliation demonstration |
| [Excel operations dashboard](Investment_Reconciliation_Operations_Dashboard.xlsx) | Formula-based operational oversight and exception follow-up |
| [Standalone analyst HTML source](docs/analyst-workbench.html) | Generated offline application source; use the live link above for the running interface |
| [Analyst workbench builder](scripts/build_analyst_workbench.py) | Generates interactive synthetic source reconciliation from existing CSV records |
| [Original dashboard HTML source](docs/index.html) | Preserved standalone original reconciliation report |
| [Power BI modernization kit](power-bi/README.md) | Reporting theme, DAX measures, data model and native report rebuild guide |
| [Investment operations casebook](investment-operations/README.md) | Reproducible accounting, billing, performance QA and remediation scenarios |
| [Jenkins batch-control template](Jenkinsfile) | Optional scheduler-ready validation with retained logs and failure status |
| [Legacy Power BI report](Investment%20Reconciliation%20Dashboard.pbix) | Original Power BI file, retained for reference |

The Power BI modernization kit defines how to implement the revised reporting layer with shared dimensions and currency-aware measures. The original PBIX is preserved, not represented as the revised report. Old photographic screenshots are preserved in the [legacy screenshot archive](archive/legacy-screenshots) and are no longer used as portfolio visuals.

## About the project

This independent case study is based on synthetic data and professional investment operations experience. It demonstrates business-domain understanding, transaction reconciliation, exception management, ETL-style data alignment, SQL control logic, and operational reporting. AI-assisted development supports the implementation; the process and controls are grounded in investment accounting.

It is not a production accounting, trading, performance-return or fee-billing engine. No employer or client data is included.

**Gianmarco Napolitano** — Investment operations · Data quality · Reconciliation & controls · Process automation

[LinkedIn](https://www.linkedin.com/in/gianmarco-napolitano-9470363b5)
