-- How many sales does each worker handle per hour, on weekdays and weekends?
WITH hourly AS (
    SELECT weekday, hour, COUNT(*) * 1.0 / COUNT(DISTINCT date) AS sales
    FROM sales
    GROUP BY weekday, hour
)
SELECT
    CASE WHEN weekday >= 5 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    hour,
    AVG(sales) AS sales_per_hour,
    AVG(people) AS people,
    SUM(sales) / SUM(people) AS sales_per_person
FROM hourly
JOIN staff USING (weekday, hour)
GROUP BY day_type, hour
ORDER BY day_type, hour;
