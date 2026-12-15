# Análise operacional de chamados

Este projeto nasceu de uma necessidade prática: entender quando uma fila de atendimento está crescendo e identificar quais chamados precisam de atenção primeiro. Para explorar essas perguntas, simulei uma operação de suporte a software entre agosto e outubro de 2026. Os **dados simulados** foram gerados e preparados com Python, analisados no SQL Server e reunidos em um relatório interativo no Power BI.

![Dashboard com indicadores de chamados, evolução mensal e filtros por equipe, prioridade e categoria](powerbi/dashboard_portfolio.png)

[Abrir o relatório no Power BI Desktop](powerbi/analise_operacional_portfolio.pbix) · [Explorar as consultas SQL](sql/) · [Ver o código Python](python/)

## O que a análise mostra

| Mês | Fila inicial | Recebidos | Concluídos | Fila final | Concluídos no prazo |
|---|---:|---:|---:|---:|---:|
| Agosto | 30 | 250 | 230 | 50 | 46,52% |
| Setembro | 50 | 300 | 306 | 44 | 45,42% |
| Outubro | 44 | 350 | 327 | 67 | 53,82% |

- **A fila caiu em setembro mesmo com mais entradas.** O mês recebeu 300 chamados e concluiu 306. Assim, a fila caiu de 50 para 44.
- **Outubro teve o maior percentual de conclusão no prazo e a maior fila final do recorte.** Os indicadores medem partes diferentes da operação. O percentual considera os chamados encerrados. A fila mostra quem seguia em aberto no fechamento.
- **Priorizar apenas pelo tamanho da fila daria outra leitura.** No fim de outubro, 27 dos 67 pendentes já estavam vencidos. A prioridade Alta concentrava 14 vencidos, enquanto a Média tinha mais pendentes no total (28).

A base contém **930 chamados**: 30 da fila inicial, abertos em julho, mais 900 recebidos no período. Entre os 863 concluídos, **422 terminaram no prazo (48,90%)**. Esse percentual usa a divisão dos totais do período.

## Como foi construído

1. **Python.** Gera registros com semente fixa, valida IDs, datas, categorias e estados, calcula horas úteis e acrescenta os indicadores de prazo.
2. **SQL Server.** Carrega o CSV preparado e calcula os volumes, a fila mensal, a taxa de conclusão no prazo, os pendentes vencidos e o tempo médio de resolução por equipe e prioridade.
3. **Power BI.** Usa o mesmo calendário para comparar recebidos por data de abertura e concluídos por data de conclusão. Os cartões e gráficos respondem aos filtros por equipe, prioridade e categoria.

## Dados e regras

| Grupo | Campos |
|---|---|
| Identificação | `id_chamado`, `assunto`, `categoria` |
| Datas | `data_abertura`, `data_conclusao` |
| Classificação | `equipe`, `prioridade`, `status` |
| Campos calculados | `prazo_horas_uteis`, `horas_uteis_resolucao`, `horas_uteis_pendente`, `concluido_no_prazo`, `pendente_vencido` |

O expediente simulado vai de segunda a sexta, das 9h às 18h, no horário de Brasília. Os prazos são de 16 horas úteis para prioridade Alta, 32 para Média e 48 para Baixa. Conclusões no instante do limite contam como dentro do prazo. Para pendentes, o cálculo usa a referência de 31/10/2026 às 23h59. No CSV preparado, os indicadores binários usam 1 ou 0 e ficam vazios quando não se aplicam.

O aumento de novos chamados foi definido na geração. As durações e as equipes são artificiais. O calendário simplifica a operação ao desconsiderar feriados, pausas, cancelamentos e reaberturas. Os resultados mostram como interpretar os indicadores em uma simulação e não permitem avaliar uma operação real.

## Como reproduzir

Ambiente usado no projeto: Python 3.14, SQL Server 2025 com autenticação do Windows e Power BI Desktop. As etapas em Python usam a biblioteca padrão.

### 1. Gerar, validar e preparar

Execute no PowerShell, na raiz do repositório.

```powershell
py -3.14 .\python\gerar_dados.py
py -3.14 .\python\validar_dados.py
py -3.14 .\python\preparar_dados.py
```

A validação deve mostrar **930 registros válidos e 0 inconsistências**. Os CSVs também estão disponíveis na pasta [dados](dados/).

### 2. Carregar e consultar no SQL Server

O exemplo usa uma instância local e o utilitário `sqlcmd`. A conta usada precisa ter permissão para criar a base `PortfolioAnaliseOperacional` e carregar os dados. O SQL Server precisa conseguir ler o caminho do CSV.

```powershell
$env:ChamadosCsvSql = (Resolve-Path -LiteralPath '.\dados\chamados_preparados.csv').Path.Replace("'", "''")
sqlcmd -S localhost -E -C -b -l 5 -f 65001 -i '.\sql\01_carregar_chamados.sql'
```

O script carrega apenas uma tabela vazia. Para conferir os resultados, abra as consultas de `02` a `08` no SSMS e execute cada uma com **F5**.

### 3. Explorar o relatório

Abra [o arquivo PBIX](powerbi/analise_operacional_portfolio.pbix) no Power BI Desktop. A cópia das 930 linhas está no modelo importado. Para atualizar a fonte, a tabela `dbo.chamados` precisa estar acessível no banco local `PortfolioAnaliseOperacional`. A imagem acima permite ver o resultado também pelo navegador.
