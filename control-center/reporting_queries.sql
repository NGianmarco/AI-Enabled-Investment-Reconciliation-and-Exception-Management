-- Portfolio operations read-only reporting pack.
-- Tables are CSV equivalents in results/, loaded as text for this local SQLite example.
-- These SELECTs are also suitable starting points for a Redash view after data-source
-- provisioning (verify numeric casts, schema qualification and dialect on target database).

-- name: projection_status
SELECT status, COUNT(*) AS events, COUNT(DISTINCT account) AS accounts
FROM projection_after GROUP BY status ORDER BY status;

-- name: client_impact
SELECT security, COUNT(DISTINCT account) AS affected_accounts, COUNT(*) AS affected_events,
       SUM(CASE WHEN status='MATCHED' THEN 1 ELSE 0 END) AS resolved_events
FROM projection_after WHERE baseline_status!='MATCHED'
GROUP BY security ORDER BY security;

-- name: payment_calendar
SELECT pay_date,
       SUM(CASE WHEN kind IN ('Maturity principal','Principal paydown') THEN 0
                ELSE CAST(projected AS NUMERIC) END) AS projected_income,
       SUM(CASE WHEN kind IN ('Maturity principal','Principal paydown') THEN CAST(projected AS NUMERIC)
                ELSE 0 END) AS projected_principal
FROM projection_after WHERE projected IS NOT NULL AND projected!=''
GROUP BY pay_date ORDER BY pay_date;

-- name: outstanding_investigation
SELECT event, account, security, kind, pay_date, projected, custodian, variance, status, reason
FROM projection_after WHERE status!='MATCHED' ORDER BY pay_date, event;

-- name: approval_audit
SELECT request, security, field, before, after, effective_date, evidence, reviewer,
       impacted_accounts
FROM reference_audit ORDER BY request;

-- name: balance_exceptions
SELECT account, security, control, expected, observed, variance, unit, status
FROM daily_balancing WHERE status!='MATCHED' ORDER BY account, control;

-- name: performance_discrepancies
SELECT period, start, "end", expected_pct, reported_pct, variance_bp, status
FROM performance_periods WHERE status!='MATCHED';

-- name: migration_exceptions
SELECT account, external_id, security, units, legacy_market_value, target_market_value, variance, status
FROM migration_controls WHERE status!='MATCHED';
