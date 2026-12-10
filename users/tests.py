from django.test import TestCase
from django.urls import reverse

from .forms import CustomUserCreationForm
from .models import CustomUser, Secretaria


class CadastroUsuarioTests(TestCase):
    def setUp(self):
        self.secretaria = Secretaria.objects.create(nome="Secretaria de Saúde")
        self.url = reverse('users:cadastro')

    def dados_validos(self, **extra):
        dados = {
            'nome_completo': 'Maria da Silva',
            'sexo': 'feminino',
            'data_nascimento': '1990-05-20',
            'funcao': 'funcionario',
            'secretaria': self.secretaria.pk,
            'email': 'maria@exemplo.com',
            'celular': '(84) 99999-0000',
            'cpf': '123.456.789-00',
            'username': 'maria',
            'password1': 'SenhaForte#2026',
            'password2': 'SenhaForte#2026',
        }
        dados.update(extra)
        return dados

    def test_view_usa_form_customizado(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form'], CustomUserCreationForm)

    def test_pagina_mostra_todos_os_labels(self):
        response = self.client.get(self.url)
        for label in ['Nome', 'Sexo', 'Data de Nascimento', 'Função', 'Secretaria',
                      'E-mail', 'Celular', 'CPF', 'Nome de Usuário', 'Senha',
                      'Confirmação de Senha']:
            self.assertContains(response, label)

    def test_selects_sao_renderizados_como_select(self):
        response = self.client.get(self.url)
        for nome in ['sexo', 'funcao', 'secretaria']:
            self.assertContains(response, f'<select name="{nome}"')
        self.assertContains(response, 'data-tom-select')
        self.assertContains(response, 'Secretaria de Saúde')

    def test_cadastro_salva_todos_os_campos_e_loga(self):
        response = self.client.post(self.url, self.dados_validos())
        self.assertRedirects(response, reverse('RequisicoesPacientes:requisicoes'),
                             fetch_redirect_response=False)
        user = CustomUser.objects.get(username='maria')
        self.assertEqual(user.nome_completo, 'Maria da Silva')
        self.assertEqual(user.sexo, 'feminino')
        self.assertEqual(user.funcao, 'funcionario')
        self.assertEqual(user.secretaria, self.secretaria)
        self.assertEqual(user.email, 'maria@exemplo.com')
        self.assertEqual(user.cpf, '123.456.789-00')
        self.assertEqual(str(user.data_nascimento), '1990-05-20')
        self.assertTrue(user.check_password('SenhaForte#2026'))
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_secretaria_e_opcional(self):
        response = self.client.post(self.url, self.dados_validos(secretaria=''))
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(CustomUser.objects.get(username='maria').secretaria)

    def test_campos_obrigatorios_mostram_erro(self):
        response = self.client.post(self.url, self.dados_validos(nome_completo='', sexo='', cpf=''))
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        for campo in ['nome_completo', 'sexo', 'cpf']:
            self.assertIn(campo, form.errors)
        self.assertFalse(CustomUser.objects.exists())


class LoginTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='joao', password='SenhaForte#2026',
            email='joao@exemplo.com', cpf='111.222.333-44', nome_completo='João',
        )

    def test_pagina_de_login_estilizada(self):
        response = self.client.get(reverse('users:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'users/css/login.css')
        self.assertContains(response, 'class="login-form"')

    def test_login_valido_redireciona(self):
        response = self.client.post(reverse('users:login'),
                                    {'username': 'joao', 'password': 'SenhaForte#2026'})
        self.assertRedirects(response, reverse('RequisicoesPacientes:requisicoes'),
                             fetch_redirect_response=False)
