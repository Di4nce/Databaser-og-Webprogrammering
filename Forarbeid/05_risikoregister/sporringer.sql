-- 1. Alle risikoer sortert etter score, høyest først
SELECT tittel, sannsynlighet, konsekvens, score
FROM risikoer
ORDER BY score DESC;

-- 2. De tre risikoene med høyest score
SELECT tittel, score
FROM risikoer
ORDER BY score DESC
LIMIT 3;

-- 3. Antall risikoer per status
SELECT status, COUNT(*) AS antall
FROM risikoer
GROUP BY status;

-- 4. Alle tiltak med tilhørende risiko
SELECT tiltak.tittel AS tiltak, risikoer.tittel AS risiko
FROM tiltak
JOIN risikoer ON tiltak.risiko_id = risikoer.id;

-- 5. Risikoer som mangler tiltak
SELECT risikoer.tittel, risikoer.score
FROM risikoer
LEFT JOIN tiltak ON tiltak.risiko_id = risikoer.id
WHERE tiltak.id IS NULL;
