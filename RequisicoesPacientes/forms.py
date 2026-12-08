# meu_app/forms.py
from django import forms

from RequisicoesPacientes.constants import CHOICES_PRIORIDADE
from .models import Paciente, Requisicao
import json
from django.utils import timezone

from mvp_forms.widgets import TomSelect
from django_tomselect import TomSelectConfig, PluginDropdownHeader
from django_tomselect.forms import TomSelectModelChoiceField, TomSelectChoiceField


class PacienteForm(forms.ModelForm):
    deficiencias = forms.CharField(
        required=False,
        widget=forms.HiddenInput()
    )
    
    class Meta:
        model = Paciente
        fields = [
            'nome', 'racaCor', 'sexo', 'dataNascimento', 'telefone', 
            'nomeMae', 'municipioNascimento', 'cpf', 'rg', 'cartaoSus', 
            'comprovanteResidencia', 'observacoes', 'gestante', 'alergias', 
            'oncologico', 'deficiencias', 'especificidades',
            'end_estado', 'end_municipio', 'end_bairro', 'end_rua', 'end_numero'
        ]
        
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome completo do paciente'}),
            'racaCor': forms.TextInput(attrs={'placeholder': 'Ex: Branca, Parda, Preta...'}),
            'sexo': forms.TextInput(attrs={'placeholder': 'Ex: Masculino, Feminino'}),
            'telefone': forms.TextInput(attrs={'placeholder': '(00) 00000-0000'}),
            'nomeMae': forms.TextInput(attrs={'placeholder': 'Nome completo da mãe'}),
            'municipioNascimento': forms.TextInput(attrs={'placeholder': 'Cidade onde nasceu'}),
            'cpf': forms.TextInput(attrs={'placeholder': '000.000.000-00'}),
            'rg': forms.TextInput(attrs={'placeholder': '00.000.000-0'}),
            'cartaoSus': forms.TextInput(attrs={'placeholder': '000 0000 0000 0000'}),
            
            'dataNascimento': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            
            'comprovanteResidencia': forms.FileInput(attrs={'class': 'custom-file-input'}),
            
            'observacoes': forms.Textarea(attrs={'placeholder': 'Observações gerais...', 'rows': 3}),
            'alergias': forms.Textarea(attrs={'placeholder': 'Descreva as alergias...', 'rows': 2}),
            
            'end_estado': forms.TextInput(attrs={'placeholder': 'Ex: RN'}),
            'end_municipio': forms.TextInput(attrs={'placeholder': 'Ex: Natal'}),
            'end_bairro': forms.TextInput(attrs={'placeholder': 'Ex: Centro'}),
            'end_rua': forms.TextInput(attrs={'placeholder': 'Ex: Rua das Flores'}),
            'end_numero': forms.TextInput(attrs={'placeholder': 'Ex: 123'}),
            
            'gestante': forms.CheckboxInput(),
            'oncologico': forms.CheckboxInput(),
            
            #'deficiencias': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Lista de deficiências (JSON)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field.required:
                field.widget.attrs['class'] = field.widget.attrs.get('class', '') + ' required-field'
                
        # Carrega as deficiências existentes ao editar um paciente
        if self.instance and self.instance.pk:
            self.initial['deficiencias'] = json.dumps(
                self.instance.deficiencias or []
            )
            
    def clean_deficiencias(self):
        valor = self.cleaned_data.get('deficiencias') or '[]'

        try:
            dados = json.loads(valor)
        except (json.JSONDecodeError, TypeError):
            raise forms.ValidationError("Formato de deficiências inválido.")

        if not isinstance(dados, list):
            raise forms.ValidationError("As deficiências devem ser uma lista.")

        if not all(isinstance(item, str) and item.strip() for item in dados):
            raise forms.ValidationError(
                "Todas as deficiências devem ser textos válidos."
            )

        # Remove espaços extras e duplicatas, ignorando diferenças de maiúsculas.
        resultado = []
        valores_normalizados = set()

        for item in dados:
            item = item.strip()
            normalizado = item.casefold()

            if normalizado not in valores_normalizados:
                resultado.append(item)
                valores_normalizados.add(normalizado)

        return resultado

    def clean_cpf(self):
        cpf = self.cleaned_data.get('cpf')
        cpf_numeros = ''.join(filter(str.isdigit, cpf))
        if len(cpf_numeros) != 11:
            raise forms.ValidationError("O CPF deve conter 11 dígitos numéricos.")
        return cpf
    

class BaseRequisicaoForm(forms.ModelForm):
    paciente = TomSelectModelChoiceField(
            config=TomSelectConfig(
                attrs={
                "render": {
                    "item": "`<div>${escape(data.nome)} - ${escape(data.cpf)}</div>`"}
                },
                url="paciente-autocomplete",
                value_field='id',
                label_field='nome',
                minimum_query_length=1,
                placeholder="Digite o nome ou CPF do paciente",
                plugin_dropdown_header=PluginDropdownHeader(
                    title="",
                    label_field_label="Nome",
                    extra_columns={
                        "cpf": "CPF",
                    }
                )
            ),
            label="Paciente",
    )
    
    cid = TomSelectChoiceField(
        config=TomSelectConfig(
            attrs={
            "render": {
                "item": "`<div>${escape(data.value)} - ${escape(data.label)}</div>`"}
            },
            url="cid-autocomplete",
            value_field='value',
            label_field='label',
            minimum_query_length=1,
            placeholder="Digite o código CID",
            plugin_dropdown_header=PluginDropdownHeader(
                label_field_label="Doença",
                extra_columns={
                    "value": "Código",
                }
            )
        ),
        label="CID",
    )
    
    procedimento = TomSelectChoiceField(
        config=TomSelectConfig(
            attrs={
            "render": {
                "item": "`<div>${escape(data.value)} - ${escape(data.label)}</div>`"}
            },
            url="procedimento-autocomplete",
            value_field='value',
            label_field='label',
            minimum_query_length=1,
            placeholder="Digite o procedimento",
            plugin_dropdown_header=PluginDropdownHeader(
                label_field_label="Procedimento",
                extra_columns={
                    "value": "Código",
                }
            )
        ),
        label="Procedimento",
    )
    
    prioridade = forms.ChoiceField(
        choices=CHOICES_PRIORIDADE.items(),
        widget=TomSelect,
        label="Prioridade",
    )

    unidade_solicitante = TomSelectChoiceField(
        config=TomSelectConfig(
            attrs={
                "render": {
                    "item": "`<div>${escape(data.label)}</div>`"
                }
            },
            url="unidade-autocomplete",
            value_field='value',
            label_field='label',
            minimum_query_length=1,
            placeholder="Digite o nome da unidade",
            plugin_dropdown_header=PluginDropdownHeader(
                label_field_label="Unidade",
                extra_columns={
                    "value": "CNES",
                }
            )
        ),
        label="Unidade solicitante",
    )
    
    profissional_solicitante = TomSelectChoiceField(
        config=TomSelectConfig(
            url="profissional-autocomplete",
            value_field='value',
            label_field='label',
            filter_by=("unidade_solicitante", "value__startswith"),
            minimum_query_length=1,
            placeholder="Selecione primeiro a unidade",
        ),
        label="Profissional solicitante",
    )

    class Meta:
        model = Requisicao
        
        fields = [
            'paciente', 'cid', 'prioridade', 'procedimento', 
            'data_expedicao', 'profissional_solicitante', 
            'unidade_solicitante', 'observacoes', 'documentos'
        ]
        
        labels = {
            'paciente': 'Paciente',
            'cid': 'CID',
            'prioridade': 'Prioridade',
            'procedimento': 'Procedimento', 
            'data_expedicao': 'Data de expedição',
            'profissional_solicitante': 'Profissional solicitante',
            'unidade_solicitante': 'Unidade solicitante',
            'observacoes': 'Observações',
            'documentos': 'Documento'
        }
        
        widgets = {
            'data_expedicao': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'observacoes': forms.Textarea(attrs={'placeholder': 'Observações adicionais...', 'rows': 3}),
            'documentos': forms.FileInput(attrs={'class': 'custom-file-input'}),
        }
        
    def clean_profissional_solicitante(self):
            valor = self.cleaned_data.get("profissional_solicitante")
            if valor and "|" in valor:
                _, cns = valor.split("|", 1)
                return cns
            return valor

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class RequisicaoCreateForm(BaseRequisicaoForm):
    pass

class RequisicaoUpdateForm(BaseRequisicaoForm):
    class Meta(BaseRequisicaoForm.Meta):
        fields = BaseRequisicaoForm.Meta.fields + ['status'] 
        
        widgets = BaseRequisicaoForm.Meta.widgets.copy()
        widgets.update({
            'status': forms.Select(attrs={'class': 'custom-select'}),
        })

    def clean_data_marcada(self):
        data_marcada = self.cleaned_data.get('data_marcada')
        status = self.cleaned_data.get('status')
        
        if status == 'marcada' and not data_marcada:
            raise forms.ValidationError("A data de marcação é obrigatória quando o status é 'Marcada'.")
            
        return data_marcada
