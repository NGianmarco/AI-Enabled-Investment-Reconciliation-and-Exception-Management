# Control framework & data contract

## Scope and lineage

Historical, synthetic snapshot as of **2026-08-15**. The two source populations are supplied as independent CSVs. Their combined unique transaction IDs form the comparison population. The existing workflow workbook remains the authoritative published snapshot; the additional SQL uses the raw inputs to independently reproduce its transaction classifications and variances.

| Stage | Grain / primary identifier | Input | Control or result |
| --- | --- | --- | --- |
| Source ingestion | Raw source row; transaction ID may repeat | Internal books + custodian records | Validate counts, field types and duplicate identifiers |
| Matching | One comparison per distinct transaction ID | Union of source IDs | Preserve single-sided records and duplicate counts |
| Comparison | One comparison record | Representative first source row from each side | Compare pay date, transaction type, quantity/face, cash; retain missing values |
| Classification | One primary category per comparison | Comparison attributes | Duplicate → missing side → type → date → quantity → income/cash → matched |
| Exception work queue | One exception ID per non-matched transaction | Original comparison output | Retain original severity, age, status, owner and resolution metadata |
| Reporting | Aggregated comparison and queue measures | Snapshot CSVs | Separate match-rate denominator from operational workload; no mixed-currency cash sum |

The SQL implementation reproduces the supplied sample. A production control would additionally need agreed join keys, tolerances, currency precision, reference data controls, late/replay handling, batch/run IDs, source-file completeness checks, auditable approvals and separate portfolio-performance or fee-billing calculations. No claim of a live ETL environment or GIPS compliance is made here.

## Metric definitions

| Metric | Definition |
| --- | --- |
| Records compared | Count of result rows (unique transaction IDs across the two source populations) |
| Matched records | Result rows classified as Matched |
| Match rate | Matched result rows / all result rows in selected asset and currency scope |
| Exceptions | Count of queue records, one per non-matched comparison |
| Open exceptions | Status other than Resolved |
| Aged over 3 days | Open records with recorded age strictly greater than three days |
| High priority | Open records with captured P1 or P2 severity |
| Unassigned | Open records without an owner recorded |
| Gross cash variance | Sum of absolute signed cash differences by native currency, open records only |
| Signed cash variance | Internal cash minus custodian cash; absent side treated as zero only for the arithmetic |
| Age | Snapshot date minus detection date; frozen at Aug 15, 2026 |

## Data stewardship

| Element | Meaning / handling |
| --- | --- |
| Transaction ID | Synthetic cross-feed comparison identifier; not a guaranteed production business key |
| Account & CUSIP | Text, preserving leading zeros; synthetic account numbers |
| Asset class & currency | Shared filters for both fact tables; currency is a unit, not a label |
| Source counts | Number of raw records sharing the transaction ID per source; duplicate counts retained |
| Internal / custodian cash and face | Source attributes shown separately; null means the source side is missing |
| Exception category | Primary classification based on documented precedence; it is not a proven root cause |
| Priority | Original sample severity; never recalculated from currency-mixed amounts |
| Detection date, age | Historical queue timing; not current SLA age |
| Owner, status, resolution | Operational work-queue fields; blank owner must remain Unassigned, not a fabricated assignee |

## Remediation workflow

1. Identify the exception and preserve evidence of both source records.
2. Determine whether the difference is due to timing, mapping, duplication, missing data, reference data or a legitimate accounting event.
3. Evaluate account-level client impact and prioritize using severity, aging and native-currency variance; a variance is not automatically a loss.
4. Assign an accountable owner. Document proposed tactical action, long-term root-cause correction, dependencies and approval.
5. Validate corrected results independently, record the final disposition and preserve an audit trail.

The browser dashboard is an exploratory, read-only snapshot. The Excel reporting companion allows controlled owner/status edits locally. Neither modifies the original source files or simulates a production remediation.
