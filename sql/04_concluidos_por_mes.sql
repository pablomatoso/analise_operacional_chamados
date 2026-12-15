USE PortfolioAnaliseOperacional;

-- Cada conclusão conta no mês em que ocorreu, mesmo que a abertura seja anterior.
SELECT
    CAST(DATETRUNC(month, data_conclusao) AS date) AS mes,
    COUNT(data_conclusao) AS chamados_concluidos
FROM dbo.chamados
WHERE data_conclusao >= '20260801'
  AND data_conclusao <  '20261101'
GROUP BY DATETRUNC(month, data_conclusao)
ORDER BY mes;
