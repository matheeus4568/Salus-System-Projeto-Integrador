from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from RequisicoesPacientes.constants import CHOICES_BAIRROS, CHOICES_ESTADOS
from . import views

app_name = "RequisicoesPacientes"
urlpatterns = [
    # Requisições 
    path("", views.HomeView.as_view(), name="home"),
    path("requisicoes/", views.RequisicaoListaView.as_view(), name="requisicoes"),
    path("requisicoes/criar/", views.RequisicaoCriarView.as_view(), name="requisicaoCriar"),
    path("requisicoes/<int:requisicaoId>/", views.RequisicaoDetalhesView.as_view(), name="requisicao"),
    path("requisicoes/<int:requisicaoId>/editar/", views.RequisicaoEditarView.as_view(), name="requisicaoEditar"),
    path("requisicao/<int:requisicaoId>/deletar/", views.RequisicaoDeletarView.as_view(), name="requisicaoDeletar"),
    # Pacientes
    path("pacientes/", views.PacienteListaView.as_view(), name="pacientes"),
    path("pacientes/criar/", views.PacienteCriarView.as_view(), name="pacienteCriar"),
    path("pacientes/<int:pacienteId>/", views.PacienteDetalhesView.as_view(), name="paciente"),
    path("paciente/<int:pacienteId>/editar/", views.PacienteEditarView.as_view(), name="pacienteEditar"),
    path("paciente/<int:pacienteId>/deletar/", views.PacienteDeletarView.as_view(), name="pacienteDeletar"),
    
    #TomSelect URLs
    path('paciente-autocomplete/', views.pacienteAutocomplete.as_view(), name='paciente-autocomplete'),
    path('cid-autocomplete/', views.cidAutocompleteView.as_view(), name='cid-autocomplete'),
    path('procedimento-autocomplete/', views.procedimentoAutocomplete.as_view(), name='procedimento-autocomplete'),
    path('unidade-autocomplete/', views.unidadeAutocomplete.as_view(), name='unidade-autocomplete'),
    path('profissional-autocomplete/', views.profissionalAutocomplete.as_view(), name='profissional-autocomplete'),
    path('municipio-autocomplete/', views.municipioAutocomplete.as_view(), name='municipio-autocomplete'),
    path('estado-autocomplete/', views.estadoAutocomplete.as_view(), name='estado-autocomplete'),
    path('bairro-autocomplete/', views.bairroAutocomplete.as_view(), name='bairro-autocomplete'),
    path('alergia-autocomplete/', views.alergiaAutocomplete.as_view(), name='alergia-autocomplete'),
    path('deficiencia-autocomplete/', views.deficienciaAutocomplete.as_view(), name='deficiencia-autocomplete'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)