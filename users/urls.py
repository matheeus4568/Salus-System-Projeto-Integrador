from django.urls import path
 
from . import views
 
app_name = "users"
urlpatterns = [
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('cadastro/', views.UserCadastroView.as_view(), name='cadastro'),
    path('perfil/', views.PerfilView.as_view(), name='perfil'),
    # Funcionários da secretaria
    path('secretaria/<int:secretariaId>/funcionarios/novo/', views.FuncionarioCriarView.as_view(), name='funcionarioCriar'),
    path('funcionarios/<int:funcionarioId>/editar/', views.FuncionarioEditarView.as_view(), name='funcionarioEditar'),
    path('funcionarios/<int:funcionarioId>/excluir/', views.FuncionarioExcluirView.as_view(), name='funcionarioExcluir'),
]
 