-- If fewer were made each day, how often would each product have sold out?
-- Sold is what was made minus what was thrown away.
SELECT item, date, made, made - thrown_away AS sold
FROM waste
ORDER BY item, sold;
