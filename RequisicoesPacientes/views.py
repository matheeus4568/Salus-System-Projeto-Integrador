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

from .filters import FiltroPacienteForm, FiltroRequisicaoForm
from .forms import PacienteForm, RequisicaoCreateForm, RequisicaoUpdateForm, SecretariaForm
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Paciente, Requisicao, Secretaria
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

class SecretariaListaView(LoginRequiredMixin, ListView):
    model = Secretaria
    template_name = "RequisicoesPacientes/secretarias.html"
    context_object_name = "secretarias"
    paginate_by = 10

    def get_queryset(self):
        qs = Secretaria.objects.filter(is_active=True).order_by("nome_secretaria")
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(
                Q(nome_secretaria__icontains=q)
                | Q(end_municipio__icontains=q)
                | Q(end_estado__icontains=q)
                | Q(telefone__icontains=q)
            )
        estado = self.request.GET.get("estado")
        if estado:
            qs = qs.filter(end_estado__iexact=estado)
        ordem = self.request.GET.get("ordem")
        if ordem == "recentes":
            qs = qs.order_by("-id")
        elif ordem == "antigos":
            qs = qs.order_by("id")
        elif ordem == "ordem_alfabetica":
            qs = qs.order_by("nome_secretaria")
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        secretarias = Secretaria.objects.all()
        context.update(
            {
                "secretarias_ativas_qnt": secretarias.filter(is_active=True).count(),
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


class SecretariaDetalhesView(LoginRequiredMixin, DetailView):
    model = Secretaria
    template_name = "RequisicoesPacientes/secretaria.html"
    context_object_name = "secretaria"
    pk_url_kwarg = "secretariaId"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "secretaria": self.object,
            }
        )
        return context


class SecretariaCriarView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Secretaria
    form_class = SecretariaForm
    template_name = "RequisicoesPacientes/criar_secretaria.html"
    success_url = reverse_lazy("RequisicoesPacientes:secretarias")
    success_message = "Secretaria criada com êxito."

class SecretariaEditarView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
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

class SecretariaDeletarView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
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


class RequisicaoListaView(LoginRequiredMixin, FiltroListaMixin, ListView):
    model = Requisicao
    template_name = "RequisicoesPacientes/requisicoes.html"
    context_object_name = "requisicoes"
    filtro_form_class = FiltroRequisicaoForm

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True).select_related("paciente")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Os cards mostram os totais gerais, independentes dos filtros
        requisicoes = Requisicao.objects.filter(is_active=True)

        context.update(
            {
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


class RequisicoesExcluidasListaView(LoginRequiredMixin, ListView):
    model = Requisicao
    template_name = "RequisicoesPacientes/requisicoes_excluidas.html"
    context_object_name = "requisicoes_excluidas"
    paginate_by = 10

    def get_queryset(self):
        return Requisicao.objects.filter(is_active=False).order_by("-deleted_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requisicoes_excluidas = self.object_list

        context.update(
            {
                "requisicoes_excluidas_qnt": requisicoes_excluidas.count(),
                "lista_colunas": [
                    "Excluída em",
                    "Paciente",
                    "Procedimento",
                    "Prioridade",
                    "Status",
                    "Ações",
                ],
            }
        )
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
        # Os cards mostram os totais gerais, independentes dos filtros.
        # distinct(): um paciente com 2 requisições pendentes conta uma vez só.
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


class PacientesExcluidosListaView(LoginRequiredMixin, ListView):
    model = Paciente
    template_name = "RequisicoesPacientes/pacientes_excluidos.html"
    context_object_name = "pacientes_excluidos"
    paginate_by = 10

    def get_queryset(self):
        return Paciente.objects.filter(is_active=False).order_by("-deleted_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pacientes_excluidos = self.object_list

        context.update(
            {
                "pacientes_excluidos_qnt": pacientes_excluidos.count(),
                "lista_colunas": [
                    "Excluído em",
                    "Nome",
                    "CPF",
                    "Cartão SUS",
                    "Ações",
                ],
            }
        )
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
