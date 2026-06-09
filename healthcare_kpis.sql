-- =============================================================
-- healthcare_kpis.sql
-- Core KPI queries for the Healthcare Analytics Dashboard
-- Compatible with: Snowflake, PostgreSQL, SQL Server
-- =============================================================

-- ---------------------------------------------------------------
-- 1. Monthly Claims Volume & Financials
-- ---------------------------------------------------------------
SELECT
    DATE_TRUNC('month', service_date)   AS month,
    COUNT(claim_id)                      AS total_claims,
    COUNT(DISTINCT member_id)            AS unique_members,
    ROUND(SUM(billed_amount), 2)         AS total_billed,
    ROUND(SUM(allowed_amount), 2)        AS total_allowed,
    ROUND(SUM(paid_amount), 2)           AS total_paid,
    ROUND(AVG(paid_amount), 2)           AS avg_paid_per_claim
FROM claims
WHERE claim_status = 'Approved'
GROUP BY 1
ORDER BY 1;


-- ---------------------------------------------------------------
-- 2. Claim Approval Rate by Plan Type
-- ---------------------------------------------------------------
SELECT
    plan_type,
    COUNT(claim_id)                                              AS total_claims,
    SUM(CASE WHEN claim_status = 'Approved' THEN 1 ELSE 0 END)  AS approved,
    SUM(CASE WHEN claim_status = 'Denied'   THEN 1 ELSE 0 END)  AS denied,
    ROUND(
        100.0 * SUM(CASE WHEN claim_status = 'Approved' THEN 1 ELSE 0 END)
        / COUNT(claim_id), 2
    )                                                            AS approval_rate_pct
FROM claims
GROUP BY 1
ORDER BY approval_rate_pct DESC;


-- ---------------------------------------------------------------
-- 3. Top 10 Diagnoses by Cost
-- ---------------------------------------------------------------
SELECT
    diagnosis_code,
    COUNT(claim_id)               AS claim_count,
    ROUND(SUM(paid_amount), 2)    AS total_paid,
    ROUND(AVG(paid_amount), 2)    AS avg_paid_per_claim,
    SUM(readmission_flag)         AS readmissions
FROM claims
WHERE claim_status = 'Approved'
GROUP BY 1
ORDER BY total_paid DESC
LIMIT 10;


-- ---------------------------------------------------------------
-- 4. Utilization by State
-- ---------------------------------------------------------------
SELECT
    state,
    COUNT(DISTINCT member_id)       AS members,
    COUNT(claim_id)                 AS total_claims,
    ROUND(
        1.0 * COUNT(claim_id) / NULLIF(COUNT(DISTINCT member_id), 0), 2
    )                               AS claims_per_member,
    ROUND(SUM(paid_amount), 2)      AS total_paid
FROM claims
GROUP BY 1
ORDER BY claims_per_member DESC;


-- ---------------------------------------------------------------
-- 5. Readmission Rate by Diagnosis
-- ---------------------------------------------------------------
SELECT
    diagnosis_code,
    COUNT(claim_id)                          AS total_claims,
    SUM(readmission_flag)                    AS readmissions,
    ROUND(
        100.0 * SUM(readmission_flag) / COUNT(claim_id), 2
    )                                        AS readmission_rate_pct
FROM claims
GROUP BY 1
ORDER BY readmission_rate_pct DESC;


-- ---------------------------------------------------------------
-- 6. Provider Performance (Top 20 by Volume)
-- ---------------------------------------------------------------
SELECT
    provider_id,
    COUNT(claim_id)                AS total_claims,
    COUNT(DISTINCT member_id)      AS unique_patients,
    ROUND(SUM(paid_amount), 2)     AS total_paid,
    ROUND(AVG(paid_amount), 2)     AS avg_paid,
    ROUND(
        100.0 * SUM(CASE WHEN claim_status = 'Approved' THEN 1 ELSE 0 END)
        / COUNT(claim_id), 2
    )                              AS approval_rate_pct
FROM claims
GROUP BY 1
ORDER BY total_claims DESC
LIMIT 20;


-- ---------------------------------------------------------------
-- 7. Month-over-Month Cost Trend (Window Function)
-- ---------------------------------------------------------------
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', service_date) AS month,
        ROUND(SUM(paid_amount), 2)         AS total_paid
    FROM claims
    WHERE claim_status = 'Approved'
    GROUP BY 1
)
SELECT
    month,
    total_paid,
    LAG(total_paid) OVER (ORDER BY month)   AS prev_month_paid,
    ROUND(
        100.0 * (total_paid - LAG(total_paid) OVER (ORDER BY month))
        / NULLIF(LAG(total_paid) OVER (ORDER BY month), 0), 2
    )                                        AS mom_change_pct
FROM monthly
ORDER BY month;
