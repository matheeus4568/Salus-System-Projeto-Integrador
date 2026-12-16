from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from . import views


app_name = "RequisicoesPacientes"
urlpatterns = [
    # Requisições 
    path("", views.HomeView.as_view(), name="home"),
    path("relatorios/dados/<str:grafico>/", views.RelatorioDadosView.as_view(), name="relatorioDados"),
    path("relatorios/pdf/", views.RelatorioPdfView.as_view(), name="relatorioPdf"),
    path("requisicoes/", views.RequisicaoListaView.as_view(), name="requisicoes"),
    path("requisicoes/criar/", views.RequisicaoCriarView.as_view(), name="requisicaoCriar"),
    path("requisicoes/status-em-lote/", views.RequisicaoStatusLoteView.as_view(), name="requisicoesStatusLote"),
    path("requisicoes/<int:requisicaoId>/", views.RequisicaoDetalhesView.as_view(), name="requisicao"),
    path("requisicoes/<int:requisicaoId>/editar/", views.RequisicaoEditarView.as_view(), name="requisicaoEditar"),
    path("requisicao/<int:requisicaoId>/deletar/", views.RequisicaoDeletarView.as_view(), name="requisicaoDeletar"),
    path('requisicao/<int:requisicaoId>/historico/', views.requisicao_historico, name='requisicaoHistorico'),
    path('requisicoes/excluidas/', views.RequisicoesExcluidasListaView.as_view(), name='requisicoesExcluidas'),
    path("requisicao/<int:requisicaoId>/restaurar/", views.RequisicaoRestaurarView.as_view(), name="requisicaoRestaurar"),
    
    # Pacientes
    path("pacientes/", views.PacienteListaView.as_view(), name="pacientes"),
    path("pacientes/criar/", views.PacienteCriarView.as_view(), name="pacienteCriar"),
    path("pacientes/<int:pacienteId>/", views.PacienteDetalhesView.as_view(), name="paciente"),
    path("paciente/<int:pacienteId>/editar/", views.PacienteEditarView.as_view(), name="pacienteEditar"),
    path("paciente/<int:pacienteId>/deletar/", views.PacienteDeletarView.as_view(), name="pacienteDeletar"),
    path('paciente/<int:pacienteId>/historico/', views.paciente_historico, name='pacienteHistorico'),
    path('pacientes/excluídos/', views.PacientesExcluidosListaView.as_view(), name='pacientesExcluidos'),
    path("paciente/<int:pacienteId>/restaurar/", views.PacienteRestaurarView.as_view(), name="pacienteRestaurar"),
    
    # Secretarias
    path("secretaria/", views.MinhaSecretariaView.as_view(), name="minhaSecretaria"),
    path("secretarias/", views.SecretariaListaView.as_view(), name="secretarias"),
    path("secretarias/criar/", views.SecretariaCriarView.as_view(), name="secretariaCriar"),
    path("secretarias/<int:secretariaId>/", views.SecretariaDetalhesView.as_view(), name="secretaria"),
    path("secretarias/<int:secretariaId>/editar/", views.SecretariaEditarView.as_view(), name="secretariaEditar"),
    path("secretaria/<int:secretariaId>/deletar/", views.SecretariaDeletarView.as_view(), name="secretariaDeletar"),
    
    #TomSelect URLs
    path('paciente-autocomplete/', views.PacienteAutocomplete.as_view(), name='paciente-autocomplete'),
    path('cid-autocomplete/', views.CidAutocompleteView.as_view(), name='cid-autocomplete'),
    path('procedimento-autocomplete/', views.ProcedimentoAutocomplete.as_view(), name='procedimento-autocomplete'),
    path('unidade-autocomplete/', views.UnidadeAutocomplete.as_view(), name='unidade-autocomplete'),
    path('profissional-autocomplete/', views.ProfissionalAutocomplete.as_view(), name='profissional-autocomplete'),
    path('municipio-autocomplete/', views.MunicipioAutocomplete.as_view(), name='municipio-autocomplete'),
    path('estado-autocomplete/', views.EstadoAutocomplete.as_view(), name='estado-autocomplete'),
    path('bairro-autocomplete/', views.BairroAutocomplete.as_view(), name='bairro-autocomplete'),
    path('alergia-autocomplete/', views.AlergiaAutocomplete.as_view(), name='alergia-autocomplete'),
    path('deficiencia-autocomplete/', views.DeficienciaAutocomplete.as_view(), name='deficiencia-autocomplete'),

    path("editar_meus_dados/", views.EditarMeusDadosView.as_view(), name="editar_meus_dados"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)