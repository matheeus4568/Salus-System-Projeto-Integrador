import json
from datetime import timedelta

from django import forms
from django.db.models import Q
from django.utils import timezone

from .constants import CHOICES_PRIORIDADE, CHOICES_PROCEDIMENTO, CHOICES_STATUS, CHOICES_ESTADOS, CHOICES_FUNCAO


CHOICES_ESPECIFICIDADES_FILTRO = {
    "idoso": "Idoso",
    "bebê": "Bebê",
    "criança": "Criança",
    "menor de idade": "Menor de idade",
    "gestante": "Gestante",
    "alergico": "Alérgico",
    "oncologico": "Oncológico",
    "pcd": "PcD",
}


def _com_vazio(placeholder, choices):
    return [("", placeholder), *choices.items()]


def _filtro_especificidade(campo, valor):
   
    return Q(**{f"{campo}__icontains": json.dumps(valor)}) | Q(
        **{f"{campo}__icontains": f'"{valor}"'}
    )


def _anos_atras(anos, hoje):
    try:
        return hoje.replace(year=hoje.year - anos)
    except ValueError: 
        return hoje.replace(year=hoje.year - anos, day=28)


class FiltroBaseForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Pesquisar", "type": "search"}),
    )

    ORDENACOES = {}

    def filtrar(self, queryset):
        if not self.is_valid():
            return queryset.order_by(*next(iter(self.ORDENACOES.values())))
        dados = self.cleaned_data
        queryset = self.aplicar_filtros(queryset, dados)
        ordem = dados.get("ordem") or next(iter(self.ORDENACOES))
        return queryset.order_by(*self.ORDENACOES[ordem])

    def aplicar_filtros(self, queryset, dados):
        raise NotImplementedError

    @property
    def tem_filtro_ativo(self):
        if not self.is_bound or not self.is_valid():
            return False
        return any(v for k, v in self.cleaned_data.items() if k != "ordem")


class FiltroRequisicaoForm(FiltroBaseForm):
    ORDENACOES = {
        "recente": ("-data_recebimento", "-id"),
        "antiga": ("data_recebimento", "id"),
        "paciente": ("paciente__nome", "-data_recebimento"),
    }
    RECEBIMENTO_DIAS = {"hoje": 0, "7": 7, "30": 30, "90": 90}

    ordem = forms.ChoiceField(
        required=False,
        label="Ordem de exibição",
        choices=[("recente", "Recente"), ("antiga", "Antiga"), ("paciente", "Paciente (A–Z)")],
    )
    recebimento = forms.ChoiceField(
        required=False,
        choices=[
            ("", "Data de recebimento"),
            ("hoje", "Hoje"),
            ("7", "Últimos 7 dias"),
            ("30", "Últimos 30 dias"),
            ("90", "Últimos 90 dias"),
        ],
    )
    especificidade = forms.ChoiceField(
        required=False, choices=_com_vazio("Especificidades", CHOICES_ESPECIFICIDADES_FILTRO)
    )
    procedimento = forms.ChoiceField(
        required=False,
        choices=[("", "Procedimento"), *sorted(CHOICES_PROCEDIMENTO.items(), key=lambda c: c[1])],
    )
    prioridade = forms.ChoiceField(
        required=False, choices=_com_vazio("Prioridade", CHOICES_PRIORIDADE)
    )
    status = forms.ChoiceField(required=False, choices=_com_vazio("Status", CHOICES_STATUS))

    def aplicar_filtros(self, qs, dados):
        if termo := dados["q"].strip():
            # Procedimento é salvo como código; busca também pelo nome
            codigos = [c for c, nome in CHOICES_PROCEDIMENTO.items() if termo.lower() in nome.lower()]
            qs = qs.filter(
                Q(paciente__nome__icontains=termo)
                | Q(paciente__cpf__icontains=termo)
                | Q(paciente__cartao_sus__icontains=termo)
                | Q(procedimento__in=codigos)
            )
        if dados["recebimento"]:
            dias = self.RECEBIMENTO_DIAS[dados["recebimento"]]
            qs = qs.filter(data_recebimento__gte=timezone.localdate() - timedelta(days=dias))
        if dados["especificidade"]:
            qs = qs.filter(_filtro_especificidade("paciente__especificidades", dados["especificidade"]))
        if dados["procedimento"]:
            qs = qs.filter(procedimento=dados["procedimento"])
        if dados["prioridade"]:
            qs = qs.filter(prioridade=dados["prioridade"])
        if dados["status"]:
            qs = qs.filter(status=dados["status"])
        return qs

class FiltroRequisicaoExcluidaForm(FiltroBaseForm):
    ORDENACOES = {
        "recente": ("-deleted_at", "-id"),
        "antiga": ("deleted_at", "id"),
        "paciente": ("paciente__nome", "-deleted_at"),
    }

    ordem = forms.ChoiceField(
        required=False,
        label="Ordem de exibição",
        choices=[
            ("recente", "Recente"),
            ("antiga", "Antiga"),
            ("paciente", "Paciente (A–Z)"),
        ],
    )
    status = forms.ChoiceField(
        required=False,
        choices=_com_vazio("Status", CHOICES_STATUS),
    )
    prioridade = forms.ChoiceField(
        required=False,
        choices=_com_vazio("Prioridade", CHOICES_PRIORIDADE),
    )

    def aplicar_filtros(self, qs, dados):
        if termo := dados["q"].strip():
            codigos = [
                c for c, nome in CHOICES_PROCEDIMENTO.items()
                if termo.lower() in nome.lower()
            ]
            qs = qs.filter(
                Q(paciente__nome__icontains=termo)
                | Q(paciente__cpf__icontains=termo)
                | Q(paciente__cartao_sus__icontains=termo)
                | Q(procedimento__in=codigos)
            )
        if dados["status"]:
            qs = qs.filter(status=dados["status"])
        if dados["prioridade"]:
            qs = qs.filter(prioridade=dados["prioridade"])
        return qs



class FiltroPacienteForm(FiltroBaseForm):
    ORDENACOES = {
        "recente": ("-id",),
        "antigo": ("id",),
        "nome": ("nome", "id"),
        "nome_desc": ("-nome", "id"),
    }
    # (idade mínima, idade máxima) inclusivas; mesmos cortes de
    # Paciente.atualizar_especificidades (idoso = mais de 60 anos)
    FAIXAS_ETARIAS = {
        "bebe": (0, 0),
        "crianca": (1, 11),
        "adolescente": (12, 17),
        "adulto": (18, 60),
        "idoso": (61, None),
    }

    ordem = forms.ChoiceField(
        required=False,
        label="Ordem de exibição",
        choices=[
            ("recente", "Recente"),
            ("antigo", "Antigo"),
            ("nome", "Nome (A–Z)"),
            ("nome_desc", "Nome (Z–A)"),
        ],
    )
    faixa_etaria = forms.ChoiceField(
        required=False,
        choices=[
            ("", "Faixa etária"),
            ("bebe", "Bebê (menos de 1 ano)"),
            ("crianca", "Criança (1 a 11)"),
            ("adolescente", "Adolescente (12 a 17)"),
            ("adulto", "Adulto (18 a 60)"),
            ("idoso", "Idoso (mais de 60)"),
        ],
    )
    especificidade = forms.ChoiceField(
        required=False, choices=_com_vazio("Especificidades", CHOICES_ESPECIFICIDADES_FILTRO)
    )
    tipo_requisicao = forms.ChoiceField(
        required=False,
        choices=[
            ("", "Com tipo de requisição"),
            *((k, f"Com requisição {v.lower()}") for k, v in CHOICES_STATUS.items()),
            ("nenhuma", "Sem requisição"),
        ],
    )

    def aplicar_filtros(self, qs, dados):
        if termo := dados["q"].strip():
            qs = qs.filter(
                Q(nome__icontains=termo) | Q(cpf__icontains=termo) | Q(cartao_sus__icontains=termo)
            )
        if dados["faixa_etaria"]:
            minima, maxima = self.FAIXAS_ETARIAS[dados["faixa_etaria"]]
            hoje = timezone.localdate()
            # idade >= minima  <=>  nasceu até (hoje - minima anos)
            qs = qs.filter(data_nascimento__lte=_anos_atras(minima, hoje))
            if maxima is not None:
                # idade <= maxima  <=>  nasceu depois de (hoje - (maxima+1) anos)
                qs = qs.filter(data_nascimento__gt=_anos_atras(maxima + 1, hoje))
        if dados["especificidade"]:
            qs = qs.filter(_filtro_especificidade("especificidades", dados["especificidade"]))
        if tipo := dados["tipo_requisicao"]:
            if tipo == "nenhuma":
                qs = qs.exclude(requisicoes__is_active=True)
            else:
                qs = qs.filter(requisicoes__status=tipo, requisicoes__is_active=True).distinct()
        return qs


class FiltroPacienteExcluidoForm(FiltroBaseForm):
    ORDENACOES = {
        "recente": ("-deleted_at", "-id"),
        "antigo": ("deleted_at", "id"),
        "nome": ("nome", "id"),
        "nome_desc": ("-nome", "id"),
    }

    ordem = forms.ChoiceField(
        required=False,
        label="Ordem de exibição",
        choices=[
            ("recente", "Recente"),
            ("antigo", "Antigo"),
            ("nome", "Nome (A–Z)"),
            ("nome_desc", "Nome (Z–A)"),
        ],
    )

    def aplicar_filtros(self, qs, dados):
        if termo := dados["q"].strip():
            qs = qs.filter(
                Q(nome__icontains=termo)
                | Q(cpf__icontains=termo)
                | Q(cartao_sus__icontains=termo)
            )
        return qs

class FiltroSecretariaForm(FiltroBaseForm):
    ORDENACOES = {
        "recentes": ("-id",),
        "antigos": ("id",),
        "ordem_alfabetica": ("nome_secretaria", "id"),
    }

    ordem = forms.ChoiceField(
        required=False,
        label="Ordem de exibição",
        choices=[
            ("recentes", "Recente"),
            ("antigos", "Antigo"),
            ("ordem_alfabetica", "Ordem alfabética"),
        ],
    )
    estado = forms.ChoiceField(
        required=False,
        choices=[("", "Todos os estados")] + list(CHOICES_ESTADOS.items()),
    )

    def aplicar_filtros(self, qs, dados):
        if termo := dados["q"].strip():
            qs = qs.filter(
                Q(nome_secretaria__icontains=termo)
                | Q(end_municipio__icontains=termo)
                | Q(end_estado__icontains=termo)
                | Q(telefone__icontains=termo)
            )
        if dados["estado"]:
            qs = qs.filter(end_estado__iexact=dados["estado"])
        return qs


class FiltroFuncionarioForm(FiltroBaseForm):
    """Lista de funcionários na tela da secretaria."""
    ORDENACOES = {
        "ordem_alfabetica": ("nome_completo", "id"),
        "recentes": ("-date_joined", "-id"),
        "antigos": ("date_joined", "id"),
    }

    ordem = forms.ChoiceField(
        required=False,
        label="Ordem de exibição",
        choices=[
            ("ordem_alfabetica", "Ordem alfabética"),
            ("recentes", "Recente"),
            ("antigos", "Antigo"),
        ],
    )
    funcao = forms.ChoiceField(required=False, choices=_com_vazio("Função", CHOICES_FUNCAO))

    def aplicar_filtros(self, qs, dados):
        if termo := dados["q"].strip():
            qs = qs.filter(
                Q(nome_completo__icontains=termo)
                | Q(email__icontains=termo)
                | Q(cpf__icontains=termo)
                | Q(username__icontains=termo)
            )
        if dados["funcao"]:
            qs = qs.filter(funcao=dados["funcao"])
        return qs
