"""Dados dos gráficos da tela de relatórios (painel).

Cada gráfico é uma função que recebe (queryset, ano, mes) e devolve um dict
pronto para o Chart.js. `mes=None` significa "Todos" os meses do ano.
Todos os gráficos usam a data de recebimento da requisição.
"""
import calendar

from django.db.models import Count
from django.db.models.functions import ExtractDay, ExtractMonth, ExtractYear
from django.utils import timezone

from .constants import CHOICES_PRIORIDADE, CHOICES_PROCEDIMENTO, CHOICES_STATUS
from .models import Requisicao

MESES = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]

# Paletas iguais às do layout
CORES_PROCEDIMENTOS = [
    "#BA1AA6", "#20B27D", "#6E3DBE", "#D65A0F", "#1CB7B0",
    "#1083A8", "#BD1717", "#52AA1C",
]
COR_OUTROS = "#5E5E5E"
COR_VOLUME = "#1E9E50"
CORES_PRIORIDADE = {"eletiva": "#55DCFB", "urgencia": "#F02929"}
CORES_STATUS = {
    "pendente": "#8A8A8A",
    "marcada": "#33D6BF",
    "encerrada": "#4DC934",
    "cancelada": "#D4D4D4",
}

TOP_PROCEDIMENTOS = 8


def periodo(qs, ano, mes):
    qs = qs.filter(data_recebimento__year=ano)
    if mes:
        qs = qs.filter(data_recebimento__month=mes)
    return qs


def texto_periodo(ano, mes):
    """'em setembro (2026)' ou 'no ano 2026'."""
    return f"em {MESES[mes - 1].lower()} ({ano})" if mes else f"no ano {ano}"


def grafico_procedimentos(qs, ano, mes):
    contagem = list(
        periodo(qs, ano, mes)
        .values("procedimento")
        .annotate(total=Count("id"))
        .order_by("-total", "procedimento")
    )
    principais, resto = contagem[:TOP_PROCEDIMENTOS], contagem[TOP_PROCEDIMENTOS:]

    labels = [CHOICES_PROCEDIMENTO.get(c["procedimento"], c["procedimento"]) for c in principais]
    valores = [c["total"] for c in principais]
    cores = CORES_PROCEDIMENTOS[: len(principais)]
    if resto:
        labels.append("Outros")
        valores.append(sum(c["total"] for c in resto))
        cores.append(COR_OUTROS)

    return {
        "tipo": "bar",
        "titulo": f"Procedimentos das requisições {texto_periodo(ano, mes)}",
        "labels": labels,
        "valores": valores,
        "cores": cores,
    }


def grafico_volume(qs, ano, mes):
    """Por mês no ano todo; por dia quando um mês é escolhido."""
    qs = periodo(qs, ano, mes)
    if mes:
        dias = calendar.monthrange(ano, mes)[1]
        por_dia = dict(
            qs.annotate(dia=ExtractDay("data_recebimento"))
            .values_list("dia")
            .annotate(total=Count("id"))
        )
        labels = [str(d) for d in range(1, dias + 1)]
        valores = [por_dia.get(d, 0) for d in range(1, dias + 1)]
        titulo = f"Volume de requisições em {MESES[mes - 1].lower()} de {ano}"
    else:
        por_mes = dict(
            qs.annotate(m=ExtractMonth("data_recebimento"))
            .values_list("m")
            .annotate(total=Count("id"))
        )
        labels = MESES
        valores = [por_mes.get(m, 0) for m in range(1, 13)]
        titulo = f"Volume de requisições no ano {ano}"

    return {
        "tipo": "bar",
        "titulo": titulo,
        "labels": labels,
        "valores": valores,
        "cores": COR_VOLUME,
        "legenda": "Requisições",
    }


def grafico_rosca(qs, ano, mes, campo, choices, cores, nome):
    contagem = dict(
        periodo(qs, ano, mes).values_list(campo).annotate(total=Count("id"))
    )
    return {
        "tipo": "doughnut",
        "titulo": f"{nome} das requisições {texto_periodo(ano, mes)}",
        "labels": list(choices.values()),
        "valores": [contagem.get(chave, 0) for chave in choices],
        "cores": [cores[chave] for chave in choices],
    }


def grafico_prioridade(qs, ano, mes):
    return grafico_rosca(qs, ano, mes, "prioridade", CHOICES_PRIORIDADE, CORES_PRIORIDADE, "Prioridade")


def grafico_status(qs, ano, mes):
    return grafico_rosca(qs, ano, mes, "status", CHOICES_STATUS, CORES_STATUS, "Status")


GRAFICOS = {
    "procedimentos": (grafico_procedimentos, True),
    "volume": (grafico_volume, False),
    "prioridade": (grafico_prioridade, True),
    "status": (grafico_status, True),
}


def anos_disponiveis():
    """Anos com requisições recebidas, sempre incluindo o ano atual (mais recente primeiro)."""
    anos = set(
        Requisicao.objects.annotate(ano=ExtractYear("data_recebimento"))
        .values_list("ano", flat=True)
        .distinct()
    )
    anos.add(timezone.localdate().year)
    return sorted((a for a in anos if a), reverse=True)


def ler_periodo(params, mes_padrao_atual=True):
    """Lê ?ano=&mes= de forma tolerante. mes vazio/'todos' -> None."""
    hoje = timezone.localdate()
    try:
        ano = int(params.get("ano", hoje.year))
    except (TypeError, ValueError):
        ano = hoje.year
    if not 1900 <= ano <= 9999:
        ano = hoje.year

    mes_param = params.get("mes")
    if mes_param is None:
        mes = hoje.month if mes_padrao_atual else None
    else:
        try:
            mes = int(mes_param)
        except (TypeError, ValueError):
            mes = None
        if mes is not None and not 1 <= mes <= 12:
            mes = None
    return ano, mes


def dados_grafico(nome, params=None):
    """Dados de um gráfico + o período usado (para marcar os selects)."""
    funcao, mes_padrao_atual = GRAFICOS[nome]
    ano, mes = ler_periodo(params or {}, mes_padrao_atual)
    dados = funcao(Requisicao.objects.all(), ano, mes)
    dados.update({"nome": nome, "ano": ano, "mes": mes})
    return dados
