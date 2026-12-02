-- ==================================================
-- Gold Layer - Nightly Occupancy Reporting Table
-- ==================================================

CREATE OR REPLACE TABLE nightly_occupancy AS

SELECT
    v.site_id,
    s.site_name,

    DATE(v.check_in) AS occupancy_date,

    COUNT(DISTINCT v.bed_number)
        AS beds_occupied,

    MAX(s.bed_capacity)
        AS bed_capacity,

    ROUND(
        COUNT(DISTINCT v.bed_number) * 100.0
        / MAX(s.bed_capacity),
        2
    ) AS occupancy_rate,

    COUNT(DISTINCT v.member_id)
        AS unique_members

FROM silver_visits v

INNER JOIN silver_sites s
    ON v.site_id = s.site_id

WHERE s.bed_capacity > 0

GROUP BY
    v.site_id,
    s.site_name,
    DATE(v.check_in);

-- Validation Query

SELECT *
FROM nightly_occupancy
LIMIT 20;