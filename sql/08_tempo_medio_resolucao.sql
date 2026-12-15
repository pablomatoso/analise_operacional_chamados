USE PortfolioAnaliseOperacional;

SELECT
    equipe,
    prioridade,
    COUNT(*) AS chamados_concluidos,
    CAST(AVG(horas_uteis_resolucao) AS decimal(10, 2)) AS tempo_medio_horas_uteis
FROM dbo.chamados
WHERE data_conclusao >= '20260801'
  AND data_conclusao <  '20261101'
GROUP BY equipe, prioridade
ORDER BY tempo_medio_horas_uteis DESC, equipe, prioridade;
