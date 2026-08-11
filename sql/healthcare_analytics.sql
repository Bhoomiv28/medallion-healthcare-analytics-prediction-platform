-- ============================================================
-- HEALTHCARE ANALYTICS PLATFORM
-- SQL ANALYTICS
-- ============================================================


-- ============================================================
-- 1. BASIC DATA OVERVIEW
-- ============================================================

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT admission_type) AS admission_types,
    AVG(age) AS average_age,
    AVG(heart_rate) AS average_heart_rate,
    AVG(spo2_pct) AS average_spo2
FROM patient_vitals;


-- ============================================================
-- 2. HIGH-RISK RECORDS
-- ============================================================

SELECT
    hour_from_admission,
    heart_rate,
    respiratory_rate,
    spo2_pct,
    lactate,
    creatinine,
    crp_level,
    sepsis_risk_score,
    deterioration_next_12h
FROM patient_vitals
WHERE sepsis_risk_score >= 0.70
ORDER BY sepsis_risk_score DESC;


-- ============================================================
-- 3. DETERIORATION RATE
-- ============================================================

SELECT
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN deterioration_next_12h = 1 THEN 1
            ELSE 0
        END
    ) AS deterioration_records,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN deterioration_next_12h = 1 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS deterioration_rate_percent
FROM patient_vitals;


-- ============================================================
-- 4. RISK BY ADMISSION TYPE
-- ============================================================

SELECT
    admission_type,
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN deterioration_next_12h = 1 THEN 1
            ELSE 0
        END
    ) AS deterioration_records,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN deterioration_next_12h = 1 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS deterioration_rate_percent
FROM patient_vitals
GROUP BY admission_type
ORDER BY deterioration_rate_percent DESC;


-- ============================================================
-- 5. AGE GROUP ANALYSIS
-- ============================================================

SELECT
    CASE
        WHEN age < 18 THEN '0-17'
        WHEN age BETWEEN 18 AND 39 THEN '18-39'
        WHEN age BETWEEN 40 AND 59 THEN '40-59'
        WHEN age BETWEEN 60 AND 79 THEN '60-79'
        ELSE '80+'
    END AS age_group,

    COUNT(*) AS total_records,

    SUM(
        CASE
            WHEN deterioration_next_12h = 1 THEN 1
            ELSE 0
        END
    ) AS deterioration_records

FROM patient_vitals

GROUP BY
    CASE
        WHEN age < 18 THEN '0-17'
        WHEN age BETWEEN 18 AND 39 THEN '18-39'
        WHEN age BETWEEN 40 AND 59 THEN '40-59'
        WHEN age BETWEEN 60 AND 79 THEN '60-79'
        ELSE '80+'
    END

ORDER BY deterioration_records DESC;


-- ============================================================
-- 6. OXYGEN DEVICE ANALYSIS
-- ============================================================

SELECT
    oxygen_device,
    COUNT(*) AS total_records,
    ROUND(AVG(spo2_pct), 2) AS avg_spo2,
    ROUND(AVG(oxygen_flow), 2) AS avg_oxygen_flow,

    SUM(
        CASE
            WHEN deterioration_next_12h = 1 THEN 1
            ELSE 0
        END
    ) AS deterioration_records

FROM patient_vitals

GROUP BY oxygen_device

ORDER BY deterioration_records DESC;


-- ============================================================
-- 7. VITAL SIGN ANALYSIS
-- ============================================================

SELECT
    ROUND(AVG(heart_rate), 2) AS avg_heart_rate,
    ROUND(AVG(respiratory_rate), 2) AS avg_respiratory_rate,
    ROUND(AVG(spo2_pct), 2) AS avg_spo2,
    ROUND(AVG(temperature_c), 2) AS avg_temperature,
    ROUND(AVG(systolic_bp), 2) AS avg_systolic_bp,
    ROUND(AVG(diastolic_bp), 2) AS avg_diastolic_bp
FROM patient_vitals;


-- ============================================================
-- 8. CTE — HIGH-RISK ANALYSIS
-- ============================================================

WITH risk_analysis AS (

    SELECT
        *,
        CASE
            WHEN sepsis_risk_score >= 0.70
                THEN 'HIGH'
            WHEN sepsis_risk_score >= 0.40
                THEN 'MEDIUM'
            ELSE 'LOW'
        END AS calculated_risk

    FROM patient_vitals
)

SELECT
    calculated_risk,
    COUNT(*) AS record_count,

    SUM(
        CASE
            WHEN deterioration_next_12h = 1 THEN 1
            ELSE 0
        END
    ) AS deterioration_count

FROM risk_analysis

GROUP BY calculated_risk

ORDER BY record_count DESC;


-- ============================================================
-- 9. WINDOW FUNCTION — RANK HIGH-RISK RECORDS
-- ============================================================

SELECT
    hour_from_admission,
    sepsis_risk_score,
    lactate,
    spo2_pct,
    deterioration_next_12h,

    RANK() OVER (
        ORDER BY sepsis_risk_score DESC
    ) AS risk_rank

FROM patient_vitals

ORDER BY risk_rank
LIMIT 20;


-- ============================================================
-- 10. WINDOW FUNCTION — PATIENT-HOUR TREND
-- ============================================================

SELECT
    hour_from_admission,

    ROUND(
        AVG(heart_rate) OVER (
            ORDER BY hour_from_admission
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_avg_heart_rate,

    ROUND(
        AVG(spo2_pct) OVER (
            ORDER BY hour_from_admission
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_avg_spo2

FROM patient_vitals

ORDER BY hour_from_admission;


-- ============================================================
-- 11. DETERIORATION BY RISK LEVEL
-- ============================================================

SELECT
    CASE
        WHEN sepsis_risk_score >= 0.70 THEN 'HIGH'
        WHEN sepsis_risk_score >= 0.40 THEN 'MEDIUM'
        ELSE 'LOW'
    END AS risk_level,

    COUNT(*) AS total_records,

    SUM(
        CASE
            WHEN deterioration_next_12h = 1 THEN 1
            ELSE 0
        END
    ) AS deterioration_records

FROM patient_vitals

GROUP BY
    CASE
        WHEN sepsis_risk_score >= 0.70 THEN 'HIGH'
        WHEN sepsis_risk_score >= 0.40 THEN 'MEDIUM'
        ELSE 'LOW'
    END

ORDER BY deterioration_records DESC;


-- ============================================================
-- 12. CLINICAL EXTREME VALUES
-- ============================================================

SELECT
    COUNT(*) AS critical_records

FROM patient_vitals

WHERE
    spo2_pct < 90
    OR heart_rate > 120
    OR heart_rate < 50
    OR respiratory_rate > 30
    OR lactate > 2.0;