"""Regras de acesso por função (CHOICES_FUNCAO: admin, gestor, funcionario).

- admin: vê a lista de secretarias, entra em qualquer uma e gerencia os funcionários dela.
- gestor: entra direto na própria secretaria e gerencia os funcionários dela.
- funcionario: só visualiza os dados da própria secretaria.
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


def eh_admin(user):
    return user.is_authenticated and (user.is_superuser or user.funcao == "admin")


def eh_gestor(user):
    return user.is_authenticated and user.funcao == "gestor"


def pode_gerenciar_funcionarios(user, secretaria):
    """Admin gerencia qualquer secretaria; gestor, só a dele."""
    if secretaria is None:
        return False
    if eh_admin(user):
        return True
    return eh_gestor(user) and user.secretaria_id == secretaria.pk


def pode_editar_funcionario(user, funcionario):
    """Gestor não mexe em administradores nem em gente de outra secretaria."""
    if eh_admin(user):
        return True
    if funcionario.is_superuser or funcionario.funcao == "admin":
        return False
    return pode_gerenciar_funcionarios(user, funcionario.secretaria)


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Sem login -> tela de login; logado sem ser admin -> 403."""

    def test_func(self):
        return eh_admin(self.request.user)
