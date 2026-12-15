from django import forms
from django.contrib.auth.forms import UserCreationForm
from mvp_forms.widgets import TomSelect

from RequisicoesPacientes.constants import CHOICES_FUNCAO, CHOICES_SEXO
from core.mixins import IndicadorMixin

from .models import CustomUser, Secretaria


class CustomUserCreationForm(UserCreationForm):
    sexo = forms.ChoiceField(
        choices=[("", "Selecione o sexo"), *CHOICES_SEXO.items()],
        widget=TomSelect(placeholder="Selecione o sexo"),
        label="Sexo",
    )
    funcao = forms.ChoiceField(
        choices=[("", "Selecione a função"), *CHOICES_FUNCAO.items()],
        widget=TomSelect(placeholder="Selecione a função"),
        label="Função",
    )
    secretaria = forms.ModelChoiceField(
        queryset=Secretaria.objects.all(),
        required=False,
        empty_label="Selecione a secretaria",
        widget=TomSelect(placeholder="Selecione a secretaria"),
        label="Secretaria",
    )

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = (
            "nome_completo",
            "sexo",
            "data_nascimento",
            "funcao",
            "secretaria",
            "email",
            "celular",
            "cpf",
            "username",
            "foto_perfil",
        )
        widgets = {
            # format ISO: o <input type="date"> só reexibe o valor nesse formato
            "data_nascimento": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 1. Labels
        labels = {
            "nome_completo": "Nome",
            "email": "E-mail",
            "celular": "Celular",
            "cpf": "CPF",
            "data_nascimento": "Data de Nascimento",
            "foto_perfil": "Foto de Perfil",
            "username": "Nome de Usuário",
            "password1": "Senha",
            "password2": "Confirmação de Senha",
        }
        for field_name, label in labels.items():
            if field_name in self.fields:
                self.fields[field_name].label = label

        # O UserCreationForm põe autofocus no username; o foco vai para o 1º campo
        self.fields["username"].widget.attrs.pop("autofocus", None)
        self.fields["nome_completo"].widget.attrs["autofocus"] = True

        # 2. Placeholders
        placeholders = {
            "nome_completo": "Escreva o nome",
            "email": "exemplo@exemplo.com",
            "celular": "(00) 00000-0000",
            "cpf": "000.000.000-00",
            "username": "Nome de usuário",
            "password1": "Digite uma senha",
            "password2": "Repita a senha",
        }
        for field_name, placeholder in placeholders.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs["placeholder"] = placeholder

        # 3. form-control apenas nos inputs comuns; selects (TomSelect) e o
        #    input de arquivo já têm estilo próprio.
        for field in self.fields.values():
            if isinstance(field.widget, (TomSelect, forms.ClearableFileInput)):
                continue
            existing_class = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{existing_class} form-control".strip()


# ---------------------------------------------------------------------------
# Funcionários da secretaria
# ---------------------------------------------------------------------------

# Funções que um gestor pode atribuir
FUNCOES_GESTOR = ("funcionario", "gestor")


def _ajustar_funcao(form, editor, editando_a_si=False):
    from .permissoes import eh_admin

    campo = form.fields["funcao"]
    if not eh_admin(editor):
        campo.choices = [(k, v) for k, v in campo.choices if k in ("", *FUNCOES_GESTOR)]
    if editando_a_si:
        campo.disabled = True
        campo.help_text = "Você não pode alterar a sua própria função."


class FuncionarioCriarForm(IndicadorMixin, CustomUserCreationForm):
    """Cadastro de funcionário: a secretaria vem da URL, não do formulário."""

    class Meta(CustomUserCreationForm.Meta):
        fields = (
            "nome_completo",
            "sexo",
            "data_nascimento",
            "funcao",
            "email",
            "celular",
            "cpf",
            "username",
        )

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("secretaria", None)
        self.fields.pop("foto_perfil", None)
        _ajustar_funcao(self, editor)
        
        # mascaras adicionadas aos inputs
        mascaras = {
            "cpf": "000.000.000-00",
            "celular": "(00) 00000-0000",
        }
        for field_name, mascara in mascaras.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs["data-mask"] = mascara


class FuncionarioEditarForm(forms.ModelForm):
    """Edição dos dados do funcionário."""

    sexo = forms.ChoiceField(
        choices=[("", "Selecione o sexo"), *CHOICES_SEXO.items()],
        widget=TomSelect(placeholder="Selecione o sexo"),
        label="Sexo",
    )
    funcao = forms.ChoiceField(
        choices=[("", "Selecione a função"), *CHOICES_FUNCAO.items()],
        widget=TomSelect(placeholder="Selecione a função"),
        label="Função",
    )
    secretaria = forms.ModelChoiceField(
        queryset=Secretaria.objects.all(),
        required=False,
        empty_label="Sem secretaria",
        widget=TomSelect(placeholder="Selecione a secretaria"),
        label="Secretaria",
    )

    class Meta:
        model = CustomUser
        fields = (
            "nome_completo",
            "sexo",
            "data_nascimento",
            "funcao",
            "secretaria",
            "email",
            "celular",
            "cpf",
            "username",
        )
        labels = {
            "nome_completo": "Nome",
            "email": "E-mail",
            "cpf": "CPF",
            "data_nascimento": "Data de Nascimento",
            "username": "Nome de Usuário",
        }
        widgets = {
            "data_nascimento": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
            "celular": forms.TextInput(
                attrs={"placeholder": "(00) 00000-0000", "data-mask": "(00) 00000-0000"}
            ),
            "cpf": forms.TextInput(
                attrs={"placeholder": "000.000.000-00", "data-mask": "000.000.000-00"}
            ),
        }

    def __init__(self, *args, editor=None, **kwargs):
        from .permissoes import eh_admin

        super().__init__(*args, **kwargs)
        if not eh_admin(editor):
            # Gestor não transfere funcionário para outra secretaria
            self.fields.pop("secretaria")
        _ajustar_funcao(
            self,
            editor,
            editando_a_si=editor is not None and editor.pk == self.instance.pk,
        )

        for field in self.fields.values():
            if isinstance(field.widget, TomSelect):
                continue
            existing_class = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{existing_class} form-control".strip()
