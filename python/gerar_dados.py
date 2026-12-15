"""Gera os chamados fictícios e exporta a base em CSV."""

import csv
import random
from calendar import monthrange
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

from calendario_util import fim_atendimento, inicio_atendimento, somar_horas_uteis


# Configurações aprovadas para a simulação.
SEMENTE = 42
FILA_INICIAL = 30
INICIO_ANALISE = date(2026, 8, 1)
INICIO_EXPEDIENTE_AGOSTO = datetime.combine(date(2026, 8, 3), inicio_atendimento)
NOVOS_POR_MES = {"2026-08": 250, "2026-09": 300, "2026-10": 350}
DATA_REFERENCIA = datetime(2026, 10, 31, 23, 59)
ARQUIVO_CSV = Path(__file__).resolve().parents[1] / "dados" / "chamados_simulados.csv"
CAMPOS_CSV = [
    "id_chamado", "assunto", "categoria", "data_abertura",
    "data_conclusao", "equipe", "prioridade", "status",
]

# Cada peso corresponde à prioridade que ocupa a mesma posição na lista.
PRIORIDADES = ["Alta", "Média", "Baixa"]
PESOS_PRIORIDADES = [20, 40, 40]
EQUIPES = ["Equipe A", "Equipe B"]
ASSUNTOS_POR_CATEGORIA = {
    "Acesso": ["Usuário bloqueado", "Erro ao redefinir senha"],
    "Cadastros": ["Erro ao cadastrar cliente", "Dados do cadastro não salvam"],
    "Relatórios": ["Erro ao exportar relatório", "Filtro do relatório não funciona"],
    "Integrações": ["Falha na sincronização de pedidos", "Integração não recebe atualizações"],
    "Desempenho": ["Sistema lento ao carregar a página", "Tela demora para responder"],
}


def sortear_abertura(ano, mes, sorteador):
    """Sorteia um dia útil e um minuto dentro do expediente."""
    ultimo_dia = monthrange(ano, mes)[1]
    dias_uteis = []
    for numero_dia in range(1, ultimo_dia + 1):
        dia = date(ano, mes, numero_dia)
        if dia.weekday() < 5:
            dias_uteis.append(dia)

    dia_escolhido = sorteador.choice(dias_uteis)
    inicio = datetime.combine(dia_escolhido, inicio_atendimento)
    fim = datetime.combine(dia_escolhido, fim_atendimento)
    minutos_de_expediente = int((fim - inicio).total_seconds() // 60)
    minuto_sorteado = sorteador.randrange(minutos_de_expediente)
    return inicio + timedelta(minutes=minuto_sorteado)


def montar_chamado(
    id_chamado, assunto, categoria, abertura, equipe, prioridade, duracao,
    *, inicio_contagem=None,
):
    """Monta um registro fictício com o estado na data de referência."""
    ponto_de_partida = abertura if inicio_contagem is None else inicio_contagem
    conclusao_potencial = somar_horas_uteis(ponto_de_partida, duracao)

    if conclusao_potencial <= DATA_REFERENCIA:
        data_conclusao = conclusao_potencial
        status = "Concluído"
    else:
        data_conclusao = None
        status = "Em atendimento"

    return {
        "id_chamado": id_chamado,
        "assunto": assunto,
        "categoria": categoria,
        "data_abertura": abertura,
        "data_conclusao": data_conclusao,
        "equipe": equipe,
        "prioridade": prioridade,
        "status": status,
    }


def sortear_chamado_novo(id_chamado, ano, mes, sorteador):
    """Sorteia os dados de um chamado novo e monta seu registro."""
    abertura = sortear_abertura(ano, mes, sorteador)
    return sortear_chamado(id_chamado, abertura, sorteador)


def sortear_chamado(id_chamado, abertura, sorteador, *, inicio_contagem=None):
    """Aplica os mesmos sorteios aos chamados novos e aos da fila inicial."""
    categoria = sorteador.choice(list(ASSUNTOS_POR_CATEGORIA))
    assunto = sorteador.choice(ASSUNTOS_POR_CATEGORIA[categoria])
    equipe = sorteador.choice(EQUIPES)
    prioridade = sorteador.choices(PRIORIDADES, weights=PESOS_PRIORIDADES, k=1)[0]
    duracao = sorteador.randint(1, 72)

    chamado = montar_chamado(
        id_chamado, assunto, categoria, abertura, equipe, prioridade, duracao,
        inicio_contagem=inicio_contagem,
    )
    if chamado["data_conclusao"] is None:
        chamado["status"] = sorteador.choice(["Aberto", "Em atendimento"])
    return chamado


def gerar_chamados():
    """Monta primeiro a fila inicial e depois os novos chamados de cada mês."""
    sorteador = random.Random(SEMENTE)
    chamados = []

    for _ in range(FILA_INICIAL):
        id_chamado = f"CH{len(chamados) + 1:04d}"
        abertura = sortear_abertura(2026, 7, sorteador)
        chamado = sortear_chamado(
            id_chamado, abertura, sorteador, inicio_contagem=INICIO_EXPEDIENTE_AGOSTO
        )
        chamados.append(chamado)

    for ano_mes, quantidade in NOVOS_POR_MES.items():
        ano, mes = map(int, ano_mes.split("-"))
        for _ in range(quantidade):
            id_chamado = f"CH{len(chamados) + 1:04d}"
            chamados.append(sortear_chamado_novo(id_chamado, ano, mes, sorteador))

    return chamados


def exportar_csv(chamados, caminho, *, campos=CAMPOS_CSV):
    """Escreve o cabeçalho e os registros em um CSV com codificação UTF-8."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(chamados)


if __name__ == "__main__":
    chamados = gerar_chamados()
    exportar_csv(chamados, ARQUIVO_CSV)
    fila_inicial = 0
    novos_por_mes = Counter()
    for chamado in chamados:
        abertura = chamado["data_abertura"]
        if abertura.date() < INICIO_ANALISE:
            fila_inicial += 1
        else:
            novos_por_mes[abertura.strftime("%Y-%m")] += 1

    print("Simulação de chamados")
    print("Fila inicial:", fila_inicial)
    for mes, quantidade in sorted(novos_por_mes.items()):
        print(f"Novos em {mes}: {quantidade}")
    print("Total exportado:", len(chamados))
    print("Arquivo CSV:", ARQUIVO_CSV)
    print("Primeiro chamado da fila inicial:", chamados[0])
    print("Primeiro chamado novo:", chamados[fila_inicial])
