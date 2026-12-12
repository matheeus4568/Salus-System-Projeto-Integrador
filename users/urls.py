from django.urls import path
 
from . import views
 
app_name = "users"
urlpatterns = [
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('cadastro/', views.UserCadastroView.as_view(), name='cadastro'),
    path('perfil/', views.PerfilView.as_view(), name='perfil'),
]
 