from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import PacienteForm, RequisicaoCreateForm, RequisicaoUpdateForm
from .models import Paciente, Requisicao, Secretaria
from .constants import *

from core.mixins import SuccessMessageMixin

class HomeView(LoginRequiredMixin, ListView):
    modelR = Requisicao
    modelP = Paciente
    template_name = "RequisicoesPacientes/home.html"
    
    def get_queryset(self):
            return Requisicao.objects.all()
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requisicoes = Requisicao.objects.filter(is_active=True)  # <-- Filtro
        pacientes = Paciente.objects.filter(is_active=True)  # <-- Filtro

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
                "pacientes_totais": pacientes.count(),
            }
        )
        return context

# =====================================================================
# REQUISIÇÕES
# =====================================================================


class RequisicaoListaView(LoginRequiredMixin, ListView):
    model = Requisicao
    template_name = "RequisicoesPacientes/requisicoes.html"
    context_object_name = "requisicoes"

    def get_queryset(self):
        return Requisicao.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requisicoes = self.object_list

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
        return reverse("RequisicoesPacientes:requisicao", kwargs={"requisicaoId": self.object.pk})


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
        # Igual à versão original: GET não exclui, só volta para os detalhes
        # (e devolve 404 se a requisição não existir).
        self.object = self.get_object()
        return redirect("requisicao", requisicaoId=self.object.pk)

def requisicao_historico(request, requisicaoId):
    requisicao = get_object_or_404(Requisicao, id=requisicaoId)
    historico = requisicao.history.all().order_by('-history_date')
    return render(request, 'RequisicoesPacientes/historico.html', {
        'objeto': requisicao,
        'historico': historico,
    })


# =====================================================================
# PACIENTES
# =====================================================================


class PacienteListaView(LoginRequiredMixin, ListView):
    model = Paciente
    template_name = "RequisicoesPacientes/pacientes.html"
    context_object_name = "pacientes"

    def get_queryset(self):
        return Paciente.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pacientes = self.object_list

        context.update(
            {
                "pacientes_totais": pacientes.count(),
                "pacientes_requisicoes_pendentes": pacientes.filter(
                    requisicoes__status="pendente"
                ).count(),
                "pacientes_requisicoes_marcadas": pacientes.filter(
                    requisicoes__status="marcada"
                ).count(),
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
        form.instance.secretaria = Secretaria.objects.first()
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
        return reverse("RequisicoesPacientes:paciente", kwargs={"pacienteId": self.object.pk})


class PacienteDeletarView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Paciente
    pk_url_kwarg = "pacienteId"
    success_url = reverse_lazy("RequisicoesPacientes:pacientes")
    success_message = "Paciente excluído com êxito."

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return redirect("paciente", pacienteId=self.object.pk)


def paciente_historico(request, pacienteId):
    paciente = get_object_or_404(Paciente, id=pacienteId)
    historico = paciente.history.all().order_by('-history_date')
    return render(request, 'RequisicoesPacientes/historico.html', {
        'objeto': paciente,
        'historico': historico,
    })


from django_tomselect.autocompletes import AutocompleteModelView, AutocompleteIterablesView

class PacienteAutocomplete(AutocompleteModelView):
    model = Paciente
    search_lookups = ['nome__icontains', 'cpf__icontains']
    value_fields = ['id', 'nome', 'cpf']
    allow_anonymous = True

class CidAutocompleteView(AutocompleteIterablesView):
    iterable = CHOICES_CID

class ProcedimentoAutocomplete(AutocompleteIterablesView):
    iterable = CHOICES_PROCEDIMENTO
    
class UnidadeAutocomplete(AutocompleteIterablesView):
    iterable = UNIDADES_RN
    allow_anonymous = True

class ProfissionalAutocomplete(AutocompleteIterablesView):
    allow_anonymous = True
    iterable = [
        (
            f'{PROFISSIONAL_UNIDADE_MAP[cns]}|{cns}',
            f'{d["nome"]} — CNS {cns}'
        )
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