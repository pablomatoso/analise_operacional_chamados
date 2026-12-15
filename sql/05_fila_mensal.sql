USE PortfolioAnaliseOperacional;

-- Cada mês vai do seu primeiro dia até o início do mês seguinte.
WITH meses AS (
    SELECT
        mes,
        DATEADD(month, 1, mes) AS mes_seguinte
    FROM (VALUES
        (DATEFROMPARTS(2026, 8, 1)),
        (DATEFROMPARTS(2026, 9, 1)),
        (DATEFROMPARTS(2026, 10, 1))
    ) AS calendario(mes)
),
contagens AS (
    SELECT
        m.mes,
        COUNT(CASE
            WHEN c.data_abertura < m.mes
             AND (c.data_conclusao IS NULL OR c.data_conclusao >= m.mes)
            THEN 1
        END) AS fila_inicial,
        COUNT(CASE
            WHEN c.data_abertura >= m.mes THEN 1
        END) AS recebidos,
        COUNT(CASE
            WHEN c.data_conclusao >= m.mes
             AND c.data_conclusao < m.mes_seguinte
            THEN 1
        END) AS concluidos
    FROM meses AS m
    LEFT JOIN dbo.chamados AS c ON c.data_abertura < m.mes_seguinte
    GROUP BY m.mes
)
SELECT
    mes,
    fila_inicial,
    recebidos,
    concluidos,
    fila_inicial + recebidos - concluidos AS fila_final
FROM contagens
ORDER BY mes;
