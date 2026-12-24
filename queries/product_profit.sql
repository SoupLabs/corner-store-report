-- What does each product earn per week once thrown-away food is paid for?
WITH sold AS (
    SELECT item, SUM(price) AS revenue, COUNT(*) AS units
    FROM sales
    GROUP BY item
),
thrown AS (
    SELECT item, SUM(thrown_away) AS units, SUM(made) AS made
    FROM waste
    GROUP BY item
),
weeks AS (
    SELECT COUNT(DISTINCT date) / 7.0 AS n FROM sales
)
SELECT
    item,
    (sold.revenue - sold.units * cost) / n AS profit_before_waste,
    COALESCE(thrown.units, 0) * cost / n AS waste_cost,
    (sold.revenue - (sold.units + COALESCE(thrown.units, 0)) * cost) / n AS profit,
    COALESCE(thrown.units * 1.0 / thrown.made, 0) AS share_thrown
FROM sold
JOIN products USING (item)
LEFT JOIN thrown USING (item)
CROSS JOIN weeks
ORDER BY profit DESC;
