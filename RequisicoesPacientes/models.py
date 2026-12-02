from django.db import models
from django.utils import timezone

from .constants import ESPECIFICIDADES_ICONS


# Create your models here.
class Secretaria(models.Model):
    nome_secretaria = models.CharField(max_length=100)
    codigo_ibge = models.CharField(max_length=10, unique=True)
    telefone = models.CharField(max_length=20)
    end_estado = models.CharField(max_length=50)
    end_municipio = models.CharField(max_length=50)
    end_bairro = models.CharField(max_length=50)
    end_rua = models.CharField(max_length=100)
    end_numero = models.CharField(max_length=10)

    def __str__(self):
        return self.nome_secretaria


class Paciente(models.Model):
    secretaria = models.ForeignKey(
        Secretaria, on_delete=models.CASCADE, related_name="pacientes"
    )
    nome = models.CharField(max_length=100)
    racaCor = models.CharField(max_length=50)
    sexo = models.CharField(max_length=10)
    dataNascimento = models.DateField()
    telefone = models.CharField(max_length=20)
    nomeMae = models.CharField(max_length=100)
    municipioNascimento = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, unique=True)
    rg = models.CharField(max_length=12)
    cartaoSus = models.CharField(max_length=20, unique=True)
    comprovanteResidencia = models.FileField(upload_to="comprovantes_residencia/")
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
    end_numero = models.CharField(max_length=10, blank=True, null=True)
    
    @property
    def idade(self):
        hoje = timezone.localdate()
        idade = (
            hoje.year
            - self.dataNascimento.year
            - (
                (hoje.month, hoje.day)
                < (self.dataNascimento.month, self.dataNascimento.day)
            )
        )
        return idade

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
        ]

        # Preserva apenas as especificidades manuais
        especificidades = [item for item in especificidades if item not in automaticas]

        hoje = timezone.localdate()

        idade = (
            hoje.year
            - self.dataNascimento.year
            - (
                (hoje.month, hoje.day)
                < (self.dataNascimento.month, self.dataNascimento.day)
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

    def __str__(self):
        return self.nome


class Requisicao(models.Model):
    CHOICES_PRIORIDADE = {
        "eletiva": "Eletiva",
        "urgencia": "Urgência",
    }
    CHOICES_STATUS = {
        "pendente": "Pendente",
        "marcada": "Marcada",
        "encerrada": "Encerrada",
        "cancelada": "Cancelada",
    }
    CHOICES_CID = {
        "A00": "Cólera",
        "A01": "Febre tifoide e paratifoide",
        "A09": "Diarreia e gastroenterite de origem infecciosa",
        "A15": "Tuberculose respiratória",
        "A36": "Difteria",
        "A37": "Coqueluche",
        "A90": "Dengue",
        "B01": "Varicela (catapora)",
        "B05": "Sarampo",
        "B16": "Hepatite B aguda",
        "B19": "Hepatite viral não especificada",
        "C50": "Neoplasia maligna da mama",
        "E10": "Diabetes mellitus tipo 1",
        "E11": "Diabetes mellitus tipo 2",
        "E66": "Obesidade",
        "I10": "Hipertensão essencial (primária)",
        "I21": "Infarto agudo do miocárdio",
        "J45": "Asma",
        "K21": "Doença de refluxo gastroesofágico",
        "N18": "Doença renal crônica",
    }
    CHOICES_PROCEDIMENTO = {
        "0309050022": "Acupuntura com inserção de agulhas",
        "0101040059": "Administração de vitamina A",
        "0301100047": "Cateterismo vesical de alívio",
        "0303080019": "Cauterização química de pequenas lesões",
        "0401020177": "Cirurgia de unha (cantoplastia)",
        "0301100063": "Cuidado de estomas",
        "0301100276": "Curativo especial",
        "0401010031": "Drenagem de abscesso",
        "0211020036": "Eletrocardiograma",
        "0201020033": "Coleta de citopatológico de colo uterino",
        "0211060100": "Exame de fundo de olho (Fundoscopia)",
        "0301040095": "Exame do pé diabético",
        "0401010074": "Exérese / Biópsia / Punição de tumores superficiais de pele",
        "0303090030": "Infiltração em cavidade sinovial",
        "0401010112": "Remoção de corpo estranho subcutâneo",
        "0407030018": "Anastomose bileo-digestiva",
        "0407020039": "Apendicectomia",
        "0211020010": "Cateterismo cardíaco",
        "0407030026": "Colecistectomia",
        "0406020124": "Embolectomia arterial",
    }

    paciente = models.ForeignKey(
        Paciente, on_delete=models.CASCADE, related_name="requisicoes"
    )
    cid = models.CharField(max_length=100)
    prioridade = models.CharField(max_length=10, choices=CHOICES_PRIORIDADE, default='eletiva')
    status = models.CharField(max_length=10, choices=CHOICES_STATUS, default='pendente')
    procedimento = models.CharField(max_length=100, choices=CHOICES_PROCEDIMENTO)
    data_expedicao = models.DateField()
    data_recebimento = models.DateField(auto_now_add=True)
    data_marcada = models.DateField(blank=True, null=True)
    profissional_solicitante = models.CharField(max_length=100)
    unidade_solicitante = models.CharField(max_length=100)
    observacoes = models.TextField(blank=True)
    documentos = models.FileField(upload_to="documentos_requisicao/", blank=True, null=True)

    def __str__(self):
        return f"Requisição {self.id} - {self.paciente.nome}"
