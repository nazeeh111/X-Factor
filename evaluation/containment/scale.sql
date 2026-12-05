WITH readings(mg) AS (VALUES (?2), (?3), (?4), (?5), (?6))
SELECT sum((mg - ?1) * (mg - ?1)) FROM readings
