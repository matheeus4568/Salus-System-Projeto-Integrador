"""Dados dos gráficos da tela de relatórios (painel).

Cada gráfico é uma função que recebe (queryset, ano, mes) e devolve um dict
pronto para o Chart.js. `mes=None` significa "Todos" os meses do ano.
Todos os gráficos usam a data de recebimento da requisição.
"""
import calendar
from collections import Counter
from datetime import date

from django.db.models import Count, Case, Q, When

from django.db.models.functions import ExtractDay, ExtractMonth, ExtractYear
from django.utils import timezone

from .constants import CHOICES_PRIORIDADE, CHOICES_PROCEDIMENTO, CHOICES_STATUS
from .models import Requisicao, Paciente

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
CORES_PRIORIDADE = {"Eletiva": "#55DCFB", "Urgencia": "#F02929"}
CORES_STATUS = {
    "Pendente": "#ffca28",
    "Marcada": "#33D6BF",
    "Encerrada": "#4DC934",
    "Cancelada": "#D4D4D4",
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
    dados = funcao(Requisicao.objects.filter(is_active=True), ano, mes)
    dados.update({"nome": nome, "ano": ano, "mes": mes})
    return dados


# ---------------------------------------------------------------------------
# Relatório PDF
# ---------------------------------------------------------------------------
 
def limites_periodo(ano, mes):
    """(início, fim) inclusivos do período."""
    if mes:
        return date(ano, mes, 1), date(ano, mes, calendar.monthrange(ano, mes)[1])
    return date(ano, 1, 1), date(ano, 12, 31)
 
 
def periodo_anterior(ano, mes):
    if mes:
        return (ano - 1, 12) if mes == 1 else (ano, mes - 1)
    return ano - 1, None
 
 
def texto_periodo_titulo(ano, mes):
    return f"{MESES[mes - 1]} de {ano}" if mes else f"Ano de {ano}"
 
 
def dados_relatorio(ano, mes, limite_procedimentos=15, limite_pendentes=20):
    base = Requisicao.objects.filter(is_active=True)
    qs = periodo(base, ano, mes)
    inicio, fim = limites_periodo(ano, mes)
 
    total = qs.count()
    por_status = dict(qs.values_list("status").annotate(n=Count("id")))
    por_prioridade = dict(qs.values_list("prioridade").annotate(n=Count("id")))
 
    # Comparação com o período anterior 
    ano_ant, mes_ant = periodo_anterior(ano, mes)
    total_anterior = periodo(base, ano_ant, mes_ant).count()
    variacao = None
    if total_anterior:
        variacao = round((total - total_anterior) / total_anterior * 100, 1)
 
    # Tempo entre o recebimento e a data marcada
    esperas = [
        (marcada - recebida).days
        for recebida, marcada in qs.filter(data_marcada__isnull=False).values_list(
            "data_recebimento", "data_marcada"
        )
        if marcada >= recebida
    ]
    espera_media = round(sum(esperas) / len(esperas), 1) if esperas else None
 
    # Procedimentos: ranking com quantidade e urgências
    ranking = list(
        qs.values("procedimento")
        .annotate(total=Count("id"), urgencias=Count("id", filter=Q(prioridade="urgencia")))
        .order_by("-total", "procedimento")
    )
    procedimentos = [
        {
            "codigo": r["procedimento"],
            "nome": CHOICES_PROCEDIMENTO.get(r["procedimento"], r["procedimento"]),
            "total": r["total"],
            "urgencias": r["urgencias"],
        }
        for r in ranking[:limite_procedimentos]
    ]
    resto = ranking[limite_procedimentos:]
    outros = None
    if resto:
        outros = {
            "quantidade": len(resto),
            "total": sum(r["total"] for r in resto),
            "urgencias": sum(r["urgencias"] for r in resto),
        }
 
    hoje = timezone.localdate()
    pendentes_qs = qs.filter(status="pendente")
    pendentes = [
        {
            "recebida": r.data_recebimento,
            "dias": (hoje - r.data_recebimento).days,
            "paciente": r.paciente.nome,
            "procedimento": r.procedimento_nome,
            "prioridade": r.get_prioridade_display(),
            "urgente": r.prioridade == "urgencia",
        }
        for r in pendentes_qs.select_related("paciente")
        .annotate(ordem_urgencia=Case(When(prioridade="urgencia", then=0), default=1))
        .order_by("ordem_urgencia", "data_recebimento", "id")[:limite_pendentes]
    ]
 
    # Perfil dos pacientes com requisição no período
    pacientes = Paciente.objects.filter(is_active=True, requisicoes__in=qs).distinct()
    especificidades = Counter()
    for lista in pacientes.values_list("especificidades", flat=True):
        especificidades.update(set(lista or []))
 
    return {
        "ano": ano,
        "mes": mes,
        "periodo": texto_periodo_titulo(ano, mes),
        "periodo_anterior": texto_periodo_titulo(ano_ant, mes_ant),
        "inicio": inicio,
        "fim": fim,
        "total": total,
        "total_anterior": total_anterior,
        "variacao": variacao,
        "por_status": [(CHOICES_STATUS[k], por_status.get(k, 0), CORES_STATUS[k]) for k in CHOICES_STATUS],
        "por_prioridade": [
            (CHOICES_PRIORIDADE[k], por_prioridade.get(k, 0), CORES_PRIORIDADE[k]) for k in CHOICES_PRIORIDADE
        ],
        "pendentes_total": pendentes_qs.count(),
        "urgencias_pendentes": pendentes_qs.filter(prioridade="urgencia").count(),
        "espera_media": espera_media,
        "esperas_contadas": len(esperas),
        "pacientes_total": pacientes.count(),
        "especificidades": especificidades,
        "procedimentos": procedimentos,
        "outros": outros,
        "volume": grafico_volume(base, ano, mes),
        "pendentes": pendentes,
    }
 