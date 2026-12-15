USE PortfolioAnaliseOperacional;

-- Cada abertura conta como um chamado recebido no respectivo mês.
SELECT
    CAST(DATETRUNC(month, data_abertura) AS date) AS mes,
    COUNT(*) AS chamados_recebidos
FROM dbo.chamados
WHERE data_abertura >= '20260801'
  AND data_abertura <  '20261101'
GROUP BY DATETRUNC(month, data_abertura)
ORDER BY mes;
