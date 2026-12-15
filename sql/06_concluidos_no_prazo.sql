USE PortfolioAnaliseOperacional;

WITH contagens AS (
    SELECT
        calendario.mes,
        COUNT(c.data_conclusao) AS concluidos,
        COUNT(CASE WHEN c.concluido_no_prazo = 1 THEN 1 END) AS no_prazo
    FROM (VALUES
        (DATEFROMPARTS(2026, 8, 1)),
        (DATEFROMPARTS(2026, 9, 1)),
        (DATEFROMPARTS(2026, 10, 1))
    ) AS calendario(mes)
    LEFT JOIN dbo.chamados AS c
        ON c.data_conclusao >= calendario.mes
       AND c.data_conclusao < DATEADD(month, 1, calendario.mes)
    GROUP BY calendario.mes
)
SELECT
    mes,
    concluidos,
    no_prazo,
    concluidos - no_prazo AS fora_do_prazo,
    CAST(100.0 * no_prazo / NULLIF(concluidos, 0) AS decimal(5, 2)) AS percentual_no_prazo
FROM contagens
ORDER BY mes;
