"""Exemplo didático de calendário e duração em horas úteis."""

from datetime import datetime, time, timedelta

inicio_atendimento = time(9, 0)
fim_atendimento = time(18, 0)


def _duracao_util_no_dia(abertura, conclusao):
    """Calcula a duração útil entre dois horários da mesma data."""
    dia = abertura.date()
    if conclusao.date() != dia or conclusao < abertura:
        raise ValueError("Use a mesma data e uma conclusão igual ou posterior à abertura.")

    if abertura.weekday() >= 5:
        return timedelta(0)

    inicio_do_expediente = datetime.combine(dia, inicio_atendimento)
    fim_do_expediente = datetime.combine(dia, fim_atendimento)
    inicio_contado = max(abertura, inicio_do_expediente)
    fim_contado = min(conclusao, fim_do_expediente)

    return max(timedelta(0), fim_contado - inicio_contado)


def horas_uteis_no_dia(abertura, conclusao):
    """Expressa em horas a duração útil de um único dia."""
    return _duracao_util_no_dia(abertura, conclusao).total_seconds() / 3600


def horas_uteis_entre(abertura, conclusao):
    """Soma as horas úteis de cada data entre a abertura e a conclusão."""
    if conclusao < abertura:
        raise ValueError("A conclusão deve ser igual ou posterior à abertura.")

    primeiro_dia = abertura.date()
    ultimo_dia = conclusao.date()
    dia = primeiro_dia
    duracao_total = timedelta(0)

    while dia <= ultimo_dia:
        # Nos dias intermediários, o cálculo diário limita a contagem ao expediente.
        inicio = abertura if dia == primeiro_dia else datetime.combine(dia, time.min)
        fim = conclusao if dia == ultimo_dia else datetime.combine(dia, time.max)
        duracao_total += _duracao_util_no_dia(inicio, fim)
        dia += timedelta(days=1)

    return duracao_total.total_seconds() / 3600


def somar_horas_uteis(abertura, horas):
    """Encontra o horário em que a duração útil se completa."""
    if horas < 0:
        raise ValueError("A duração em horas úteis deve ser maior ou igual a zero.")

    restante = timedelta(hours=horas)
    if restante == timedelta(0):
        return abertura

    dia = abertura.date()
    while True:
        if dia.weekday() < 5:
            inicio = max(abertura, datetime.combine(dia, inicio_atendimento))
            fim = datetime.combine(dia, fim_atendimento)
            if inicio < fim:
                disponivel = fim - inicio
                if restante <= disponivel:
                    return inicio + restante
                restante -= disponivel

        dia += timedelta(days=1)


if __name__ == "__main__":
    # Ordem dos argumentos: ano, mês, dia, hora, minuto (horário de Brasília).
    data_exemplo = datetime(2026, 10, 30, 16, 0)

    # weekday() retorna 0 para segunda-feira até 6 para domingo.
    dia_da_semana = data_exemplo.weekday()
    eh_dia_util = dia_da_semana < 5

    horario = data_exemplo.time()

    eh_horario_atendimento = inicio_atendimento <= horario < fim_atendimento
    atendimento_aberto = eh_dia_util and eh_horario_atendimento

    print("Data do exemplo:", data_exemplo)
    print("Dia da semana (segunda=0, domingo=6):", dia_da_semana)
    print("É dia útil?", eh_dia_util)
    print("Está na faixa das 9h às 18h?", eh_horario_atendimento)
    print("Atendimento aberto?", atendimento_aberto)

    # Exemplo separado com abertura antes do expediente.
    abertura_exemplo = datetime(2026, 10, 30, 8, 30)
    conclusao_exemplo = datetime(2026, 10, 30, 11, 30)
    print("Horas úteis entre abertura e conclusão:", horas_uteis_no_dia(abertura_exemplo, conclusao_exemplo))

    # De sexta às 16h30 até segunda às 10h, contando só o expediente.
    abertura_sexta = datetime(2026, 10, 30, 16, 30)
    conclusao_segunda = datetime(2026, 11, 2, 10, 0)
    print("Horas úteis de sexta a segunda:", horas_uteis_entre(abertura_sexta, conclusao_segunda))

    # A operação inversa parte da abertura e da duração.
    duracao_exemplo = 2.5
    conclusao_calculada = somar_horas_uteis(abertura_sexta, duracao_exemplo)
    print("Conclusão calculada:", conclusao_calculada)
