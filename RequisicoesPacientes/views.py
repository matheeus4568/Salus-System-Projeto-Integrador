from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, JsonResponse, HttpResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
    View,
)

from .filters import FiltroPacienteForm, FiltroRequisicaoForm, FiltroSecretariaForm, FiltroRequisicaoExcluidaForm, FiltroPacienteExcluidoForm, FiltroFuncionarioForm
from .forms import PacienteForm, RequisicaoCreateForm, RequisicaoUpdateForm, SecretariaForm, EditarMeusDadosForm
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Paciente, Requisicao, Secretaria
from .validators import validate_data_não_passada
from .constants import *
from .relatorio_pdf import gerar_relatorio_pdf
from .relatorios import (
    GRAFICOS,
    MESES,
    anos_disponiveis,
    dados_grafico,
    dados_relatorio,
    ler_periodo,
)
from core.mixins import SuccessMessageMixin
from core.views import _rotular_historico
from users.permissoes import AdminRequiredMixin, eh_admin, pode_gerenciar_funcionarios

from django.contrib.auth.decorators import login_required
from django_tomselect.autocompletes import (
    AutocompleteIterablesView,
    AutocompleteModelView,
)


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "RequisicoesPacientes/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Dados iniciais que vão em cada gráfico (o JS atualiza via RelatorioDadosView)
        graficos = {nome: dados_grafico(nome, self.request.GET) for nome in GRAFICOS}
        context.update(
            {
                "pacientes_totais": Paciente.objects.filter(is_active=True).count(),
                "requisicoes_totais": Requisicao.objects.filter(is_active=True).count(),
                "graficos": graficos,
                "anos": anos_disponiveis(),
                "meses": list(enumerate(MESES, start=1)),
            }
        )
        return context


class RelatorioDadosView(LoginRequiredMixin, View):
    """JSON de um gráfico do painel: /relatorios/dados/<grafico>/?ano=2026&mes=9"""

    def get(self, request, grafico):
        if grafico not in GRAFICOS:
            raise Http404("Gráfico inexistente")
        return JsonResponse(dados_grafico(grafico, request.GET))


class RelatorioPdfView(LoginRequiredMixin, View):
    """Relatório do período em PDF: /relatorios/pdf/?ano=2026&mes=9 (mes vazio = ano todo)."""

    def get(self, request):
        ano, mes = ler_periodo(request.GET)
        pdf = gerar_relatorio_pdf(dados_relatorio(ano, mes), request.user)

        nome = f"relatorio-requisicoes-{ano}" + (f"-{mes:02d}" if mes else "") + ".pdf"
        resposta = HttpResponse(pdf, content_type="application/pdf")
        resposta["Content-Disposition"] = f'inline; filename="{nome}"'
        return resposta


class FiltroListaMixin:
    """Aplica um form de filtros ao queryset e pagina o resultado."""

    filtro_form_class = None
    paginate_by = 10

    def get_filtro_form(self):
        if not hasattr(self, "_filtro_form"):
            # Sem parâmetros na URL o form fica "unbound": mostra os defaults sem erros
            dados = self.request.GET or None
            self._filtro_form = self.filtro_form_class(dados)
        return self._filtro_form

    def get_queryset(self):
        return self.get_filtro_form().filtrar(super().get_queryset())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filtro_form"] = self.get_filtro_form()
        return context

# =====================================================================
# SECRETARIAS
# =====================================================================

class SecretariaContextoMixin:
    """Contexto da tela de secretaria: dados + funcionários (se o usuário puder ver)."""
    funcionarios_por_pagina = 10

    def contexto_secretaria(self, secretaria):
        user = self.request.user
        pode_gerenciar = pode_gerenciar_funcionarios(user, secretaria)
        contexto = {
            "secretaria": secretaria,
            "pode_gerenciar": pode_gerenciar,
            "eh_admin": eh_admin(user),
        }
        if not pode_gerenciar:
            return contexto

        filtro_form = FiltroFuncionarioForm(self.request.GET or None)
        funcionarios = filtro_form.filtrar(
            get_user_model().objects.filter(secretaria=secretaria, is_active=True)
        )
        page_obj = Paginator(funcionarios, self.funcionarios_por_pagina).get_page(
            self.request.GET.get("page")
        )
        contexto.update(
            {
                "filtro_form": filtro_form,
                "funcionarios": page_obj.object_list,
                "page_obj": page_obj,
                "paginator": page_obj.paginator,
                "lista_colunas_funcionarios": ["Nome", "E-mail", "Função", "CPF", "Ações"],
                "limpar_url": self.request.path,
            }
        )
        return contexto


class MinhaSecretariaView(LoginRequiredMixin, SecretariaContextoMixin, TemplateView):
    """Navbar de gestor/funcionário: abre a secretaria do usuário logado."""
    template_name = "RequisicoesPacientes/secretaria.html"

    def get(self, request, *args, **kwargs):
        # Admin sem secretaria própria vai direto para a lista
        if request.user.secretaria_id is None and eh_admin(request.user):
            return redirect("RequisicoesPacientes:secretarias")
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        secretaria = self.request.user.secretaria
        if secretaria is not None and not secretaria.is_active:
            secretaria = None  # secretaria excluída: trata como sem vínculo
        context.update(self.contexto_secretaria(secretaria))
        return context


class SecretariaListaView(AdminRequiredMixin, FiltroListaMixin, ListView):
    model = Secretaria
    template_name = "RequisicoesPacientes/secretarias.html"
    context_object_name = "secretarias"
    filtro_form_class = FiltroSecretariaForm

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        secretarias = Secretaria.objects.filter(is_active=True)
        context.update(
            {
                "secretarias_ativas_qnt": secretarias.count(),
                "lista_colunas": [
                    "Nome",
                    "Estado",
                    "Cidade",
                    "Celular",
                    "Detalhes",
                ],
            }
        )
        return context


class SecretariaDetalhesView(LoginRequiredMixin, SecretariaContextoMixin, DetailView):
    """Secretaria pelo ID: admin abre qualquer uma; os demais, só a própria."""
    model = Secretaria
    template_name = "RequisicoesPacientes/secretaria.html"
    context_object_name = "secretaria"
    pk_url_kwarg = "secretariaId"

    def get_queryset(self):
        return Secretaria.objects.filter(is_active=True)

    def get_object(self, queryset=None):
        secretaria = super().get_object(queryset)
        user = self.request.user
        if not eh_admin(user) and user.secretaria_id != secretaria.pk:
            raise PermissionDenied
        return secretaria

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.contexto_secretaria(self.object))
        return context


class SecretariaCriarView(AdminRequiredMixin, SuccessMessageMixin, CreateView):
    model = Secretaria
    form_class = SecretariaForm
    template_name = "RequisicoesPacientes/criar_secretaria.html"
    success_url = reverse_lazy("RequisicoesPacientes:secretarias")
    success_message = "Secretaria criada com êxito."

class SecretariaEditarView(AdminRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Secretaria
    form_class = SecretariaForm
    template_name = "RequisicoesPacientes/editar_secretaria.html"
    context_object_name = "secretaria"
    pk_url_kwarg = "secretariaId"
    success_message = "Secretaria atualizada com êxito."

    def get_success_url(self):
        return reverse(
            "RequisicoesPacientes:secretaria", kwargs={"secretariaId": self.object.pk}
        )

class SecretariaDeletarView(AdminRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Secretaria
    pk_url_kwarg = "secretariaId"
    success_url = reverse_lazy("RequisicoesPacientes:secretarias")
    success_message = "Secretaria excluída com êxito."

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return redirect("RequisicoesPacientes:secretaria", secretariaId=self.object.pk)
    

# =====================================================================
# REQUISIÇÕES
# =====================================================================


# Edição de status em lote: ação -> (status, texto da mensagem)
ACOES_LOTE = {
    "marcar": ("Marcada", "Marcar requisições", "marcada(s)"),
    "encerrar": ("Encerrada", "Encerrar requisições", "encerrada(s)"),
    "cancelar": ("Cancelada", "Cancelar requisições", "cancelada(s)"),
    "pendente": ("Pendente", "Tornar as requisições pendentes", "tornada(s) pendente(s)"),
}
LIMITE_SELECAO = 500


def ler_ids(valores):
    """'12,15,40' ou ['12', '15'] -> [12, 15, 40] (ignora lixo e repetidos)."""
    if isinstance(valores, str):
        valores = valores.split(",")
    ids = []
    for valor in valores:
        valor = str(valor).strip()
        if valor.isdigit() and int(valor) not in ids:
            ids.append(int(valor))
    return ids[:LIMITE_SELECAO]


class RequisicaoListaView(LoginRequiredMixin, FiltroListaMixin, ListView):
    model = Requisicao
    template_name = "RequisicoesPacientes/requisicoes.html"
    context_object_name = "requisicoes"
    filtro_form_class = FiltroRequisicaoForm

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True).select_related("paciente")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requisicoes = Requisicao.objects.filter(is_active=True)

        context.update(
            {
                "requisicoes_totais": requisicoes.filter().count(),
                "requisicoes_pendentes": requisicoes.filter(status="Pendente").count(),
                "requisicoes_marcadas": requisicoes.filter(status="Marcada").count(),
                "requisicoes_encerradas": requisicoes.filter(
                    
                    status="Encerrada"
                ).count(),
                "requisicoes_canceladas": requisicoes.filter(
                    status="Cancelada"
                ).count(),
                "lista_colunas": [
                    "Recebimento",
                    "Paciente",
                    "Procedimento",
                    "Especificidades",
                    "Prioridade",
                    "Status",
                    "Ações",
                ],
            }
        )

        # Seleção para edição em lote: vem da URL (?sel=12,15,40) para sobreviver à troca de página. 
        selecionadas = ler_ids(self.request.GET.get("sel", ""))
        ids_da_pagina = [r.pk for r in context["requisicoes"]]
        fixadas = (
            Requisicao.objects.filter(is_active=True, pk__in=selecionadas)
            .exclude(pk__in=ids_da_pagina)
            .select_related("paciente")
            .order_by("-data_recebimento", "-id")
        )
        context.update(
            {
                "selecionadas": selecionadas,
                "requisicoes_fixadas": fixadas,
                "acoes_lote": [(chave, rotulo) for chave, (_, rotulo, _) in ACOES_LOTE.items()],
            }
        )
        return context


class RequisicaoStatusLoteView(LoginRequiredMixin, View):
    """POST da barra "Ação + Aplicar" da tabela de requisições."""

    def post(self, request):
        destino = request.POST.get("next", "")
        if not url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
            destino = reverse("RequisicoesPacientes:requisicoes")

        acao = request.POST.get("acao")
        ids = ler_ids(request.POST.getlist("ids"))
        if acao not in ACOES_LOTE:
            messages.error(request, "Escolha uma ação para aplicar.")
            return redirect(destino)
        if not ids:
            messages.error(request, "Selecione ao menos uma requisição.")
            return redirect(destino)

        novo_status, rotulo, participio = ACOES_LOTE[acao]

        data_marcada = None
        if acao == "marcar":
            data_marcada = parse_date(request.POST.get("data_marcada") or "")
            if data_marcada is None:
                messages.error(request, "Informe a data da marcação.")
                return redirect(destino)
            try:
                validate_data_não_passada(data_marcada)
            except ValidationError as erro:
                messages.error(request, erro.messages[0])
                return redirect(destino)

        alteradas = 0
        with transaction.atomic():
            for requisicao in Requisicao.objects.filter(is_active=True, pk__in=ids):
                campos = []
                if requisicao.status != novo_status:
                    requisicao.status = novo_status
                    campos.append("status")
                if acao == "marcar" and requisicao.data_marcada != data_marcada:
                    requisicao.data_marcada = data_marcada
                    campos.append("data_marcada")
                if acao == "pendente" and requisicao.data_marcada is not None:
                    # Voltou para a fila: deixa de ter data marcada
                    requisicao.data_marcada = None
                    campos.append("data_marcada")
                if campos:
                    # save() (e não update()) para o simple_history registrar a mudança
                    requisicao._change_reason = f"Alteração em lote: {rotulo.lower()}"
                    requisicao.save(update_fields=campos)
                    alteradas += 1

        sem_mudanca = len(ids) - alteradas
        if alteradas:
            messages.success(request, f"{alteradas} requisição(ões) {participio} com êxito.")
        if sem_mudanca:
            messages.info(request, f"{sem_mudanca} requisição(ões) já estavam assim ou não foram encontradas.")
        return redirect(destino)


class RequisicaoDetalhesView(LoginRequiredMixin, DetailView):
    model = Requisicao
    template_name = "RequisicoesPacientes/requisicao.html"
    context_object_name = "requisicao"
    pk_url_kwarg = "requisicaoId"

    def get_queryset(self):
        return Requisicao.objects.filter(is_active=True)


class RequisicaoEditarView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Requisicao
    form_class = RequisicaoUpdateForm
    template_name = "RequisicoesPacientes/editar_requisicao.html"
    context_object_name = "requisicao"
    pk_url_kwarg = "requisicaoId"
    success_message = "Requisição atualizada com êxito."

    def get_queryset(self):
        return Requisicao.objects.filter(is_active=True)

    def get_success_url(self):
        return reverse(
            "RequisicoesPacientes:requisicao", kwargs={"requisicaoId": self.object.pk}
        )


class RequisicaoCriarView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Requisicao
    form_class = RequisicaoCreateForm
    template_name = "RequisicoesPacientes/criar_requisicao.html"
    success_url = reverse_lazy("RequisicoesPacientes:requisicoes")
    success_message = "Requisição criada com êxito."


class RequisicaoDeletarView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Requisicao
    pk_url_kwarg = "requisicaoId"
    success_message = "Requisição excluída com êxito."
    success_url = reverse_lazy("RequisicoesPacientes:requisicoes")

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return redirect("RequisicoesPacientes:requisicao", requisicaoId=self.object.pk)

@login_required
def requisicao_historico(request, requisicaoId):
    requisicao = get_object_or_404(Requisicao, id=requisicaoId)
    historico = requisicao.history.all()
    historico_com_rotulos = _rotular_historico(historico)
    return render(
        request,
        "RequisicoesPacientes/historico.html",
        {
            "objeto": requisicao,
            "historico": historico_com_rotulos,
        },
    )


class RequisicoesExcluidasListaView(LoginRequiredMixin, FiltroListaMixin, ListView):
    model = Requisicao
    template_name = "RequisicoesPacientes/requisicoes_excluidas.html"
    context_object_name = "requisicoes_excluidas"
    filtro_form_class = FiltroRequisicaoExcluidaForm

    def get_queryset(self):
        return super().get_queryset().filter(is_active=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # contagem total (sem filtro) para o card
        total = Requisicao.objects.filter(is_active=False).count()
        context.update({
            "requisicoes_excluidas_qnt": total,
            "lista_colunas": [
                "Excluída em",
                "Paciente",
                "Procedimento",
                "Prioridade",
                "Status",
                "Ações",
            ],
        })
        return context


class RequisicaoRestaurarView(LoginRequiredMixin, View):
    def post(self, request, requisicaoId):
        requisicao = get_object_or_404(Requisicao, id=requisicaoId, is_active=False)

        # Verifica se o paciente está ativo antes de restaurar
        if not requisicao.paciente.is_active:
            messages.error(
                request,
                f"Não é possível restaurar a requisição. Restaure o paciente '{requisicao.paciente.nome}'.",
            )
            return redirect("RequisicoesPacientes:requisicoesExcluidas")

        requisicao.restore()
        messages.success(request, "Requisição restaurada com êxito.")
        return redirect("RequisicoesPacientes:requisicoesExcluidas")


# =====================================================================
# PACIENTES
# =====================================================================


class PacienteListaView(LoginRequiredMixin, FiltroListaMixin, ListView):
    model = Paciente
    template_name = "RequisicoesPacientes/pacientes.html"
    context_object_name = "pacientes"
    filtro_form_class = FiltroPacienteForm

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pacientes = Paciente.objects.filter(is_active=True)

        context.update(
            {
                "pacientes_totais": pacientes.count(),
                "pacientes_requisicoes_pendentes": pacientes.filter(
                    requisicoes__status="pendente", requisicoes__is_active=True
                )
                .distinct()
                .count(),
                "pacientes_requisicoes_marcadas": pacientes.filter(
                    requisicoes__status="marcada", requisicoes__is_active=True
                )
                .distinct()
                .count(),
                "lista_colunas": [
                    "Nome",
                    "Especificidades",
                    "Cartão SUS",
                    "Mais",
                    "Ações",
                ],
            }
        )
        return context


class PacienteDetalhesView(LoginRequiredMixin, DetailView):
    model = Paciente
    template_name = "RequisicoesPacientes/paciente.html"
    context_object_name = "paciente"
    pk_url_kwarg = "pacienteId"

    def get_queryset(self):
        return Paciente.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requisicoes = self.object.requisicoes.filter(is_active=True)

        context.update(
            {
                "requisicoes": requisicoes,
                "requisicoes_totais": requisicoes.count(),
                "requisicoes_pendentes": requisicoes.filter(status="pendente").count(),
                "requisicoes_marcadas": requisicoes.filter(status="marcada").count(),
                "requisicoes_encerradas": requisicoes.filter(
                    status="encerrada"
                ).count(),
                "requisicoes_canceladas": requisicoes.filter(
                    status="cancelada"
                ).count(),
                "lista_colunas": [
                    "Recebimento",
                    "Paciente",
                    "Procedimento",
                    "Especificidades",
                    "Prioridade",
                    "Status",
                    "Ações",
                ],
            }
        )
        return context


class PacienteCriarView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Paciente
    form_class = PacienteForm
    template_name = "RequisicoesPacientes/criar_paciente.html"
    success_url = reverse_lazy("RequisicoesPacientes:pacientes")
    success_message = "Paciente criado com êxito."

    def form_valid(self, form):
        form.instance.secretaria = self.request.user.secretaria
        return super().form_valid(form)


class PacienteEditarView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Paciente
    form_class = PacienteForm
    template_name = "RequisicoesPacientes/editar_paciente.html"
    context_object_name = "paciente"
    pk_url_kwarg = "pacienteId"
    success_message = "Paciente atualizado com êxito."

    def get_queryset(self):
        return Paciente.objects.filter(is_active=True)

    def get_success_url(self):
        return reverse(
            "RequisicoesPacientes:paciente", kwargs={"pacienteId": self.object.pk}
        )


class PacienteDeletarView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Paciente
    pk_url_kwarg = "pacienteId"
    success_url = reverse_lazy("RequisicoesPacientes:pacientes")
    success_message = "Paciente excluído com êxito."

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return redirect("RequisicoesPacientes:paciente", pacienteId=self.object.pk)

@login_required
def paciente_historico(request, pacienteId):
    paciente = get_object_or_404(Paciente, id=pacienteId)
    historico = paciente.history.all()
    historico_com_rotulos = _rotular_historico(historico)
    return render(
        request,
        "RequisicoesPacientes/historico.html",
        {
            "objeto": paciente,
            "historico": historico_com_rotulos,
        },
    )


class PacientesExcluidosListaView(LoginRequiredMixin, FiltroListaMixin, ListView):
    model = Paciente
    template_name = "RequisicoesPacientes/pacientes_excluidos.html"
    context_object_name = "pacientes_excluidos"
    filtro_form_class = FiltroPacienteExcluidoForm

    def get_queryset(self):
        return super().get_queryset().filter(is_active=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        total = Paciente.objects.filter(is_active=False).count()
        context.update({
            "pacientes_excluidos_qnt": total,
            "lista_colunas": [
                "Excluído em",
                "Nome",
                "CPF",
                "Cartão SUS",
                "Ações",
            ],
        })
        return context



class PacienteRestaurarView(LoginRequiredMixin, View):
    def post(self, request, pacienteId):
        paciente = get_object_or_404(Paciente, id=pacienteId, is_active=False)
        paciente.restore()  # <-- Usa o método
        messages.success(request, f"Paciente '{paciente.nome}' restaurado com êxito.")
        return redirect("RequisicoesPacientes:pacientesExcluidos")


from django_tomselect.autocompletes import (
    AutocompleteModelView,
    AutocompleteIterablesView,
)


class PacienteAutocomplete(LoginRequiredMixin, AutocompleteModelView):
    model = Paciente
    search_lookups = ["nome__icontains", "cpf__icontains"]
    value_fields = ["id", "nome", "cpf"]
    allow_anonymous = True


class CidAutocompleteView(LoginRequiredMixin, AutocompleteIterablesView):
    iterable = CHOICES_CID


class ProcedimentoAutocomplete(LoginRequiredMixin, AutocompleteIterablesView):
    iterable = CHOICES_PROCEDIMENTO


class UnidadeAutocomplete(LoginRequiredMixin, AutocompleteIterablesView):
    iterable = UNIDADES_RN


class ProfissionalAutocomplete(LoginRequiredMixin, AutocompleteIterablesView):
    iterable = [
        (f"{PROFISSIONAL_UNIDADE_MAP[cns]}|{cns}", f'{d["nome"]} — CNS {cns}')
        for cns, d in PROFISSIONAIS_AUTORIZADOS.items()
    ]


class EstadoAutocomplete(AutocompleteIterablesView):
    iterable = CHOICES_ESTADOS


class MunicipioAutocomplete(AutocompleteIterablesView):
    iterable = CHOICES_MUNICIPIOS
    allow_anonymous = True


class BairroAutocomplete(AutocompleteIterablesView):
    iterable = CHOICES_BAIRROS
    allow_anonymous = True


class AlergiaAutocomplete(AutocompleteIterablesView):
    iterable = CHOICES_ALERGIAS
    allow_anonymous = True


class DeficienciaAutocomplete(AutocompleteIterablesView):
    iterable = CHOICES_DEFICIENCIAS
    allow_anonymous = True

user_model = get_user_model()

class EditarMeusDadosView(LoginRequiredMixin, UpdateView):
    form_class = EditarMeusDadosForm
    template_name = "RequisicoesPacientes/editar_meus_dados.html"
    context_object_name = "user"

    def get_object(self, queryset=None):
        return get_user_model().objects.get(pk=self.request.user.pk)
    
    def form_valid(self, form):
        messages.success(self.request, "Dados atualizados com sucesso!")
        return super().form_valid(form)

    def get_success_url(self):
        return self.request.path  
