-- Defina a variável de ambiente ChamadosCsvSql antes de executar com sqlcmd.
IF DB_ID(N'PortfolioAnaliseOperacional') IS NULL
    CREATE DATABASE PortfolioAnaliseOperacional;
GO

USE PortfolioAnaliseOperacional;
GO

SET XACT_ABORT ON;
SET NOCOUNT ON;
BEGIN TRANSACTION;

IF OBJECT_ID(N'dbo.chamados', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.chamados (
        id_chamado VARCHAR(12) NOT NULL PRIMARY KEY,
        assunto NVARCHAR(120) NOT NULL,
        categoria NVARCHAR(40) NOT NULL,
        data_abertura DATETIME2(0) NOT NULL,
        data_conclusao DATETIME2(0) NULL,
        equipe NVARCHAR(30) NOT NULL,
        prioridade NVARCHAR(12) NOT NULL,
        status NVARCHAR(20) NOT NULL,
        prazo_horas_uteis INT NOT NULL,
        horas_uteis_resolucao DECIMAL(16, 8) NULL,
        horas_uteis_pendente DECIMAL(16, 8) NULL,
        concluido_no_prazo BIT NULL,
        pendente_vencido BIT NULL
    );
END;

IF EXISTS (SELECT 1 FROM dbo.chamados)
BEGIN
    PRINT N'A tabela já contém dados. Carga dispensada.';
END
ELSE
BEGIN
    BULK INSERT dbo.chamados
    FROM '$(ChamadosCsvSql)'
    WITH (
        FORMAT = 'CSV',
        FIRSTROW = 2,
        CODEPAGE = '65001',
        KEEPNULLS,
        MAXERRORS = 0
    );
END;

COMMIT TRANSACTION;

SELECT COUNT(*) AS total_chamados FROM dbo.chamados;
