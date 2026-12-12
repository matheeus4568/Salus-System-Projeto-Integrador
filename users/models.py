from datetime import date

from django.contrib.auth.models import AbstractUser
from django.db import models
from RequisicoesPacientes.constants import CHOICES_SEXO, CHOICES_FUNCAO

class Secretaria(models.Model):
    nome = models.CharField(max_length=100, verbose_name="Nome")
    def __str__(self): return self.nome

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="Email")
    nome_completo = models.CharField(max_length=150, verbose_name="Nome")
    funcao = models.CharField(max_length=50, choices=CHOICES_FUNCAO, default='funcionario', verbose_name="Função")
    secretaria = models.ForeignKey(Secretaria, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Secretaria")
    sexo = models.CharField(max_length=10, choices=CHOICES_SEXO, verbose_name="Sexo")
    data_nascimento = models.DateField(null=True, blank=True, verbose_name="Data de nascimento")
    celular = models.CharField(max_length=20, blank=True, verbose_name="Celular")
    cpf = models.CharField(max_length=14, unique=True, verbose_name="CPF")
    foto_perfil = models.ImageField(upload_to='profile_pics/', null=True, blank=True, verbose_name="Foto de perfil")
    documento = models.FileField(upload_to='documentos/', null=True, blank=True, verbose_name="Documento")

    @property
    def idade(self):
        if not self.data_nascimento:
            return None
        hoje = date.today()
        nasc = self.data_nascimento
        return hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))