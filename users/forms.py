from django import forms
from django.contrib.auth.forms import UserCreationForm
from mvp_forms.widgets import TomSelect

from RequisicoesPacientes.constants import CHOICES_FUNCAO, CHOICES_SEXO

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
    # No model a secretaria é opcional (null/blank); o form segue o model para
    # que o cadastro funcione mesmo antes de existir alguma secretaria no banco.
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
            'nome_completo', 'sexo', 'data_nascimento', 'funcao', 'secretaria',
            'email', 'celular', 'cpf', 'username', 'foto_perfil',
        )
        widgets = {
            # format ISO: o <input type="date"> só reexibe o valor nesse formato
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 1. Labels
        labels = {
            'nome_completo': 'Nome',
            'email': 'E-mail',
            'celular': 'Celular',
            'cpf': 'CPF',
            'data_nascimento': 'Data de Nascimento',
            'foto_perfil': 'Foto de Perfil',
            'username': 'Nome de Usuário',
            'password1': 'Senha',
            'password2': 'Confirmação de Senha',
        }
        for field_name, label in labels.items():
            if field_name in self.fields:
                self.fields[field_name].label = label

        # O UserCreationForm põe autofocus no username; o foco vai para o 1º campo
        self.fields['username'].widget.attrs.pop('autofocus', None)
        self.fields['nome_completo'].widget.attrs['autofocus'] = True

        # 2. Placeholders
        placeholders = {
            'nome_completo': 'Escreva o nome',
            'email': 'exemplo@exemplo.com',
            'celular': '(00) 00000-0000',
            'cpf': '000.000.000-00',
            'username': 'Nome de usuário',
            'password1': 'Digite uma senha',
            'password2': 'Repita a senha',
        }
        for field_name, placeholder in placeholders.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs['placeholder'] = placeholder

        # 3. form-control apenas nos inputs comuns; selects (TomSelect) e o
        #    input de arquivo já têm estilo próprio.
        for field in self.fields.values():
            if isinstance(field.widget, (TomSelect, forms.ClearableFileInput)):
                continue
            existing_class = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{existing_class} form-control".strip()
