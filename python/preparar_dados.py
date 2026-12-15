"""Calcula prazos e durações a partir dos chamados validados."""

import csv
from datetime import datetime

from calendario_util import horas_uteis_entre
from gerar_dados import ARQUIVO_CSV, CAMPOS_CSV, DATA_REFERENCIA, exportar_csv
from validar_dados import FORMATO_DATA, validar_csv


PRAZOS_POR_PRIORIDADE = {"Alta": 16, "Média": 32, "Baixa": 48}
ARQUIVO_PREPARADO = ARQUIVO_CSV.with_name("chamados_preparados.csv")
CAMPOS_PREPARADOS = CAMPOS_CSV + [
    "prazo_horas_uteis",
    "horas_uteis_resolucao",
    "horas_uteis_pendente",
    "concluido_no_prazo",
    "pendente_vencido",
]


def preparar_chamado(chamado):
    """Acrescenta duração e indicador de prazo conforme o status."""
    abertura = datetime.strptime(chamado["data_abertura"], FORMATO_DATA)
    prazo = PRAZOS_POR_PRIORIDADE[chamado["prioridade"]]
    preparado = dict(chamado)
    preparado.update(
        prazo_horas_uteis=prazo,
        horas_uteis_resolucao=None,
        horas_uteis_pendente=None,
        concluido_no_prazo=None,
        pendente_vencido=None,
    )

    if chamado["status"] == "Concluído":
        fim = datetime.strptime(chamado["data_conclusao"], FORMATO_DATA)
        horas = horas_uteis_entre(abertura, fim)
        preparado["horas_uteis_resolucao"] = horas
        preparado["concluido_no_prazo"] = int(horas <= prazo)
    else:
        horas = horas_uteis_entre(abertura, DATA_REFERENCIA)
        preparado["horas_uteis_pendente"] = horas
        preparado["pendente_vencido"] = int(horas > prazo)
    return preparado


if __name__ == "__main__":
    try:
        validos, inconsistencias = validar_csv(ARQUIVO_CSV)
        preparados = [preparar_chamado(chamado) for chamado in validos]
        exportar_csv(preparados, ARQUIVO_PREPARADO, campos=CAMPOS_PREPARADOS)
    except (OSError, ValueError, csv.Error) as erro:
        raise SystemExit(f"Erro ao preparar os dados: {erro}")

    print("Registros preparados:", len(preparados))
    print("Registros inconsistentes excluídos:", len(inconsistencias))
    print("Arquivo preparado:", ARQUIVO_PREPARADO)
