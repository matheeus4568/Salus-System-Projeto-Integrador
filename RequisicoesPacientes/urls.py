from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from RequisicoesPacientes.constants import CHOICES_BAIRROS, CHOICES_ESTADOS
from .views import deficienciaAutocomplete, alergiaAutocomplete, bairroAutocomplete, cidAutocompleteView, estadoAutocomplete, municipioAutocomplete, pacienteDeletar, pacienteEditar, pacienteCriar, requisicaoLista, requisicaoDetalhes, pacienteLista, pacienteDetalhes, requisicaoDeletar, requisicaoCriar, requisicaoEditar, pacienteAutocomplete, procedimentoAutocomplete, profissionalAutocomplete, unidadeAutocomplete

urlpatterns = [
    path("requisicoes/", requisicaoLista, name="requisicoes"),
    path("requisicoes/criar/", requisicaoCriar, name="requisicaoCriar"),
    path("requisicoes/<int:requisicaoId>/", requisicaoDetalhes, name="requisicao"),
    path("requisicoes/<int:requisicaoId>/editar/", requisicaoEditar, name="requisicaoEditar"),
    path("requisicao/<int:requisicaoId>/deletar/", requisicaoDeletar, name="requisicaoDeletar"),
    path("pacientes/", pacienteLista, name="pacientes"),
    path("pacientes/criar/", pacienteCriar, name="pacienteCriar"),
    path("pacientes/<int:pacienteId>/", pacienteDetalhes, name="paciente"),
    path("paciente/<int:pacienteId>/editar/", pacienteEditar, name="pacienteEditar"),
    path("paciente/<int:pacienteId>/deletar/", pacienteDeletar, name="pacienteDeletar"),
    
    #TomSelect URLs
    path('paciente-autocomplete/', pacienteAutocomplete.as_view(), name='paciente-autocomplete'),
    path('cid-autocomplete/', cidAutocompleteView.as_view(), name='cid-autocomplete'),
    path('procedimento-autocomplete/', procedimentoAutocomplete.as_view(), name='procedimento-autocomplete'),
    path('unidade-autocomplete/', unidadeAutocomplete.as_view(), name='unidade-autocomplete'),
    path('profissional-autocomplete/', profissionalAutocomplete.as_view(), name='profissional-autocomplete'),
    path('municipio-autocomplete/', municipioAutocomplete.as_view(), name='municipio-autocomplete'),
    path('estado-autocomplete/', estadoAutocomplete.as_view(), name='estado-autocomplete'),
    path('bairro-autocomplete/', bairroAutocomplete.as_view(), name='bairro-autocomplete'),
    path('alergia-autocomplete/', alergiaAutocomplete.as_view(), name='alergia-autocomplete'),
    path('deficiencia-autocomplete/', deficienciaAutocomplete.as_view(), name='deficiencia-autocomplete'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)