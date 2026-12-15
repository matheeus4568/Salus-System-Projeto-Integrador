# meu_app/forms.py
from django import forms

from RequisicoesPacientes.constants import CHOICES_PRIORIDADE, CHOICES_SEXO, CHOICES_RAÇA_COR
from .models import Paciente, Requisicao
import json
from django.utils import timezone
from django.contrib.auth import get_user_model
from mvp_forms.widgets import TomSelect

from mvp_forms.widgets import TomSelect
from django_tomselect import TomSelectConfig, PluginDropdownHeader
from django_tomselect.forms import TomSelectModelChoiceField, TomSelectChoiceField, TomSelectMultipleChoiceField

class TagsField(TomSelectMultipleChoiceField):
    def clean(self, value):
        if self.required and not value:
            raise forms.ValidationError(
                self.error_messages["required"], code="required"
            )
        return list(value or [])


class PacienteForm(forms.ModelForm):
    deficiencias = forms.CharField(
        required=False,
        widget=forms.HiddenInput()
    )
    
    sexo = forms.ChoiceField(
        choices=CHOICES_SEXO.items(),
        widget=TomSelect,
        label="Sexo",
    )
    
    raca_cor = forms.ChoiceField(
        choices=CHOICES_RAÇA_COR.items(),
        widget=TomSelect,
        label="Raça/cor",
    )
    
    municipioNascimento = TomSelectChoiceField(
        config=TomSelectConfig(
            url="RequisicoesPacientes:municipio-autocomplete",
            value_field='value',
            label_field='label',
            minimum_query_length=1,
            placeholder="Digite o nome do município",
        ),
        label="Município de nascimento",
    )
    
    end_estado = TomSelectChoiceField(
        config=TomSelectConfig(
            url="RequisicoesPacientes:estado-autocomplete",
            value_field='value',
            label_field='label',
            minimum_query_length=1,
            placeholder="Selecione o estado",
        ),
        label="Estado",
    )

    end_municipio = TomSelectChoiceField(
        config=TomSelectConfig(
            url="RequisicoesPacientes:municipio-autocomplete",
            value_field='value',
            label_field='label',
            minimum_query_length=1,
            filter_by=("end_estado", "value__startswith"), 
            placeholder="Selecione o estado primeiro",
        ),
        label="Município",
    )

    end_bairro = TomSelectChoiceField(
        config=TomSelectConfig(
            url="RequisicoesPacientes:bairro-autocomplete",
            value_field='value',
            label_field='label',
            filter_by=("end_municipio", "value__startswith"),
            placeholder="Selecione o município primeiro",
        ),
        label="Bairro",
    )
    
    alergias = TagsField(
        config=TomSelectConfig(
            url="RequisicoesPacientes:alergia-autocomplete",
            value_field='value',
            label_field='label',
            placeholder="Selecione ou digite uma alergia...",
            create=True,  # <-- Permite criar novas opções
        ),
        label="Alergias",
        required=False,
    )

    deficiencias = TagsField(
        config=TomSelectConfig(
            url="RequisicoesPacientes:deficiencia-autocomplete",
            value_field='value',
            label_field='label',
            placeholder="Selecione ou digite uma deficiência...",
            create=True,  # <-- Permite criar novas opções
        ),
        label="Deficiências",
        required=False,
    )


    class Meta:
        model = Paciente
        fields = [
            'nome', 'raca_cor', 'sexo', 'dataNascimento', 'celular', 
            'nomeMae', 'municipioNascimento', 'cpf', 'rg', 'cartaoSus', 
            'comprovanteResidencia', 'observacoes', 'gestante', 'alergias', 
            'oncologico', 'deficiencias', 'especificidades',
            'end_estado', 'end_municipio', 'end_bairro', 'end_rua', 'end_numero'
        ]
        
        labels = {
            'nome': 'Nome',
            'raca_cor': 'Raça/cor',
            'sexo': 'Sexo',
            'dataNascimento': 'Data de nascimento',
            'celular': 'Celular',
            'nomeMae': 'Nome da mãe',
            'municipioNascimento': 'Município de nascimento',
            'cpf': 'CPF',
            'rg': 'RG',
            'cartaoSus': 'Cartão SUS',
            'comprovanteResidencia': 'Comprovante de residência',
            'observacoes': 'Observações',
            'gestante': 'Gestante',
            'alergias': 'Alergias',
            'oncologico': 'Oncológico',
            'deficiencias': 'Deficiências (JSON)',
            'especificidades': 'Especificidades (JSON)',
            'end_estado': 'Estado',
            'end_municipio': 'Município',
            'end_bairro': 'Bairro',
            'end_rua': 'Rua',
            'end_numero': 'Número'
        }
        
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome completo do paciente'}),
            'nomeMae': forms.TextInput(attrs={'placeholder': 'Nome completo da mãe'}),
            
            'celular': forms.TextInput(attrs={
                'placeholder': '(00) 00000-0000',
                'data-mask': '(00) 00000-0000'
            }),
            
            'cpf': forms.TextInput(attrs={
                'placeholder': '000.000.000-00',
                'data-mask': '000.000.000-00'
            }),
            
            'rg': forms.TextInput(attrs={
                'placeholder': '000.000.000-0',
                'data-mask': '000.000.000-9'
            }),
            
            'cartaoSus': forms.TextInput(attrs={
                'placeholder': '000 0000 0000 0000',
                'data-mask': '000 0000 0000 0000'
            }),
            
            
            'dataNascimento': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'comprovanteResidencia': forms.FileInput(attrs={'class': 'custom-file-input'}),
            'observacoes': forms.Textarea(attrs={'placeholder': 'Digite as observações', 'rows': 3}),
            'end_rua': forms.TextInput(attrs={'placeholder': 'Digite o nome da rua'}),
            'end_numero': forms.NumberInput(attrs={'placeholder': 'Digite o número da residência'}),
            
            'gestante': forms.CheckboxInput(),
            'oncologico': forms.CheckboxInput(),
            
            #'deficiencias': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Lista de deficiências (JSON)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field.required:
                field.widget.attrs['class'] = field.widget.attrs.get('class', '') + ' required-field'
        
        #Add opção vazia nos selects inicialmente
        campos_com_vazio = ['sexo', 'raca_cor'] 

        for nome_campo in campos_com_vazio:
            if nome_campo in self.fields:
                campo = self.fields[nome_campo]
                
                if hasattr(campo, 'choices'):
                    escolhas_originais = list(campo.choices)
                    campo.choices = [("", f"Selecione {campo.label.lower()}")] + escolhas_originais
                
                if not self.instance.pk:
                    self.initial[nome_campo] = ''
                
        if self.instance and self.instance.pk:
            self.initial['deficiencias'] = json.dumps(
                self.instance.deficiencias or []
            )
            
    def clean_municipioNascimento(self):
        valor = self.cleaned_data.get('municipioNascimento')
        # Remove o prefixo do estado (ex: "RN_2408102" -> "2408102")
        if valor and "_" in valor:
            return valor.split("_", 1)[1]
        return valor

    def clean_end_municipio(self):
        valor = self.cleaned_data.get('end_municipio')
        # Remove o prefixo do estado (ex: "RN_2408102" -> "2408102")
        if valor and "_" in valor:
            return valor.split("_", 1)[1]
        return valor

    def clean_end_bairro(self):
        valor = self.cleaned_data.get('end_bairro')
        # Remove o prefixo do município (ex: "RN_2408102_centro" -> "centro")
        if valor and "_" in valor:
            # Pega tudo depois do último underline
            return valor.rsplit("_", 1)[1]
        return valor
    
    def clean_alergias(self):
        # O TomSelect múltiplo retorna uma lista. Vamos juntar em string para o TextField.
        valor = self.cleaned_data.get('alergias')
        if valor:
            return ", ".join(valor) # ou "|".join(valor) se preferir
        return ""

    def clean_deficiencias(self):
        # O JSONField já aceita uma lista, então o clean padrão do TomSelect resolve.
        # Se você precisar de alguma validação extra, pode fazer aqui.
        return self.cleaned_data.get('deficiencias') or []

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
                url="RequisicoesPacientes:paciente-autocomplete",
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
            url="RequisicoesPacientes:cid-autocomplete",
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
            url="RequisicoesPacientes:procedimento-autocomplete",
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
            url="RequisicoesPacientes:unidade-autocomplete",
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
            url="RequisicoesPacientes:profissional-autocomplete",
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
            'observacoes': forms.Textarea(attrs={'placeholder': 'Digite as observações...', 'rows': 3}),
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

user = get_user_model()

class EditarMeusDadosForm(forms.ModelForm):
    class Meta:
        model = user
        fields = [
            'nome_completo',
            'sexo',
            'data_nascimento',
            'foto_perfil',
            'email',
            'celular',
            'cpf',
        ]
        labels = {
            'nome_completo':'Nome',
            'sexo':'Sexo',
            'data_nascimento':'Data de Nascimento',
            'foto_perfil':'Foto do perfil',
            'email':'Email',
            'celular':'Celular',
            'cpf':'CPF',
        }
        widgets = {
            'sexo': forms.Select(attrs={'class': 'custom-select'}),
            'data_nascimento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            )
        }