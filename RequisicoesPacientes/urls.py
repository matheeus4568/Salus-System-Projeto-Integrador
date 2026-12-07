from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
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
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)