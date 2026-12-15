"""Lê o CSV de chamados simulados e separa registros inconsistentes."""

import csv
from collections import Counter
from datetime import datetime

from gerar_dados import ARQUIVO_CSV, ASSUNTOS_POR_CATEGORIA, CAMPOS_CSV
from gerar_dados import DATA_REFERENCIA, EQUIPES, PRIORIDADES


STATUS_VALIDOS = {"Aberto", "Em atendimento", "Concluído"}
FORMATO_DATA = "%Y-%m-%d %H:%M:%S"


def validar_chamado(chamado, total_por_id):
    """Devolve os problemas encontrados em um chamado."""
    if None in chamado or any(valor is None for valor in chamado.values()):
        return ["Quantidade de campos diferente do cabeçalho"]

    problemas = []
    id_chamado = chamado["id_chamado"].strip()
    if not id_chamado:
        problemas.append("ID vazio")
    elif total_por_id[id_chamado] > 1:
        problemas.append("ID duplicado")

    categoria = chamado["categoria"]
    if categoria not in ASSUNTOS_POR_CATEGORIA:
        problemas.append("Categoria inválida")
    elif chamado["assunto"] not in ASSUNTOS_POR_CATEGORIA[categoria]:
        problemas.append("Assunto fora da categoria")

    if chamado["equipe"] not in EQUIPES:
        problemas.append("Equipe inválida")
    if chamado["prioridade"] not in PRIORIDADES:
        problemas.append("Prioridade inválida")

    status = chamado["status"]
    tem_conclusao = bool(chamado["data_conclusao"].strip())
    if status not in STATUS_VALIDOS:
        problemas.append("Status inválido")
    elif status == "Concluído" and not tem_conclusao:
        problemas.append("Chamado concluído sem data de conclusão")
    elif status != "Concluído" and tem_conclusao:
        problemas.append("Chamado pendente com data de conclusão")

    datas = {}
    for campo in ("data_abertura", "data_conclusao"):
        if campo == "data_conclusao" and not tem_conclusao:
            continue
        try:
            datas[campo] = datetime.strptime(chamado[campo], FORMATO_DATA)
        except ValueError:
            problemas.append(f"{campo} inválida ou vazia")
        else:
            if datas[campo] > DATA_REFERENCIA:
                problemas.append(f"{campo} posterior à data de referência")

    abertura = datas.get("data_abertura")
    conclusao = datas.get("data_conclusao")
    if abertura is not None and conclusao is not None and conclusao < abertura:
        problemas.append("Conclusão anterior à abertura")

    return problemas


def validar_csv(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, strict=True)
        if leitor.fieldnames != CAMPOS_CSV:
            raise ValueError("O cabeçalho do CSV difere do dicionário de dados.")
        registros = list(leitor)

    total_por_id = Counter((r["id_chamado"] or "").strip() for r in registros)
    validos = []
    inconsistencias = []
    for numero, chamado in enumerate(registros, start=1):
        problemas = validar_chamado(chamado, total_por_id)
        if problemas:
            inconsistencias.append((numero, chamado["id_chamado"], problemas))
        else:
            validos.append(chamado)

    return validos, inconsistencias


if __name__ == "__main__":
    try:
        validos, inconsistencias = validar_csv(ARQUIVO_CSV)
    except (OSError, ValueError, csv.Error) as erro:
        raise SystemExit(f"Erro ao ler o CSV: {erro}")

    print("Registros verificados:", len(validos) + len(inconsistencias))
    print("Registros válidos:", len(validos))
    print("Registros inconsistentes:", len(inconsistencias))
    for numero, id_chamado, problemas in inconsistencias:
        print(f"Registro {numero} ({id_chamado}): {', '.join(problemas)}")
    if inconsistencias:
        raise SystemExit(1)
