"""Geração do relatório de requisições em PDF (ReportLab).

Os números vem de relatorios.dados_relatorio.
"""
from io import BytesIO

from django.utils import timezone
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.doughnut import Doughnut
from reportlab.graphics.charts.legends import Legend
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .filters import CHOICES_ESPECIFICIDADES_FILTRO

AZUL_ESCURO = colors.HexColor("#00345E")
AZUL = colors.HexColor("#269AEC")
CINZA_CLARO = colors.HexColor("#E9E9E9")
CINZA_FUNDO = colors.HexColor("#F5F6F8")
CINZA_MEDIO = colors.HexColor("#767676")
TEXTO = colors.HexColor("#484848")
VERMELHO = colors.HexColor("#BD1717")
VERDE = colors.HexColor("#207A0A")
COR_BARRA = colors.HexColor("#1E9E50")

MARGEM = 16 * mm
LARGURA_UTIL = A4[0] - 2 * MARGEM
MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


# ---------------------------------------------------------------- formatação

def _num(valor):
    """11352 -> '11.352'"""
    return f"{valor:,}".replace(",", ".")


def porcentagem(parte, total):
    if not total:
        return "0%"
    return f"{parte / total * 100:.1f}%".replace(".", ",")


def decimal(valor):
    return f"{valor:.1f}".replace(".", ",")


def dataRelatorio(d):
    return d.strftime("%d/%m/%Y")


# ---------------------------------------------------------------- estilos

def estilos():
    base = ParagraphStyle("base", fontName="Helvetica", fontSize=9, leading=12, textColor=TEXTO)
    return {
        "base": base,
        "titulo": ParagraphStyle("titulo", parent=base, fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=AZUL_ESCURO),
        "subtitulo": ParagraphStyle("subtitulo", parent=base, fontSize=10, textColor=CINZA_MEDIO),
        "secao": ParagraphStyle("secao", parent=base, fontName="Helvetica-Bold", fontSize=12, leading=16,
                                textColor=AZUL_ESCURO, spaceBefore=10, spaceAfter=6),
        "nota": ParagraphStyle("nota", parent=base, fontSize=8, leading=10, textColor=CINZA_MEDIO),
        "kpi_rotulo": ParagraphStyle("kpi_rotulo", parent=base, fontSize=8, leading=10, textColor=CINZA_MEDIO),
        "kpi_valor": ParagraphStyle("kpi_valor", parent=base, fontName="Helvetica-Bold", fontSize=17, leading=21),
        "kpi_extra": ParagraphStyle("kpi_extra", parent=base, fontSize=7.5, leading=9, textColor=CINZA_MEDIO),
        "celula": ParagraphStyle("celula", parent=base, fontSize=8.5, leading=10.5),
        "celula_dir": ParagraphStyle("celula_dir", parent=base, fontSize=8.5, leading=10.5, alignment=TA_RIGHT),
        "centro": ParagraphStyle("centro", parent=base, alignment=TA_CENTER, textColor=CINZA_MEDIO),
    }


def estilo_tabela(alinhar_direita_a_partir=None, linha_total=False):
    comandos = [
        ("BACKGROUND", (0, 0), (-1, 0), AZUL_ESCURO),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 1), (-1, -1), TEXTO),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CINZA_FUNDO]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.25, CINZA_CLARO),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if alinhar_direita_a_partir is not None:
        comandos.append(("ALIGN", (alinhar_direita_a_partir, 0), (-1, -1), "RIGHT"))
    if linha_total:
        comandos += [
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("BACKGROUND", (0, -1), (-1, -1), CINZA_CLARO),
        ]
    return TableStyle(comandos)


# ---------------------------------------------------------------- página

class _CanvasNumerado(rl_canvas.Canvas):
    """Canvas que sabe o total de páginas ('Página 2 de 4')."""

    def __init__(self, *args, rodape=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._paginas = []
        self._rodape = rodape

    def showPage(self):
        self._paginas.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._paginas)
        for estado in self._paginas:
            self.__dict__.update(estado)
            self._rodape(self, total)
            super().showPage()
        super().save()


def _desenhar_moldura(c, dados, secretaria, emitido_em, emitido_por, total_paginas):
    largura, altura = A4
    c.saveState()

    # Cabeçalho
    topo = altura - 11 * mm
    c.setFillColor(AZUL_ESCURO)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(MARGEM, topo, "Salus System")
    c.setFillColor(CINZA_MEDIO)
    c.setFont("Helvetica", 8)
    c.drawString(MARGEM, topo - 10, "Relatório de requisições")
    c.drawRightString(largura - MARGEM, topo, secretaria)
    c.drawRightString(largura - MARGEM, topo - 10, dados["periodo"])
    c.setStrokeColor(CINZA_CLARO)
    c.setLineWidth(0.8)
    c.line(MARGEM, topo - 15, largura - MARGEM, topo - 15)

    # Rodapé
    base = 9 * mm
    c.line(MARGEM, base + 9, largura - MARGEM, base + 9)
    c.setFont("Helvetica", 7.5)
    c.drawString(MARGEM, base, f"Emitido por {emitido_por} em {emitido_em}")
    c.drawRightString(largura - MARGEM, base, f"Página {c.getPageNumber()} de {total_paginas}")
    c.restoreState()


# ---------------------------------------------------------------- blocos

def _kpis(dados, e):
    def caixa(rotulo, valor, extra="", cor_valor=TEXTO):
        estilo_valor = ParagraphStyle("v", parent=e["kpi_valor"], textColor=cor_valor)
        partes = [Paragraph(rotulo, e["kpi_rotulo"]), Paragraph(valor, estilo_valor)]
        if extra:
            partes.append(Paragraph(extra, e["kpi_extra"]))
        return partes

    status = {nome: n for nome, n, _ in dados["por_status"]}
    total = dados["total"]

    if dados["variacao"] is None:
        comparacao = f"{dados['periodo_anterior']}: sem registros" if not dados["total_anterior"] else ""
    else:
        sinal = "+" if dados["variacao"] > 0 else ""
        comparacao = f"{sinal}{decimal(dados['variacao'])}% vs. {dados['periodo_anterior']} ({_num(dados['total_anterior'])})"

    espera = "—"
    espera_extra = "sem datas marcadas no período"
    if dados["espera_media"] is not None:
        espera = f"{decimal(dados['espera_media'])} dias"
        espera_extra = f"média de {_num(dados['esperas_contadas'])} requisições com data marcada"

    celulas = [
        caixa("Requisições recebidas", _num(total), comparacao, AZUL_ESCURO),
        caixa("Pacientes atendidos", _num(dados["pacientes_total"]), "com ao menos uma requisição"),
        caixa("Pendentes", _num(dados["pendentes_total"]), porcentagem(dados["pendentes_total"], total) + " do período"),
        caixa("Urgências pendentes", _num(dados["urgencias_pendentes"]), "aguardando marcação",
              VERMELHO if dados["urgencias_pendentes"] else TEXTO),
        caixa("Marcadas", _num(status.get("Marcada", 0)), porcentagem(status.get("Marcada", 0), total) + " do período"),
        caixa("Encerradas", _num(status.get("Encerrada", 0)), porcentagem(status.get("Encerrada", 0), total) + " do período",
              VERDE),
        caixa("Canceladas", _num(status.get("Cancelada", 0)), porcentagem(status.get("Cancelada", 0), total) + " do período"),
        caixa("Espera até a marcação", espera, espera_extra),
    ]
    largura = LARGURA_UTIL / 4
    tabela = Table([celulas[:4], celulas[4:]], colWidths=[largura] * 4)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CINZA_FUNDO),
        ("BOX", (0, 0), (-1, -1), 0.5, CINZA_CLARO),
        ("INNERGRID", (0, 0), (-1, -1), 3, colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return tabela


def _rosca(titulo, itens, largura):
    diametro = largura * 0.40
    altura = diametro + 22
    d = Drawing(largura, altura)
    total = sum(v for _, v, _ in itens)
    d.add(String(largura / 2, altura - 10, titulo, fontName="Helvetica-Bold", fontSize=9.5,
                 fillColor=TEXTO, textAnchor="middle"))

    if total:
        rosca = Doughnut()
        rosca.x, rosca.y = 4, 4
        rosca.width = rosca.height = diametro
        rosca.data = [v for _, v, _ in itens]
        rosca.labels = None
        rosca.innerRadiusFraction = 0.45
        rosca.slices.strokeColor = colors.white
        rosca.slices.strokeWidth = 1
        for i, (_, _, cor) in enumerate(itens):
            rosca.slices[i].fillColor = colors.HexColor(cor)
        d.add(rosca)
    else:
        d.add(String(4 + diametro / 2, 4 + diametro / 2, "Sem dados", fontName="Helvetica", fontSize=9,
                     fillColor=CINZA_MEDIO, textAnchor="middle"))

    legenda = Legend()
    legenda.x = diametro + 14
    legenda.y = 4 + diametro / 2 + len(itens) * 7
    legenda.alignment = "right"
    legenda.fontName = "Helvetica"
    legenda.fontSize = 8
    legenda.dxTextSpace = 4
    legenda.deltay = 14
    legenda.boxAnchor = "nw"
    legenda.columnMaximum = 10
    legenda.colorNamePairs = [
        (colors.HexColor(cor), f"{nome}: {_num(valor)} ({porcentagem(valor, total)})") for nome, valor, cor in itens
    ]
    d.add(legenda)
    return d


def _barras_volume(volume, mes, largura, altura=62 * mm):
    d = Drawing(largura, altura)
    grafico = VerticalBarChart()
    grafico.x, grafico.y = 26, 22
    grafico.width, grafico.height = largura - 34, altura - 34
    grafico.data = [volume["valores"]]
    grafico.bars[0].fillColor = COR_BARRA
    grafico.bars[0].strokeColor = None
    grafico.barSpacing = 1
    grafico.groupSpacing = 4 if mes else 10

    maximo = max(volume["valores"]) if volume["valores"] else 0
    grafico.valueAxis.valueMin = 0
    grafico.valueAxis.valueMax = max(5, int(maximo * 1.15) + 1)
    grafico.valueAxis.labels.fontName = "Helvetica"
    grafico.valueAxis.labels.fontSize = 7
    grafico.valueAxis.labelTextFormat = lambda v: _num(int(v))
    grafico.valueAxis.visibleGrid = True
    grafico.valueAxis.gridStrokeColor = CINZA_CLARO
    grafico.valueAxis.strokeColor = CINZA_MEDIO

    rotulos = volume["labels"] if mes else MESES_ABREV
    grafico.categoryAxis.categoryNames = [str(r) for r in rotulos]
    grafico.categoryAxis.labels.fontName = "Helvetica"
    grafico.categoryAxis.labels.fontSize = 6.5 if mes else 8
    grafico.categoryAxis.labels.dy = -2
    grafico.categoryAxis.strokeColor = CINZA_MEDIO

    # Valor em cima de cada barra (no mês, só nas barras com valor)
    grafico.barLabelFormat = lambda v: _num(int(v)) if v else ""
    grafico.barLabels.fontName = "Helvetica"
    grafico.barLabels.fontSize = 6.5 if mes else 7.5
    grafico.barLabels.nudge = 6
    d.add(grafico)
    return d


def _tabela_procedimentos(dados, e):
    total = dados["total"]
    linhas = [["#", "Código", "Procedimento", "Qtd.", "% do total", "Urgências"]]
    for i, p in enumerate(dados["procedimentos"], start=1):
        linhas.append([
            str(i), p["codigo"], Paragraph(p["nome"], e["celula"]),
            _num(p["total"]), porcentagem(p["total"], total), _num(p["urgencias"]),
        ])
    if dados["outros"]:
        o = dados["outros"]
        linhas.append([
            "", "", Paragraph(f"Outros ({o['quantidade']} procedimentos)", e["celula"]),
            _num(o["total"]), porcentagem(o["total"], total), _num(o["urgencias"]),
        ])
    urgencias = sum(p["urgencias"] for p in dados["procedimentos"]) + (dados["outros"] or {}).get("urgencias", 0)
    linhas.append(["", "", "Total", _num(total), "100%", _num(urgencias)])

    larguras = [8 * mm, 22 * mm, None, 16 * mm, 20 * mm, 20 * mm]
    larguras[2] = LARGURA_UTIL - sum(w for w in larguras if w)
    tabela = Table(linhas, colWidths=larguras, repeatRows=1)
    tabela.setStyle(estilo_tabela(alinhar_direita_a_partir=3, linha_total=True))
    return tabela


def _tabela_pendentes(dados, e):
    linhas = [["Recebida em", "Espera", "Paciente", "Procedimento", "Prioridade"]]
    estilo = estilo_tabela()
    for i, p in enumerate(dados["pendentes"], start=1):
        linhas.append([
            dataRelatorio(p["recebida"]),
            f"{p['dias']} dias",
            Paragraph(p["paciente"], e["celula"]),
            Paragraph(p["procedimento"], e["celula"]),
            p["prioridade"],
        ])
        if p["urgente"]:
            estilo.add("TEXTCOLOR", (4, i), (4, i), VERMELHO)
            estilo.add("FONTNAME", (4, i), (4, i), "Helvetica-Bold")
    larguras = [22 * mm, 18 * mm, 52 * mm, None, 20 * mm]
    larguras[3] = LARGURA_UTIL - sum(w for w in larguras if w)
    tabela = Table(linhas, colWidths=larguras, repeatRows=1)
    tabela.setStyle(estilo)
    return tabela


def _tabela_especificidades(dados):
    total = dados["pacientes_total"]
    linhas = [["Especificidade", "Pacientes", "% dos pacientes"]]
    for chave, nome in CHOICES_ESPECIFICIDADES_FILTRO.items():
        n = dados["especificidades"].get(chave, 0)
        linhas.append([nome, _num(n), porcentagem(n, total)])
    tabela = Table(linhas, colWidths=[LARGURA_UTIL * 0.5, LARGURA_UTIL * 0.25, LARGURA_UTIL * 0.25])
    tabela.setStyle(estilo_tabela(alinhar_direita_a_partir=1))
    return tabela


# ---------------------------------------------------------------- documento

def gerar_relatorio_pdf(dados, usuario):
    e = estilos()
    buffer = BytesIO()

    secretaria = getattr(getattr(usuario, "secretaria", None), "nome_secretaria", "") or "Secretaria de Saúde"
    emitido_por = getattr(usuario, "nome_completo", "") or usuario.get_username()
    emitido_em = timezone.localtime().strftime("%d/%m/%Y às %H:%M")

    doc = BaseDocTemplate(
        buffer, pagesize=A4,
        leftMargin=MARGEM, rightMargin=MARGEM, topMargin=24 * mm, bottomMargin=18 * mm,
        title=f"Relatório de requisições - {dados['periodo']}",
        author=emitido_por, subject=secretaria, creator="Salus System",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="conteudo")
    doc.addPageTemplates([PageTemplate(id="pagina", frames=[frame])])

    def rodape(c, total_paginas):
        _desenhar_moldura(c, dados, secretaria, emitido_em, emitido_por, total_paginas)

    corpo = [
        Paragraph("Relatório de requisições", e["titulo"]),
        Paragraph(
            f"{dados['periodo']} · {dataRelatorio(dados['inicio'])} a {dataRelatorio(dados['fim'])} · "
            "considerando a data de recebimento das requisições",
            e["subtitulo"],
        ),
        Spacer(1, 8),
        _kpis(dados, e),
    ]

    if not dados["total"]:
        corpo += [Spacer(1, 30), Paragraph("Nenhuma requisição recebida neste período.", e["centro"])]
    else:
        metade = LARGURA_UTIL / 2
        roscas = Table(
            [[_rosca("Status", dados["por_status"], metade), _rosca("Prioridade", dados["por_prioridade"], metade)]],
            colWidths=[metade, metade],
        )
        roscas.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))

        titulo_volume = "Volume de requisições por dia" if dados["mes"] else "Volume de requisições por mês"
        corpo += [
            KeepTogether([Paragraph("Status e prioridade", e["secao"]), roscas]),
            KeepTogether([
                Paragraph(titulo_volume, e["secao"]),
                _barras_volume(dados["volume"], dados["mes"], LARGURA_UTIL),
            ]),
            Paragraph("Procedimentos mais solicitados", e["secao"]),
            _tabela_procedimentos(dados, e),
            Paragraph("Pendências prioritárias", e["secao"]),
        ]

        if dados["pendentes"]:
            mostrando = len(dados["pendentes"])
            corpo += [
                Paragraph(
                    f"Urgências primeiro, depois as mais antigas. Mostrando {mostrando} de "
                    f"{_num(dados['pendentes_total'])} pendentes; espera contada até hoje.",
                    e["nota"],
                ),
                Spacer(1, 4),
                _tabela_pendentes(dados, e),
            ]
        else:
            corpo.append(Paragraph("Nenhuma requisição pendente no período.", e["nota"]))

        corpo += [
            KeepTogether([
                Paragraph("Perfil dos pacientes atendidos", e["secao"]),
                Paragraph(
                    f"{_num(dados['pacientes_total'])} pacientes com requisição recebida no período. "
                    "Um paciente pode ter mais de uma especificidade.",
                    e["nota"],
                ),
                Spacer(1, 4),
                _tabela_especificidades(dados),
            ]),
        ]

    doc.build(corpo, canvasmaker=lambda *a, **k: _CanvasNumerado(*a, rodape=rodape, **k))
    return buffer.getvalue()