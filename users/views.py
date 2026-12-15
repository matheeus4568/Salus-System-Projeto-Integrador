from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, TemplateView, UpdateView

from RequisicoesPacientes.models import Secretaria

from .forms import FuncionarioCriarForm, FuncionarioEditarForm
from .models import CustomUser
from .permissoes import eh_admin, pode_editar_funcionario, pode_gerenciar_funcionarios
 
 
class UserLoginView(LoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = True  
 
    def form_invalid(self, form):
        messages.error(self.request, 'Usuário ou senha inválidos.')
        return super().form_invalid(form)
 
 
class UserLogoutView(LogoutView):
    # No Django 5+ o logout só aceita POST (use um <form method="post">).
    next_page = reverse_lazy('users:login')
 
 
class UserCadastroView(View):
    """O cadastro público foi desativado: qualquer um poderia se dar a função de
    Administrador. Agora os usuários são criados na tela da secretaria
    (Novo funcionário), pelo gestor ou pelo admin."""

    def get(self, request, *args, **kwargs):
        if eh_admin(request.user):
            return redirect("RequisicoesPacientes:secretarias")
        if request.user.is_authenticated:
            return redirect("RequisicoesPacientes:minhaSecretaria")
        messages.info(request, "Novos usuários são cadastrados pelo gestor da secretaria.")
        return redirect("users:login")

    post = get


class PerfilView(LoginRequiredMixin, TemplateView):
    """Mostra os dados do usuário logado."""
    template_name = 'users/perfil.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['usuario'] = self.request.user
        return context


# =====================================================================
# FUNCIONÁRIOS DA SECRETARIA (gestor da secretaria ou admin)
# =====================================================================

def url_da_secretaria(user, secretaria):
    """Admin volta para a secretaria pelo ID; gestor, para a 'minha secretaria'."""
    if secretaria and eh_admin(user):
        return reverse("RequisicoesPacientes:secretaria", args=[secretaria.pk])
    return reverse("RequisicoesPacientes:minhaSecretaria")


class FuncionarioCriarView(LoginRequiredMixin, CreateView):
    form_class = FuncionarioCriarForm
    template_name = "users/criar_funcionario.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.secretaria = get_object_or_404(Secretaria, pk=kwargs["secretariaId"])
        if not pode_gerenciar_funcionarios(request.user, self.secretaria):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "editor": self.request.user}

    def form_valid(self, form):
        form.instance.secretaria = self.secretaria
        response = super().form_valid(form)
        messages.success(self.request, f"Funcionário {self.object.nome_completo} cadastrado com êxito.")
        return response

    def get_success_url(self):
        return url_da_secretaria(self.request.user, self.secretaria)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "titulo": "Novo funcionário",
                "secretaria": self.secretaria,
                "voltar_url": url_da_secretaria(self.request.user, self.secretaria),
            }
        )
        return context


class FuncionarioEditarView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = FuncionarioEditarForm
    template_name = "users/criar_funcionario.html"
    pk_url_kwarg = "funcionarioId"
    context_object_name = "funcionario"

    def get_queryset(self):
        return CustomUser.objects.filter(is_active=True)

    def get_object(self, queryset=None):
        funcionario = super().get_object(queryset)
        if not pode_editar_funcionario(self.request.user, funcionario):
            raise PermissionDenied
        return funcionario

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "editor": self.request.user}

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Dados de {self.object.nome_completo} atualizados com êxito.")
        return response

    def get_success_url(self):
        return url_da_secretaria(self.request.user, self.object.secretaria)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "titulo": "Editar funcionário",
                "secretaria": self.object.secretaria,
                "voltar_url": url_da_secretaria(self.request.user, self.object.secretaria),
            }
        )
        return context


class FuncionarioExcluirView(LoginRequiredMixin, View):

    def post(self, request, funcionarioId):
        funcionario = get_object_or_404(CustomUser, pk=funcionarioId, is_active=True)
        if not pode_editar_funcionario(request.user, funcionario):
            raise PermissionDenied

        destino = url_da_secretaria(request.user, funcionario.secretaria)
        if funcionario.pk == request.user.pk:
            messages.error(request, "Você não pode excluir a sua própria conta.")
            return redirect(destino)

        funcionario.is_active = False
        funcionario.save(update_fields=["is_active"])
        messages.success(request, f"Funcionário {funcionario.nome_completo} excluído com êxito.")
        return redirect(destino)

