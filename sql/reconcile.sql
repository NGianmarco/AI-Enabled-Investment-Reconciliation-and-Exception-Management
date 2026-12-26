-- Demonstration: independent, reproducible comparison of the synthetic custodial
-- and internal populations. The duplicate guard precedes single-record comparisons.
-- Cash is expressed in exact integer cents by the loader, not floating-point dollars.
-- For duplicate IDs, keep a representative first source row and surface the full count;
-- never sum a repeated transaction into the normal single-record comparison.
WITH internal_ranked AS (
    SELECT *, COUNT(*) OVER (PARTITION BY transaction_id) AS source_count,
           ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY source_row) AS rn
    FROM internal_books
), custodian_ranked AS (
    SELECT *, COUNT(*) OVER (PARTITION BY transaction_id) AS source_count,
           ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY source_row) AS rn
    FROM custodian_records
), ids AS (
    SELECT transaction_id FROM internal_books
    UNION SELECT transaction_id FROM custodian_records
), paired AS (
    SELECT k.transaction_id,
           COALESCE(i.account, c.account) AS account,
           COALESCE(i.cusip, c.cusip) AS cusip,
           COALESCE(i.security_name, c.security_name) AS security_name,
           COALESCE(i.asset_type, c.asset_type) AS asset_type,
           COALESCE(i.currency, c.currency) AS currency,
           i.transaction_type AS internal_type, c.transaction_type AS custodian_type,
           i.pay_date AS internal_pay_date, c.pay_date AS custodian_pay_date,
           i.quantity_face AS internal_quantity, c.quantity_face AS custodian_quantity,
           i.cash_cents AS internal_cash_cents, c.cash_cents AS custodian_cash_cents,
           COALESCE(i.quantity_face, 0) - COALESCE(c.quantity_face, 0) AS quantity_variance,
           COALESCE(i.cash_cents, 0) - COALESCE(c.cash_cents, 0) AS cash_variance_cents,
           COALESCE(i.source_count, 0) AS internal_count,
           COALESCE(c.source_count, 0) AS custodian_count
    FROM ids k
    LEFT JOIN internal_ranked i ON i.transaction_id=k.transaction_id AND i.rn=1
    LEFT JOIN custodian_ranked c ON c.transaction_id=k.transaction_id AND c.rn=1
)
SELECT *,
       CASE
           WHEN internal_count > 1 OR custodian_count > 1 THEN 'Duplicate'
           WHEN internal_count = 0 THEN 'Custodian Only'
           WHEN custodian_count = 0 THEN 'Missing at Custodian'
           WHEN internal_type <> custodian_type THEN 'Transaction Type Difference'
           WHEN internal_pay_date <> custodian_pay_date THEN 'Timing Difference'
           WHEN quantity_variance <> 0 THEN 'Position / Face Difference'
           WHEN cash_variance_cents <> 0 AND internal_type IN ('Interest','Dividend') THEN 'Income Difference'
           WHEN cash_variance_cents <> 0 THEN 'Cash Difference'
           ELSE 'Matched'
       END AS exception_category
FROM paired
ORDER BY transaction_id;
