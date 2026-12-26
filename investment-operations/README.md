# Investment Operations & Portfolio Accounting Control Lab

**Gianmarco Napolitano · Domain knowledge, transaction processing and technical controls**

This companion to the reconciliation workflow demonstrates what happens on both sides of an exception: how an investment event is calculated and processed in an accounting operation, and how an analyst can use data and automation to prevent, detect, investigate and resolve discrepancies.

The scenarios below are independent, entirely synthetic teaching examples (USD unless otherwise indicated). They draw on investment operations experience, not employer data or a production accounting system. The portfolio-monitoring and sleeve examples demonstrate transferable QA skills; they do not represent previous GIPS or UMA implementation experience.

[Scenario inputs](scenarios.json) · [Control outcomes](results/control_results.csv) · [Reproducible calculations](run_controls.py) · [Controlled SQL remediation](#5-data-foundation--controlled-remediation) · [Capability map](capability-map.md)

## The operating lifecycle

| Business process | Technical control |
| --- | --- |
| Validate entitlement, security terms and client/account configuration | Source mapping, reference-data validation, pre-balancing |
| Project the accounting event | Reproducible financial calculation |
| Receive the custodial activity | Batch intake, manifest and duplicate checks |
| Process the event using approved accounting procedures | Comparison of expected versus actual cash, position, carrying value and fee |
| Investigate an exception and determine client impact | SQL queries, work queue, severity and ownership |
| Approve correction, validate and close | Evidence, controlled remediation, audit and reconciliation |

The controls are intentionally seeded with exceptions. The executable test verifies the correct outcome and magnitude for all **18** scenarios: **6 pass, 11 exceptions, 1 blocked**. The distinction between a successful test and an unresolved business exception is deliberate.

---

## 1. Fixed-income event processing

### Case FI-01 · Bond interest and pre-balancing

**Process.** Begin with an interest-bearing security, confirm its face, coupon, day-count convention, record/entitlement dates and payment schedule, then compare the expected coupon with the custodian's actual payment.

| Attribute | Synthetic input / calculation |
| --- | ---: |
| Face | 1,000,000 |
| Annual coupon | 4.50% |
| Regular coupon period | Semiannual; illustrative 180/360 |
| Daily accrual | 125.00 |
| Projected full-period coupon | 22,500.00 |
| Actual custodian receipt | 21,500.00 |
| Receipt minus projection | **−1,000.00** |

**Accounting & operational treatment.** Under the illustrative receivable accounting policy, the cumulative coupon accrual creates a debit to interest receivable and credit to interest income. On receipt, debit cash for the verified 21,500 and clear the equivalent receivable amount; leave the remaining 1,000 under investigation rather than treating it as resolved. Verify the coupon terms, entitlement position, day-count convention, payment timing and feed mappings. Apply any correction only after independent evidence and approval, then reconcile cash, receivable and posting records.

**Technical implementation.** Use face × annual coupon × elapsed days ÷ day-count basis. Independently reconcile full-period interest to the custodian and surface the cash break before approving the event.

### Case FI-02 · Mortgage-backed security factor and paydown

| Attribute | Synthetic input / calculation |
| --- | ---: |
| Original face | 1,000,000 |
| Beginning factor | 0.970000 |
| Beginning current face | 970,000 |
| Ending factor | 0.960000 |
| Ending current face | 960,000 |
| Projected principal distribution | 10,000 |
| Actual custodian principal | 9,000 |
| Principal shortfall | **1,000** |

**Process.** Validate the latest factor and its effective period against the instrument and source records. Derive current face and principal distribution from the factor change. Reconcile the projected principal distribution with the custodial paydown and separately validate any coupon income. Confirm the current face and authorized tax-lot/book-value adjustment. Principal face reduction is not automatically identical to book cost or tax-basis reduction; those follow the appropriate allocation policy. Investigate whether the shortfall is a timing issue, partial distribution, incorrect factor or account entitlement issue before closing.

**Technical implementation.** The control derives previous and ending current face from original face × factor, calculates the principal change, and preserves a separate cash difference. This is a pre-balancing example, not merely a comparison of two previously posted numbers.

### Cases FI-03/FI-04 · Accretion and amortization

Use a simplified regular period with one coupon payment and a supplied periodic effective interest yield. The accounting example uses carrying value, not tax cost basis.

| Measure | Discount bond | Premium bond |
| --- | ---: | ---: |
| Face | 1,000,000 | 1,000,000 |
| Beginning carrying value | 980,000 | 1,020,000 |
| Annual coupon; semiannual payment | 4.00% | 4.00% |
| Cash coupon | 20,000 | 20,000 |
| Periodic effective yield | 2.30% | 1.80% |
| Effective interest income | 22,540 | 18,360 |
| Expected book-value adjustment | **+2,540 accretion** | **−1,640 amortization** |
| System book-value adjustment | +2,400 | −1,640 |
| Adjustment variance (system − expected) | **−140** | 0 |
| Expected ending carrying value | 982,540 | 1,018,360 |

**Process.** Reconcile beginning book value and the effective yield, then independently calculate effective interest and coupon cash. Under the simplified amortized-cost policy, discount accretion increases investment carrying value and interest income; premium amortization decreases carrying value and reduces recognized interest income relative to coupon cash. Verify the system's book adjustment and carrying value before closing the accounting event. Real schedules must also follow instrument-specific accounting conventions, premium/call treatment, rounding and applicable policy.

**Technical implementation.** Compare independently expected book adjustments against the system's daily or period-level accounting output. The discount example flags a 140 difference; the premium example passes.

### Cases FI-05/FI-06 · Full bond maturity

| Attribute | Synthetic input / calculation |
| --- | ---: |
| Face / contractual redemption | 500,000 |
| Carrying value before final accretion | 498,500 |
| Final period accretion | +1,500 |
| Carrying value at redemption | 500,000 |
| Custodian principal received | 500,000 |
| Expected post-maturity open face | 0 |
| System post-maturity face | **500,000 (exception)** |

**Process.** Verify the maturity notice, principal entitlement and final accounting adjustments. Under the illustrated book-value policy, receive principal and derecognize the 500,000 carrying value; no book redemption gain/loss remains after final accretion. Final coupon and tax-lot basis are separate checks. A cash match alone does not establish operational completion: the position should also be closed. Investigate the open lot, duplicate-post prevention, security master lifecycle and downstream GL/client position reconciliation.

**Technical implementation.** Separate cash-receipt and post-event position controls. The principal passes but the position fails, illustrating why operational understanding is essential to control design.

---

## 2. Advisory fee billing & revenue operations

The billing module interprets an illustrative fee agreement as effective-dated configuration, then independently calculates the periodic charge.

### Blended tiered fee calculation

| Billable tier | Rate (annual) | Calculation for a 1,500,000 billable value |
| --- | ---: | ---: |
| First 1,000,000 | 1.00% | 10,000.00 |
| Remaining 500,000 | 0.75% | 3,750.00 |
| Annual fee | | 13,750.00 |
| Quarterly fee (equal quarters) | | **3,437.50** |
| Actual fee billed at flat 1.00% | | 3,750.00 |
| Potential overbilling | | **312.50** |

A blended schedule applies each rate only to its applicable slice of assets, rather than charging the entire balance at a single tier rate. The billing example uses a single stipulated valuation basis and equal monthly/quarterly divisions. An actual agreement may require daily average balances, day-count proration, excluded assets, household aggregation, minimum fees, waivers, partial periods or alternate contractual rules.

### Configuration and billing cycle coverage

| Scenario | Billing arrangement | Expected | Actual | Actual − expected |
| --- | --- | ---: | ---: | ---: |
| FEE-01 | Quarterly arrears · blended · period-end base | 3,437.50 | 3,750.00 | **+312.50** |
| FEE-02 | Monthly advance · blended · period-start base | 1,145.83 | 1,145.83 | 0.00 |
| FEE-03 | Quarterly advance · tiers removed, replacement 0.80% flat · period-start base 1,250,000 | 2,500.00 | 2,968.75 | **+468.75** |
| FEE-04 | Monthly arrears · blended · period-end base 800,000 | 666.67 | 666.67 | 0.00 |

**Operational work.** Verify the adviser-approved fee schedule and its effective dates; reconcile the applicable billable asset base and billing frequency. Check tier setup and tier removals, approved exclusions, fee authorizations, deductions, cash availability and exceptions. Confirm that fee debits and credits/rebills reconcile to client accounting records and relevant settlement output. A client fee deduction generally reduces cash and records the fee/expense or clears an existing payable according to the ledger's accounting policy; adviser revenue recognition is a separate accounting process.

**Technical control.** Run an independent marginal-tier calculation, round at the periodic charge level, compare expected and charged fees, isolate account impacts, and require approval before any refund or rebill. Do not modify the fee schedule because a numerical variance alone appears.

[Fee scenario results](results/control_results.csv) · [Implementation](run_controls.py)

---

## 3. Portfolio performance data quality

### Case PERF-01 · Cash-flow-adjusted time-weighted return

| Event | Portfolio market value |
| --- | ---: |
| Opening valuation | 1,000,000 |
| Before contribution | 1,020,000 |
| External contribution | +100,000 |
| After contribution | 1,120,000 |
| Closing valuation | 1,131,200 |

Subperiod return 1 = 1,020,000 / 1,000,000 − 1 = **2.00%**.  
Subperiod return 2 = 1,131,200 / 1,120,000 − 1 = **1.00%**.  
Linked time-weighted return = (1.02 × 1.01) − 1 = **3.02%**.

An incorrect end-to-start comparison reports 13.12%. The control identifies an overstatement of **1,010 basis points**, above the illustrative 1 bp QA tolerance.

**Investigation.** Trace external cash flow amount, classification and effective timestamp to custodial activity, validate pre-/post-flow valuations, reconcile positions, cash and required pricing, then recompute the affected periods. The same principle supports appropriate linking of daily, monthly, YTD and inception-to-date subperiod returns. It is a QA demonstration, not a claim of GIPS-compliant performance measurement, production methodology or verification.

### Cases PERF-02/PERF-03 · UMA-style sleeve transfer control

| Sleeve | Opening | Pre-transfer valuation | Internal transfer | Closing | Linked return |
| --- | ---: | ---: | ---: | ---: | ---: |
| Equity | 600,000 | 612,000 | −50,000 | 567,620 | 3.02% |
| Fixed income | 400,000 | 404,000 | +50,000 | 458,540 | 2.01% |
| Consolidated account | 1,000,000 | 1,016,000 | **0** | 1,026,160 | **2.616%** |

The transfer changes each sleeve's investable capital but is internal to the overall account. Sleeve-level return calculation accounts for the transfer; consolidated-account return must not classify the internal transfer as external capital. The control verifies that sleeve values add to the account value, then flags a mistakenly reported 50,000 external contribution.

A production UMA implementation also needs manager/sleeve allocation, cash sharing policies, security allocation, corporate action treatment, fee allocation and reconciliation to account-level books. This scenario demonstrates the concepts in a limited example, not prior production UMA administration.

### Case PERF-04 · Missing price

A synthetic position has 1,000 units and a valid prior price of 100, but no current as-of price. A zero current market value is not evidence of a real market loss.

**Process.** Block performance approval, investigate security identifier, valuation date, source batch and corporate actions; obtain an approved current price or use applicable valuation-policy treatment, then rerun the affected calculations. Do not silently substitute zero or the prior price. The lab emits **BLOCKED**, rather than creating a false return.

[Calculated sleeve detail](results/sleeve_return_detail.csv)

---

## 4. Batch data operations, application support and monitoring

The synthetic batch contains four incoming rows against a four-row manifest, yet it contains a duplicate event, an invalid transaction mapping and a missing price. The count control passes; the other controls raise independent exceptions.

| Control | Result | Operational decision |
| --- | --- | --- |
| Source row count | PASS (4 of 4) | Do not conclude completeness from count alone |
| Duplicate source event | EXCEPTION (1 repeated row) | Investigate delivery/replay and deduplicate only under approved rules |
| Incorrect source-code mapping | EXCEPTION (1 distinct event) | Verify effective-dated mapping and impacted accounts |
| Missing price | EXCEPTION (1 event) | Quarantine affected data and validate the price |

A batch monitoring implementation should retain run ID, source file identifier and checksum, expected/actual counts, validation failures, start/end status, affected client records, and linked investigation tickets. Safe self-healing would retry a transient fetch or replay an idempotent batch after checks, **not** independently change accounting entries, prices or fee schedules.

The optional [Jenkinsfile](../Jenkinsfile) invokes snapshot validation and the accounting control lab, and archives their logs. It is a reference pipeline definition, not a deployed Jenkins instance.

## 5. Data foundation & controlled remediation

The runnable [SQL remediation demonstration](remediation_demo.py) isolates three synthetic accounts with an incorrect principal-paydown mapping. A signed-off change request authorizes correction for exactly one in-period event. Two further impacted accounts are held because their approval is pending or the data predates the effective mapping date.

| Step | Control evidence |
| --- | --- |
| Locate impacts | Query affected accounts, event counts, and gross amounts by currency |
| Review the proposed mapping | Validate event ID, account, old/new mapping, effective date and source evidence |
| Approval gate | Only approved and supported matching rows qualify |
| Controlled transaction | Stage the qualifying rows, capture before/after audit evidence, update within one transaction |
| Validation and replay | Confirm no unrelated record changed and repeated execution does not apply a second correction |

**Tactical solution:** correct the one verified event under the approved remediation request.  
**Strategic solution:** fix the effective-dated mapping in the upstream transformation, regression-test representative codes, and review historical impact separately.  
**Risk:** an unrestricted update could misclassify unrelated income and principal events or produce duplicate downstream postings. A production change would require authorization, pre/post evidence, rollback and a controlled reprocessing plan.

[Impact analysis](results/remediation_impact.csv) · [SQL script](sql/controlled_remediation.sql) · [Audit evidence](results/remediation_audit.csv) · [Post-change state](results/remediation_after.csv)

All execution is against an in-memory synthetic database; neither the source CSVs nor a real accounting system is modified.

## 6. Reproduce the controls

From the repository root, use Python 3 (standard library only).

```bash
python investment-operations/run_controls.py
python investment-operations/remediation_demo.py
```

The first script independently computes 18 control outcomes and asserts all expected values and statuses. The second verifies account-level impact, approval scoping, audit capture and replay safety. Both export supporting evidence in the `results/` folder.

## References and assumptions

- [CFA Institute GIPS handbook for firms](https://www.gipsstandards.org/standards/gips-standards-for-firms/gips-standards-handbook-for-firms/) — contextual reference for portfolio valuation and cash-flow-adjusted return methodology; this lab is not a GIPS compliance representation.
- [GIPS Q&A on segment transfers](https://www.gipsstandards.org/qadatabase/4807/) — context for distinctions between account-level and segment-level external cash flows.
- [SEC Investor.gov: investment advisers](https://www.investor.gov/introduction-investing/getting-started/working-investment-professional/investment-advisers) — context for asset-based advisory billing and consulting the actual adviser agreement.
- All accounting and fee assumptions are specified for the synthetic scenarios. Actual postings, valuation policy, cost basis and advisory billing depend on the governing instrument, agreement, accounting policies and controls.
