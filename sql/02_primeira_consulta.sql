USE PortfolioAnaliseOperacional;

-- COUNT(*) conta linhas. COUNT(coluna) conta valores preenchidos.
SELECT
    COUNT(*) AS total_chamados,
    COUNT(data_conclusao) AS chamados_concluidos,
    COUNT(*) - COUNT(data_conclusao) AS chamados_pendentes
FROM dbo.chamados;
