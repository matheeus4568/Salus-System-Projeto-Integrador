from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from simple_history.models import HistoricalRecords
from .validators import validate_data_não_futura, validate_data_não_passada

from .constants import *


# Create your models here.
class Secretaria(models.Model):
    nome_secretaria = models.CharField(max_length=100)
    codigo_ibge = models.CharField(max_length=10)
    telefone = models.CharField(max_length=20)
    end_estado = models.CharField(max_length=50)
    end_municipio = models.CharField(max_length=50)
    end_bairro = models.CharField(max_length=50)
    end_rua = models.CharField(max_length=100)
    end_numero = models.CharField(max_length=10)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def delete(self, *args, **kwargs):
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at'])

    
    @property
    def end_municipio_nome(self):
        for chave, nome in CHOICES_MUNICIPIOS.items():
            if chave.endswith(f"_{self.end_municipio}"):
                return nome
                
        return self.end_municipio

    def __str__(self):
        return self.nome_secretaria


class Paciente(models.Model):
    secretaria = models.ForeignKey(
        Secretaria, on_delete=models.CASCADE, related_name="pacientes"
    )
    nome = models.CharField(max_length=100)
    raca_cor = models.CharField(max_length=50)
    sexo = models.CharField(max_length=10, choices=CHOICES_SEXO)
    data_nascimento = models.DateField(validators=[validate_data_não_futura])
    celular = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    nome_mae = models.CharField(max_length=100)
    municipio_nascimento = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, unique=True)
    doc_cpf = models.FileField(upload_to="documentos_paciente/cpf/")
    rg = models.CharField(max_length=13)
    doc_rg = models.FileField(upload_to="documentos_paciente/rg/")
    cartao_sus = models.CharField(max_length=20, unique=True)
    doc_cartao_sus = models.FileField(upload_to="documentos_paciente/sus/")
    comprovante_residencia = models.FileField(upload_to="comprovantes_residencia/")
    observacoes = models.TextField(blank=True)
    gestante = models.BooleanField(default=False)
    alergias = models.TextField(blank=True)
    oncologico = models.BooleanField(default=False)
    deficiencias = models.JSONField(default=list, blank=True)
    especificidades = models.JSONField(blank=True, null=True)
    end_estado = models.CharField(max_length=50, blank=True, null=True)
    end_municipio = models.CharField(max_length=50, blank=True, null=True)
    end_bairro = models.CharField(max_length=50, blank=True, null=True)
    end_rua = models.CharField(max_length=100, blank=True, null=True)
    end_numero = models.PositiveIntegerField(blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    history = HistoricalRecords()
    
    @property
    def idade(self):
        hoje = timezone.localdate()
        idade = (
            hoje.year - self.data_nascimento.year - ((hoje.month, hoje.day) < (self.data_nascimento.month, self.data_nascimento.day))
        )
        return idade
    
    @property
    def municipio_nascimento_nome(self):
        for chave, nome in CHOICES_MUNICIPIOS.items():
            if chave.endswith(f"_{self.municipio_nascimento}"):
                return nome
        return self.municipio_nascimento

    @property
    def end_municipio_nome(self):
        # Se não encontrar, tenta encontrar pelo sufixo (caso o banco tenha salvo "2408102")
        for chave, nome in CHOICES_MUNICIPIOS.items():
            if chave.endswith(f"_{self.end_municipio}"):
                return nome
                
        # Se não encontrar de nenhuma forma, retorna o valor original
        return self.end_municipio

    @property
    def end_bairro_nome(self):
        for chave, nome in CHOICES_BAIRROS.items():
            if chave.endswith(f"_{self.end_bairro}"):
                return nome
                
        # Se não encontrar de nenhuma forma, retorna o valor original
        return self.end_bairro

    @property
    def especificidades_icones(self):
        return [
            ESPECIFICIDADES_ICONS[especificidade]
            for especificidade in (self.especificidades or [])
            if especificidade in ESPECIFICIDADES_ICONS
        ]

    def atualizar_especificidades(self):
        especificidades = self.especificidades or []

        # Especificidades gerenciadas automaticamente
        automaticas = [
            "idoso",
            "menor de idade",
            "criança",
            "bebê",
            "gestante",
            "alergico",
            "oncologico",
            "deficiente",
            "pcd",
        ]

        # Preserva apenas as especificidades manuais
        especificidades = [item for item in especificidades if item not in automaticas]

        hoje = timezone.localdate()

        idade = (
            hoje.year
            - self.data_nascimento.year
            - (
                (hoje.month, hoje.day)
                < (self.data_nascimento.month, self.data_nascimento.day)
            )
        )

        # Classificações por idade
        if idade > 60:
            especificidades.append("idoso")

        elif idade < 1:
            especificidades.append("bebê")

        elif idade < 12:
            especificidades.append("criança")

        elif idade < 18:
            especificidades.append("menor de idade")

        # Classificações por condições do paciente
        if self.gestante:
            especificidades.append("gestante")

        if self.alergias:
            especificidades.append("alergico")

        if self.oncologico:
            especificidades.append("oncologico")
        
        if self.deficiencias:
            especificidades.append("pcd")

        # Remove duplicatas
        self.especificidades = list(dict.fromkeys(especificidades))


    def save(self, *args, **kwargs):
        self.atualizar_especificidades()
        super().save(*args, **kwargs)
        
    def delete(self, *args, **kwargs):
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at'])
        # Registra o motivo no histórico
        ultima = self.history.order_by('-history_date').first()
        if ultima:
            ultima.history_change_reason = "Exclusão"
            ultima.save()
        
        self.requisicoes.update(is_active=False, deleted_at=timezone.now())

    def restore(self):
        self.is_active = True
        self.deleted_at = None
        self.save(update_fields=['is_active', 'deleted_at'])
        # Registra o motivo no histórico
        ultima = self.history.order_by('-history_date').first()
        if ultima:
            ultima.history_change_reason = "Restauração"
            ultima.save()
        
        self.requisicoes.filter(is_active=False).update(is_active=True, deleted_at=None)

    def __str__(self):
        return self.nome


class Requisicao(models.Model):

    paciente = models.ForeignKey(
        Paciente, on_delete=models.CASCADE, related_name="requisicoes"
    )
    cid = models.CharField(max_length=100)
    prioridade = models.CharField(max_length=10, choices=CHOICES_PRIORIDADE, default='eletiva')
    status = models.CharField(max_length=10, choices=CHOICES_STATUS, default='Pendente')
    procedimento = models.CharField(max_length=100, choices=CHOICES_PROCEDIMENTO)
    data_expedicao = models.DateField(validators=[validate_data_não_futura])
    data_recebimento = models.DateField(default=timezone.localdate)
    data_marcada = models.DateField(blank=True, null=True, validators=[validate_data_não_passada])
    profissional_solicitante = models.CharField(max_length=100)
    unidade_solicitante = models.CharField(max_length=100)
    observacoes = models.TextField(blank=True, null=True)
    documento = models.FileField(upload_to="documentos_requisicao/", blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    history = HistoricalRecords()

    @property
    def profissional_solicitante_nome(self):
        cns = (self.profissional_solicitante or "").split("|")[-1].strip()
        dados = PROFISSIONAIS_AUTORIZADOS.get(cns)
        return dados["nome"] if dados else cns

    @property
    def unidade_solicitante_nome(self):
        cnes = (self.unidade_solicitante or "").strip()
        return UNIDADES_RN.get(cnes, cnes)
    
    
    

    @property
    def procedimento_nome(self):
        return CHOICES_PROCEDIMENTO.get(self.procedimento, self.procedimento)

    def delete(self, *args, **kwargs):
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at'])
        ultima = self.history.order_by('-history_date').first()
        if ultima:
            ultima.history_change_reason = "Exclusão"
            ultima.save()

    def restore(self):
        self.is_active = True
        self.deleted_at = None
        self.save(update_fields=['is_active', 'deleted_at'])
        ultima = self.history.order_by('-history_date').first()
        if ultima:
            ultima.history_change_reason = "Restauração"
            ultima.save()

    def __str__(self):
        return f"{self.paciente.nome}"
