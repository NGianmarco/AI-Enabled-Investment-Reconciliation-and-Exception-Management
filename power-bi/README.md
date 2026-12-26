# Power BI reporting modernization

The original PBIX remains downloadable as a legacy example. The enhanced Excel reporting workbook and interactive HTML dashboard are the verified portfolio visuals. This folder provides the theme, model definition, measures and build specification for implementing the same professional design natively in Power BI Desktop. The legacy PBIX has not been overwritten; these DAX definitions and theme should be imported and validated in Desktop before distribution as a new PBIX.

## Data model

1. Import the two published CSV snapshots: [reconciliation results](../data/reconciliation_results.csv) and [exception queue](../data/exception_queue.csv). Rename them `Reconciliation Results` and `Exception Queue`.
2. Preserve transaction IDs, account IDs and CUSIPs as text. Set pay/detected dates to Date; quantity/age to Whole number where applicable; cash columns to Fixed decimal number. Preserve missing fields as null. Use the original class and currency values.
3. Create shared dimensions using the DAX below. Establish one-to-many, single-direction relationships from each dimension to both fact tables (matching the differently named fields). Do not create a many-to-many fact-to-fact relationship.

```dax
Asset Class =
DISTINCT(
    UNION(
        SELECTCOLUMNS('Reconciliation Results', "Asset", 'Reconciliation Results'[asset_type]),
        SELECTCOLUMNS('Exception Queue', "Asset", 'Exception Queue'[Asset Type])
    )
)

Currency =
DISTINCT(
    UNION(
        SELECTCOLUMNS('Reconciliation Results', "Currency", 'Reconciliation Results'[currency]),
        SELECTCOLUMNS('Exception Queue', "Currency", 'Exception Queue'[Currency])
    )
)
```

4. Add the [DAX measures](Measures.dax) individually. Import the [theme](Operations_Theme.json) through View → Themes → Browse for themes. Match Rate uses percentage formatting; cash variance uses two decimals and displays the explicit currency label. Hide the mixed-currency total.
5. Add a calculated age bucket on the Exception Queue table:

```dax
Age Bucket =
SWITCH(TRUE(),
    'Exception Queue'[Age (Days)] <= 1, "0–1 days",
    'Exception Queue'[Age (Days)] <= 3, "2–3 days",
    'Exception Queue'[Age (Days)] <= 5, "4–5 days",
    "6+ days"
)
```

Create a numeric sort column (1–4) and sort Age Bucket by that column.

## Report layout (16:9)

### Page 1 · Control overview

Use a restrained navy header. Place two shared-dimension slicers (asset class and currency) on the right, followed by six cards for records compared, matches, match rate, open exceptions, aged over 3 days, and unassigned open.

| Visual | Field / measure | Design |
| --- | --- | --- |
| Outcomes | Result exception category grouped into Matched / Exception, record count | Doughnut; teal / red |
| Exception drivers | Queue exception category, Queue Records | Horizontal bars sorted descending |
| Cash variance | Currency dimension, Gross Cash Variance (Single Currency), Open Exceptions | Three-row matrix; no combined currency total |
| Daily intake | Detected Date, Priority, Queue Records | Stacked columns |
| Open aging | Age Bucket, Open Exceptions | Column chart; ordered buckets |
| Priority workload | Priority, Open Exceptions | Horizontal bars ordered P1–P4 |

### Page 2 · Exception workbench

Use a table with Exception ID, transaction ID, account, CUSIP, security, asset, category, priority, age, currency, signed variance, owner and status. Add queue-level slicers for priority, category, owner and status. Treat these as investigation filters; do not use them to change the comparison denominator. Distinguish missing owners from assigned owners using an explicit Unassigned label.

### Page 3 · Source comparison

Configure drill-through from Exception ID to the internal and custodian transaction types, pay dates, quantity/face and cash. Show the signed difference, detection date, investigation status and recorded resolution note. Preserve missing source fields as blanks rather than suggesting a zero-valued posting.

## Acceptance checks

- 1,010 comparison records, 940 matched, 93.1% matched at one decimal.
- 70 exceptions, all open and unassigned; 30 aged over three days; 3 P1/P2.
- USD 1,627,346.14; EUR 6,250.82; GBP 74,916.84 gross variance, shown separately.
- Fixed Income filter: 377 comparison records, 20 exceptions.
- Priority P2: 3 exception records.
- A currency card must show blank for multiple currencies rather than add incompatible units.
- Validate all visual interactions, export and drill-through inside Power BI Desktop.

[View the control summary design](../docs/assets/control-summary.png) for visual direction.
