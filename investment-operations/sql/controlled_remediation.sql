-- Synthetic transaction mapping correction, exercised only in an in-memory SQLite database.
-- Stage exact approved rows, preserve evidence and before/after state, then update from
-- the current transaction's stage. A prior audit record prevents replay of that change.
BEGIN IMMEDIATE;
CREATE TEMP TABLE remediation_stage AS
SELECT a.change_id, p.event_id, p.account, p.mapped_type AS old_mapping,
       a.new_mapping, a.evidence, a.approved_by
FROM approved_change a
JOIN portfolio_events p ON p.event_id = a.event_id AND p.account = a.account
WHERE a.approval_status = 'APPROVED'
  AND a.evidence IS NOT NULL AND LENGTH(TRIM(a.evidence)) > 0
  AND a.approved_by IS NOT NULL AND LENGTH(TRIM(a.approved_by)) > 0
  AND p.source_code = a.source_code
  AND p.mapped_type = a.old_mapping
  AND p.event_date >= a.effective_from
  AND NOT EXISTS (
      SELECT 1 FROM remediation_audit prior
      WHERE prior.change_id = a.change_id AND prior.event_id = p.event_id
  );

INSERT INTO remediation_audit (change_id, event_id, account, old_mapping, new_mapping, evidence, approved_by)
SELECT change_id, event_id, account, old_mapping, new_mapping, evidence, approved_by
FROM remediation_stage;

UPDATE portfolio_events
SET mapped_type = (
    SELECT s.new_mapping FROM remediation_stage s
    WHERE s.event_id = portfolio_events.event_id AND s.account = portfolio_events.account
)
WHERE EXISTS (
    SELECT 1 FROM remediation_stage s
    WHERE s.event_id = portfolio_events.event_id AND s.account = portfolio_events.account
      AND s.old_mapping = portfolio_events.mapped_type
);
DROP TABLE remediation_stage;
COMMIT;
