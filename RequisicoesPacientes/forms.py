from django import forms
from .models import Secretaria

class SecretariaForm(forms.ModelForm):
    class Meta:
        model = Secretaria
        fields = ['nome_secretaria', 'end_municipio', 'end_estado', 'end_bairro', 'end_rua', 'end_numero', 'telefone', 'codigo_ibge']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.disabled = True
