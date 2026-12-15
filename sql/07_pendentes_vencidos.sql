USE PortfolioAnaliseOperacional;

-- A base preparada representa a situação em 31/10/2026 às 23h59.
SELECT
    prioridade,
    COUNT(*) AS pendentes,
    COUNT(CASE WHEN pendente_vencido = 1 THEN 1 END) AS vencidos,
    COUNT(CASE WHEN pendente_vencido = 0 THEN 1 END) AS ainda_no_prazo
FROM dbo.chamados
WHERE data_conclusao IS NULL
GROUP BY prioridade
ORDER BY MIN(prazo_horas_uteis);
