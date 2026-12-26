# Investment Reconciliation & Exception Management

**An AI-enabled investment operations case study | Gianmarco Napolitano**

A transaction-level reconciliation and exception-management framework designed from an investment operations perspective: compare independent custodial and internal accounting populations, isolate actionable discrepancies, prioritize investigations, and give management a clear view of control quality.

The project is grounded in hands-on investment operations: processing investment events, reconciling custodial activity, validating security reference data, investigating accounting discrepancies, and translating those responsibilities into repeatable technical controls.

![Investment reconciliation control overview](docs/assets/control-summary.png)

## Executive summary

| Comparison population | Match rate | Open exceptions | Aged over 3 days |
| :---: | :---: | :---: | :---: |
| **1,010** records | **93.1%** (940 matched) | **70** (3 high priority) | **30** |

*Source: original synthetic workflow snapshot, August 15, 2026. These are demonstration results, not production impact or client data.*

**Explore the project:** [Interactive browser dashboard](docs/index.html) · [Excel operations dashboard](Investment_Reconciliation_Operations_Dashboard.xlsx) · [Original reconciliation workflow](Investment_Reconciliation_Workflow.xlsx) · [SQL reconciliation and validation](sql/reconcile.sql) · [Accounting casebook](investment-operations/README.md)

> To use the interactive browser dashboard, open its file on GitHub, download the raw HTML file, and open it in a browser. It is self-contained and requires no backend, account or external libraries. The repository is also prepared for GitHub Pages deployment using the `docs/` directory.

## Investment operations & portfolio accounting lab

**The analyst’s role goes beyond building reports.** This companion lab connects event entitlement, accounting calculations, posting and reconciliation to preventive controls, independent validation and controlled remediation. Each case explains what to investigate, how to process the event, and how to verify the result.

![Portfolio accounting and operational control cases](docs/assets/accounting-control-lab.png)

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

[Open / download the interactive report](docs/index.html) · [Download the Excel operations workbook](Investment_Reconciliation_Operations_Dashboard.xlsx)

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

The [Jenkins pipeline template](Jenkinsfile) demonstrates how the independent SQL validation could become a repeatable batch control: retrieve a versioned snapshot, run both snapshot and accounting/remediation validations, preserve the logs, and fail the job if a regression check fails. The same validation runs locally without Jenkins. This is a reference configuration, not a deployed Jenkins instance or an automated remediation tool.

## 05 · Project files

| Artifact | Purpose |
| --- | --- |
| [Internal books](internal_books.csv) / [Custodian records](custodian_records.csv) | Original synthetic source populations |
| [Reconciliation results](data/reconciliation_results.csv) | Normalized snapshot extract: comparison attributes and reason |
| [Exception queue](data/exception_queue.csv) | Operational snapshot extract: recorded severity, owner, status and aging |
| [Reconciliation workflow](Investment_Reconciliation_Workflow.xlsx) | Original accounting and reconciliation demonstration |
| [Excel operations dashboard](Investment_Reconciliation_Operations_Dashboard.xlsx) | Formula-based operational oversight and exception follow-up |
| [Interactive report](docs/index.html) | Read-only, offline-capable investigation and control dashboard |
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
