# meu_app/forms.py
from django import forms

from RequisicoesPacientes.constants import *
from RequisicoesPacientes.validators import validate_file_extension, validate_file_size
from .models import Paciente, Requisicao, Secretaria
import json
from django.utils import timezone
from django.contrib.auth import get_user_model

from mvp_forms.widgets import TomSelect
from django_tomselect import TomSelectConfig, PluginDropdownHeader
from django_tomselect.forms import TomSelectModelChoiceField, TomSelectChoiceField, TomSelectMultipleChoiceField
from core.mixins import IndicadorMixin

class TagsField(TomSelectMultipleChoiceField):
    def clean(self, value):
        if self.required and not value:
            raise forms.ValidationError(
                self.error_messages["required"], code="required"
            )
        return list(value or [])
    


# ---------------------------------------------------------------------------
# Endereço: no banco ficam só partes da chave dos choices
#   CHOICES_MUNICIPIOS: "RN_2408102"             -> salvo "2408102" (código IBGE)
#   CHOICES_BAIRROS:    "RN_2408102_ponta_negra" -> salvo "ponta_negra"
# As funções abaixo fazem a conversão nos dois sentidos.
# ---------------------------------------------------------------------------

def chave_municipio(codigo_ibge, uf=None):
    """'2408102' -> 'RN_2408102' (procura em todos os estados se a UF não vier)."""
    if not codigo_ibge:
        return None
    if uf and f"{uf}_{codigo_ibge}" in CHOICES_MUNICIPIOS:
        return f"{uf}_{codigo_ibge}"
    for chave in CHOICES_MUNICIPIOS:
        if chave.split("_", 1)[1] == str(codigo_ibge):
            return chave
    return None


def chave_bairro(chave_mun, slug):
    """('RN_2408102', 'ponta_negra') -> 'RN_2408102_ponta_negra'."""
    if not chave_mun or not slug:
        return None
    chave = f"{chave_mun}_{slug}"
    return chave if chave in CHOICES_BAIRROS else None


def _opcao(chave, choices):
    """{'value', 'label'} para o Tom Select, ou None se a chave não existir."""
    if not chave:
        return None
    return {"value": chave, "label": choices.get(chave, chave)}


class PacienteForm(IndicadorMixin, forms.ModelForm):
    indicador_modo = 'optional'
    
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
    
    municipio_nascimento = TomSelectChoiceField(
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
            create=True,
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
            create=True,
        ),
        label="Deficiências",
        required=False,
    )


    class Meta:
        model = Paciente
        fields = [
            'nome', 'raca_cor', 'sexo', 'data_nascimento', 'celular', 'email',
            'nome_mae', 'municipio_nascimento', 'cpf', 'doc_cpf', 'rg', 'doc_rg', 'cartao_sus', 'doc_cartao_sus',
            'comprovante_residencia', 'observacoes', 'gestante', 'alergias', 
            'oncologico', 'deficiencias', 'especificidades',
            'end_estado', 'end_municipio', 'end_bairro', 'end_rua', 'end_numero'
        ]
        
        labels = {
            'nome': 'Nome',
            'racaCor': 'Raça/cor',
            'sexo': 'Sexo',
            'data_nascimento': 'Data de nascimento',
            'celular': 'Celular',
            'email': 'E-mail',
            'nome_mae': 'Nome da mãe',
            'municipio_nascimento': 'Município de nascimento',
            'cpf': 'CPF',
            'doc_cpf': 'Documento do CPF',
            'rg': 'RG',
            'doc_rg': 'Documento do RG',
            'cartao_sus': 'Cartão SUS',
            'doc_cartao_sus': 'Documento do Cartão SUS',
            'comprovante_residencia': 'Comprovante de residência',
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
            'nome_mae': forms.TextInput(attrs={'placeholder': 'Nome completo da mãe'}),
            
            'celular': forms.TextInput(attrs={
                'placeholder': '(00) 00000-0000',
                'data-mask': '(00) 00000-0000'
            }),
            
            'email': forms.EmailInput(attrs={'placeholder': 'exemplo@dominio.com'}),
            
            'cpf': forms.TextInput(attrs={
                'placeholder': '000.000.000-00',
                'data-mask': '000.000.000-00'
            }),
            
            'rg': forms.TextInput(attrs={
                'placeholder': '000.000.000-0',
                'data-mask': '000.000.000-9'
            }),
            
            'cartao_sus': forms.TextInput(attrs={
                'placeholder': '000 0000 0000 0000',
                'data-mask': '000 0000 0000 0000'
            }),
            
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            
            'comprovante_residencia': forms.FileInput(attrs={
                'class': 'custom-file-input',
                'accept': '.pdf,.jpg,.jpeg,.png'
                }),
            'doc_cpf': forms.FileInput(attrs={
                'class': 'custom-file-input',
                'accept': '.pdf,.jpg,.jpeg,.png'
                }),
            'doc_rg': forms.FileInput(attrs={
                'class': 'custom-file-input',
                'accept': '.pdf,.jpg,.jpeg,.png'
                }),
            'doc_cartao_sus': forms.FileInput(attrs={
                'class': 'custom-file-input',
                'accept': '.pdf,.jpg,.jpeg,.png'
                }),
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
        
        # Aplica validadores nos campos de arquivo
        file_fields = ['doc_cpf', 'doc_rg', 'doc_cartao_sus', 'comprovante_residencia']
        for field_name in file_fields:
            if field_name in self.fields:
                self.fields[field_name].validators.extend([
                    validate_file_size,
                    validate_file_extension
                ])

        # Opções vazias para criação
        campos_com_vazio = ['sexo', 'raca_cor'] 
        for nome_campo in campos_com_vazio:
            if nome_campo in self.fields and hasattr(self.fields[nome_campo], 'choices'):
                campo = self.fields[nome_campo]
                escolhas_originais = list(campo.choices)
                campo.choices = [("", f"Selecione {campo.label.lower()}")] + escolhas_originais
                if not self.instance.pk:
                    self.initial[nome_campo] = ''

    def get_initial_tomselect_data(self):
        data = {}
        if not self.instance or not self.instance.pk:
            return data

        # Município de nascimento (o estado de nascimento não é salvo: procura em todos)
        opcao = _opcao(chave_municipio(self.instance.municipio_nascimento), CHOICES_MUNICIPIOS)
        if opcao:
            data['id_municipio_nascimento'] = opcao

        # Endereço: estado -> município -> bairro
        uf = self.instance.end_estado
        if uf:
            data['id_end_estado'] = {'value': uf, 'label': CHOICES_ESTADOS.get(uf, uf)}

        chave_mun = chave_municipio(self.instance.end_municipio, uf)
        opcao = _opcao(chave_mun, CHOICES_MUNICIPIOS)
        if opcao:
            data['id_end_municipio'] = opcao

        opcao = _opcao(chave_bairro(chave_mun, self.instance.end_bairro), CHOICES_BAIRROS)
        if opcao:
            data['id_end_bairro'] = opcao

        # Para alergias (múltiplo)
        if self.instance.alergias:
            valores = [a.strip() for a in self.instance.alergias.split(',')]
            # Mapeia cada valor para seu label
            lista_com_labels = [{'value': v, 'label': CHOICES_ALERGIAS.get(v, v)} for v in valores]
            data['id_alergias'] = lista_com_labels
            
        # Para deficiências (múltiplo)
        if self.instance.deficiencias:
            valores = self.instance.deficiencias
            lista_com_labels = [{'value': v, 'label': CHOICES_DEFICIENCIAS.get(v, v)} for v in valores]
            data['id_deficiencias'] = lista_com_labels
            
        return data

    def clean_municipio_nascimento(self):
        valor = self.cleaned_data.get('municipio_nascimento')
        # Remove o prefixo do estado (ex: "RN_2408102" -> "2408102")
        if valor and "_" in valor:
            return valor.split("_", 1)[1]
        return valor
    
    def clean_celular(self):
        celular = self.cleaned_data.get('celular')
        numeros = ''.join(filter(str.isdigit, celular))
        if len(numeros) not in (10, 11):
            raise forms.ValidationError("O celular deve conter 10 ou 11 dígitos.")
        return celular

    def clean_end_municipio(self):
        valor = self.cleaned_data.get('end_municipio')
        # Remove o prefixo do estado (ex: "RN_2408102" -> "2408102")
        if valor and "_" in valor:
            return valor.split("_", 1)[1]
        return valor

    def clean_end_bairro(self):
        valor = self.cleaned_data.get('end_bairro')
        if valor and valor.count("_") >= 2:
            return valor.split("_", 2)[2]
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
    

class BaseRequisicaoForm(IndicadorMixin, forms.ModelForm):
    indicador_modo = 'optional'
    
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
            'unidade_solicitante', 'observacoes', 'documento'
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
            'documento': 'Folha da requisição'
        }
        
        widgets = {
            'data_expedicao': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'observacoes': forms.Textarea(attrs={'placeholder': 'Digite as observações...', 'rows': 3}),
            'documento': forms.FileInput(attrs={
                'class': 'custom-file-input'
                ,'accept': '.pdf,.jpg,.jpeg,.png'
                }),
        }
        
    def clean_profissional_solicitante(self):
            valor = self.cleaned_data.get("profissional_solicitante")
            if valor and "|" in valor:
                _, cns = valor.split("|", 1)
                return cns
            return valor

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        #PARA EDIÇÃO
        if self.instance and self.instance.pk:
            # Re-adiciona o prefixo do CNES ao profissional
            if self.instance.profissional_solicitante:
                cns = self.instance.profissional_solicitante
                # Busca o CNES no mapa
                cnes = PROFISSIONAL_UNIDADE_MAP.get(cns)
                if cnes:
                    self.initial['profissional_solicitante'] = f"{cnes}|{cns}"
            
            # A unidade salva o CNES direto, então não precisa de ajuste
            if self.instance.unidade_solicitante:
                self.initial['unidade_solicitante'] = self.instance.unidade_solicitante
            
        file_fields = ['documento']
        for field_name in file_fields:
            if field_name in self.fields:
                self.fields[field_name].validators.extend([
                    validate_file_size,
                    validate_file_extension
                ])
        
    def get_initial_tomselect_data(self):
        data = {}
        if not self.instance or not self.instance.pk:
            return data

        # 1. PACIENTE
        if self.instance.paciente:
            data['id_paciente'] = {
                'value': self.instance.paciente.id,
                'label': self.instance.paciente.nome,
                'nome': self.instance.paciente.nome,
                'cpf': self.instance.paciente.cpf or "" # Garante que não seja None
            }

        # 2. CID
        if self.instance.cid:
            data['id_cid'] = {
                'value': self.instance.cid,
                'label': CHOICES_CID.get(self.instance.cid, self.instance.cid)
            }

        # 3. PROCEDIMENTO
        if self.instance.procedimento:
            data['id_procedimento'] = {
                'value': self.instance.procedimento,
                'label': CHOICES_PROCEDIMENTO.get(self.instance.procedimento, self.instance.procedimento)
            }

        # 4. UNIDADE
        if self.instance.unidade_solicitante:
            data['id_unidade_solicitante'] = {
                'value': self.instance.unidade_solicitante,
                'label': UNIDADES_RN.get(self.instance.unidade_solicitante, self.instance.unidade_solicitante)
            }

        # 5. PROFISSIONAL
        if self.instance.profissional_solicitante:
            cns = self.instance.profissional_solicitante
            cnes = PROFISSIONAL_UNIDADE_MAP.get(cns)
            if cnes:
                nome = PROFISSIONAIS_AUTORIZADOS.get(cns, {}).get("nome", cns)
                data['id_profissional_solicitante'] = {
                    'value': f"{cnes}|{cns}",
                    'label': f"{nome} — CNS {cns}"
                }
        
        return data


class RequisicaoCreateForm(BaseRequisicaoForm):
    pass

class RequisicaoUpdateForm(BaseRequisicaoForm):
    status = forms.ChoiceField(
        choices=CHOICES_STATUS.items(),
        widget=TomSelect,
        label="Status",
    )
    
    data_marcada = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        label="Marcada para",
    )
    
    class Meta(BaseRequisicaoForm.Meta):
        fields = BaseRequisicaoForm.Meta.fields + ['status', 'data_marcada']
        labels = BaseRequisicaoForm.Meta.labels.copy()
        labels.update({
            'status': 'Status',
            'data_marcada': 'Data de marcação',
        })
        widgets = BaseRequisicaoForm.Meta.widgets.copy()
        widgets.update({
            'data_marcada': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        })

    def clean_data_marcada(self):
        data_marcada = self.cleaned_data.get('data_marcada')
        status = self.cleaned_data.get('status')
        
        if status == 'Marcada' and not data_marcada:
            raise forms.ValidationError("A data de marcação é obrigatória quando o status é 'Marcada'.")
            
        return data_marcada

class SecretariaForm(IndicadorMixin, forms.ModelForm):
    indicador_modo = 'optional'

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

    class Meta:
        model = Secretaria
        fields = [
            'nome_secretaria', 'telefone',
            'end_estado', 'end_municipio', 'end_bairro',
            'end_rua', 'end_numero',
        ]
        labels = {
            'nome_secretaria': 'Nome da secretaria',
            'telefone': 'Telefone',
            'end_estado': 'Estado',
            'end_municipio': 'Município',
            'end_bairro': 'Bairro',
            'end_rua': 'Rua',
            'end_numero': 'Número',
        }
        widgets = {
            'nome_secretaria': forms.TextInput(attrs={'placeholder': 'Nome da secretaria'}),
            'telefone': forms.TextInput(attrs={
                'placeholder': '(00) 00000-0000',
                'data-mask': '(00) 00000-0000',
            }),
            'end_rua': forms.TextInput(attrs={'placeholder': 'Digite o nome da rua'}),
            'end_numero': forms.NumberInput(attrs={'placeholder': 'Digite o número'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            if field.required:
                field.widget.attrs['class'] = field.widget.attrs.get('class', '') + ' required-field'

        for nome_campo in ['end_estado', 'end_municipio', 'end_bairro']:
            if nome_campo in self.fields:
                self.initial.setdefault(nome_campo, '')
                
    def get_initial_tomselect_data(self):
        data = {}
        if not self.instance or not self.instance.pk:
            return data

        uf = self.instance.end_estado
        if uf:
            data['id_end_estado'] = {'value': uf, 'label': CHOICES_ESTADOS.get(uf, uf)}

        chave_mun = chave_municipio(self.instance.end_municipio, uf)
        opcao = _opcao(chave_mun, CHOICES_MUNICIPIOS)
        if opcao:
            data['id_end_municipio'] = opcao

        opcao = _opcao(chave_bairro(chave_mun, self.instance.end_bairro), CHOICES_BAIRROS)
        if opcao:
            data['id_end_bairro'] = opcao

        return data

    def clean_end_estado(self):
        return self.cleaned_data.get('end_estado')

    def clean_end_municipio(self):
        valor = self.cleaned_data.get('end_municipio')
        if valor and "_" in valor:
            return valor.split("_", 1)[1]
        return valor

    def clean_end_bairro(self):
        valor = self.cleaned_data.get('end_bairro')
        if valor and valor.count("_") >= 2:
            return valor.split("_", 2)[2]
        return valor

    def save(self, commit=True):
        instance = super().save(commit=False)
        if instance.end_municipio:
            instance.codigo_ibge = instance.end_municipio
        if commit:
            instance.save()
        return instance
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
            ),
            'celular': forms.TextInput(attrs={'placeholder': '(00) 00000-0000', 'data-mask': '(00) 00000-0000'}),
            'cpf': forms.TextInput(attrs={'placeholder': '000.000.000-00', 'data-mask': '000.000.000-00'}),
        }