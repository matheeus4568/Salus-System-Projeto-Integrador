from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'nome_completo', 'email', 'funcao', 'secretaria', 'is_staff')
    list_filter = ('funcao', 'secretaria', 'is_staff', 'is_active')
    search_fields = ('username', 'nome_completo', 'email', 'cpf')
    fieldsets = UserAdmin.fieldsets + (
        ('Dados do funcionário', {
            'fields': ('nome_completo', 'cpf', 'sexo', 'data_nascimento', 'celular',
                       'funcao', 'secretaria', 'foto_perfil', 'documento'),
        }),
    )
