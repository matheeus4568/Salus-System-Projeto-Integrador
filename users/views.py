from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView
 
 
class UserLoginView(LoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = True  # quem já está logado não vê a tela de login
 
    def form_invalid(self, form):
        messages.error(self.request, 'Usuário ou senha inválidos.')
        return super().form_invalid(form)
 
 
class UserLogoutView(LogoutView):
    # No Django 5+ o logout só aceita POST (use um <form method="post">).
    next_page = reverse_lazy('login')
 
 
class UserCadastroView(CreateView):
    form_class = UserCreationForm
    template_name = 'users/cadastro.html'
    success_url = reverse_lazy('RequisicoesPacientes:requisicoes')
 
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('RequisicoesPacientes:requisicoes')
        return super().dispatch(request, *args, **kwargs)
 
    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)  # já entra logado após o cadastro
        messages.success(self.request, 'Conta criada com sucesso!')
        return response
 