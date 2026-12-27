-- Each prediction is issued before hour 0 of the target day.
-- Join on calendar keys because some hours have no observation.
SELECT t.day, t.hr, t.weekday, t.workingday, t.holiday, t.bikers,
       MAX(CASE WHEN h.day=t.day-1 THEN h.bikers END) AS yesterday,
       MAX(CASE WHEN h.day=t.day-7 THEN h.bikers END) AS last_week,
       AVG(CASE WHEN h.day>=t.day-7 THEN h.bikers END) AS recent_mean,
       AVG(CASE WHEN h.weekday=t.weekday THEN h.bikers END) AS weekday_mean,
       AVG(CASE WHEN h.workingday=t.workingday THEN h.bikers END) AS work_pattern
FROM rides t
LEFT JOIN rides h ON h.hr=t.hr AND h.day BETWEEN t.day-28 AND t.day-1
WHERE t.day>28
GROUP BY t.day,t.hr
ORDER BY t.day,t.hr;
