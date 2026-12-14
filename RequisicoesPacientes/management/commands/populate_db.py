import random
import unicodedata
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction

from RequisicoesPacientes.models import Paciente, Requisicao, Secretaria
from RequisicoesPacientes.constants import (
    CHOICES_SEXO,
    CHOICES_RAÇA_COR,
    CHOICES_CID,
    CHOICES_PROCEDIMENTO,
    CHOICES_PRIORIDADE,
    CHOICES_STATUS,
    CHOICES_MUNICIPIOS,
    CHOICES_BAIRROS,
    CHOICES_ALERGIAS,
    CHOICES_DEFICIENCIAS,
    PROFISSIONAIS_AUTORIZADOS,
    UNIDADES_RN,
)
from django.contrib.auth import get_user_model
from RequisicoesPacientes.constants import CHOICES_FUNCAO


class Command(BaseCommand):
    help = "Popula o banco com pacientes e requisições de teste."
    USUARIOS_TESTE = [
        # username, nome completo, função, é admin do Django?
        ("admin", "Administrador do Sistema", "admin", True),
        ("gestor", "Carlos Hemanuel", "gestor", False),
        ("funcionario1", "Ana Beatriz Lima", "funcionario", False),
        ("funcionario2", "Pedro Henrique Souza", "funcionario", False),
    ]

    def add_arguments(self, parser):
        parser.add_argument(
            "--qtd-pacientes",
            type=int,
            default=20,
            help="Quantidade de pacientes a criar",
        )
        parser.add_argument(
            "--limpar",
            action="store_true",
            help="Limpa os dados de teste antes de popular",
        )
        parser.add_argument(
            "--senha", default="Salus@2026", help="Senha dos usuários de teste"
        )

    @transaction.atomic
    def handle(self, *args, **options):
        qtd = options["qtd_pacientes"]

        # Garante que existe uma Secretaria
        secretaria, _ = Secretaria.objects.get_or_create(
            codigo_ibge="2408102",
            defaults={
                "nome_secretaria": "Secretaria de Saúde de Natal",
                "telefone": "(84) 3232-1234",
                "end_estado": "RN",
                "end_municipio": "Natal",
                "end_bairro": "Centro",
                "end_rua": "Rua da Saúde",
                "end_numero": "100",
            },
        )

        if options["limpar"]:
            self.stdout.write("Limpando dados antigos...")
            Requisicao.objects.all().delete()
            Paciente.objects.all().delete()

        # Gerar CPF e Cartão SUS válidos
        def gerar_cpf():
            import random

            base = [random.randint(0, 9) for _ in range(9)]
            for _ in range(2):
                peso = len(base) + 1
                soma = sum(d * p for d, p in zip(base, range(peso, 1, -1)))
                digito = 11 - (soma % 11)
                base.append(0 if digito >= 10 else digito)
            return f"{base[0]}{base[1]}{base[2]}.{base[3]}{base[4]}{base[5]}.{base[6]}{base[7]}{base[8]}-{base[9]}{base[10]}"

        def sem_acentos(texto):
            return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()

        def gerar_cartao_sus():
            import random

            return f"{random.randint(100, 999)} {random.randint(1000, 9999)} {random.randint(1000, 9999)} {random.randint(1000, 9999)}"

        # Usuários de teste (não duplica se rodar de novo; atualiza a senha)
        User = get_user_model()
        if options["limpar"]:
            User.objects.filter(
                username__in=[u[0] for u in self.USUARIOS_TESTE]
            ).delete()

        for username, nome_completo, funcao, superusuario in self.USUARIOS_TESTE:
            usuario, criado = User.objects.get_or_create(
                username=username,
                defaults={
                    "nome_completo": nome_completo,
                    "email": f"{username}@salus.teste",
                    "cpf": gerar_cpf(),
                    "sexo": random.choice(list(CHOICES_SEXO.keys())),
                    "data_nascimento": date.today()
                    - timedelta(days=random.randint(365 * 22, 365 * 60)),
                    "celular": f"(84) 9{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
                    "funcao": funcao,
                    "secretaria": secretaria,
                    "is_staff": superusuario,
                    "is_superuser": superusuario,
                },
            )
            usuario.set_password(options["senha"])
            usuario.save()
            acao = "criado" if criado else "já existia (senha redefinida)"
            self.stdout.write(f"  Usuário {username} ({CHOICES_FUNCAO[funcao]}) {acao}")

        # Nomes fictícios
        nomes = [
            "João",
            "Maria",
            "Pedro",
            "Ana",
            "Lucas",
            "Julia",
            "Carlos",
            "Fernanda",
            "Rafael",
            "Beatriz",
            "Gustavo",
            "Larissa",
            "Matheus",
            "Camila",
            "Thiago",
            "Letícia",
            "Bruno",
            "Amanda",
            "Diego",
            "Gabriela",
            "Felipe",
            "Isabela",
        ]
        sobrenomes = [
            "Silva",
            "Souza",
            "Oliveira",
            "Costa",
            "Pereira",
            "Almeida",
            "Lima",
            "Rocha",
            "Nunes",
            "Mendes",
            "Freitas",
            "Cavalcanti",
            "Barbosa",
        ]

        # Endereço no MESMO formato que o PacienteForm salva, senão os campos
        # com Tom Select não encontram o valor ao editar:
        #   município -> código IBGE ("RN_2408102" -> "2408102")
        #   bairro    -> final da chave ("RN_2408102_ponta_negra" -> "ponta_negra")
        municipios_rn = [chave for chave in CHOICES_MUNICIPIOS if chave.startswith("RN_")]
        bairros_por_municipio = {}
        for chave in CHOICES_BAIRROS:
            uf, ibge, slug = chave.split("_", 2)
            bairros_por_municipio.setdefault(f"{uf}_{ibge}", []).append(slug)
        municipios_com_bairro = [m for m in municipios_rn if m in bairros_por_municipio]
        alergias_choices = list(CHOICES_ALERGIAS.keys())
        deficiencias_choices = list(CHOICES_DEFICIENCIAS.keys())
        cids = list(CHOICES_CID.keys())
        procedimentos = list(CHOICES_PROCEDIMENTO.keys())
        prioridades = list(CHOICES_PRIORIDADE.keys())
        status_list = list(CHOICES_STATUS.keys())
        profs = list(PROFISSIONAIS_AUTORIZADOS.keys())
        unidades = list(UNIDADES_RN.keys())

        self.stdout.write(f"Criando {qtd} pacientes e suas requisições...")

        for i in range(qtd):
            nome = f"{random.choice(nomes)} {random.choice(sobrenomes)}"
            cpf = gerar_cpf()
            sus = gerar_cartao_sus()
            data_nasc = date.today() - timedelta(
                days=random.randint(365 * 18, 365 * 80)
            )

            mun_nascimento = random.choice(municipios_rn)
            mun_endereco = random.choice(municipios_com_bairro)

            paciente = Paciente.objects.create(
                secretaria=secretaria,
                nome=nome,
                raca_cor=random.choice(list(CHOICES_RAÇA_COR.keys())),
                sexo=random.choice(list(CHOICES_SEXO.keys())),
                data_nascimento=data_nasc,
                celular=f"(84) 9{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
                # Sem acentos: o validador de e-mail recusa "letícia.silva@..."
                email=f"{sem_acentos(nome).lower().replace(' ', '.')}{i}@email.com",
                nome_mae=f"{random.choice(nomes)} {random.choice(sobrenomes)}",
                municipio_nascimento=mun_nascimento.split("_", 1)[1],
                cpf=cpf,
                doc_cpf="documentos_paciente/cpf/exemplo.pdf",
                rg=f"{random.randint(1000000, 9999999)}",
                doc_rg="documentos_paciente/rg/exemplo.pdf",
                cartao_sus=sus,
                doc_cartao_sus="documentos_paciente/sus/exemplo.pdf",
                comprovante_residencia="comprovantes_residencia/exemplo.pdf",
                observacoes="Paciente de teste gerado automaticamente.",
                gestante=random.choice([True, False]),
                # Chaves de CHOICES_ALERGIAS separadas por ", " (como o form salva)
                alergias=(
                    ", ".join(random.sample(alergias_choices, k=random.randint(1, 2)))
                    if random.random() > 0.7 else ""
                ),
                oncologico=random.choice([True, False]),
                # Lista de chaves de CHOICES_DEFICIENCIAS
                deficiencias=(
                    random.sample(deficiencias_choices, k=1) if random.random() > 0.8 else []
                ),
                end_estado="RN",
                end_municipio=mun_endereco.split("_", 1)[1],
                end_bairro=random.choice(bairros_por_municipio[mun_endereco]),
                end_rua="Rua das Flores",
                end_numero=random.randint(1, 500),
            )

            # Cada paciente recebe de 1 a 5 requisições
            for _ in range(random.randint(1, 5)):
                # Escolhe um profissional e a unidade dele
                cns = random.choice(profs)
                dados_prof = PROFISSIONAIS_AUTORIZADOS[cns]
                cnes = dados_prof["unidade_cnes"]

                status = random.choice(status_list)
                data_exp = timezone.localdate() - timedelta(days=random.randint(1, 90))
                data_marc = None
                if status == "marcada":
                    data_marc = data_exp + timedelta(days=random.randint(5, 30))

                Requisicao.objects.create(
                    paciente=paciente,
                    cid=random.choice(cids),
                    prioridade=random.choice(prioridades),
                    status=status,
                    procedimento=random.choice(procedimentos),
                    data_expedicao=data_exp,
                    data_marcada=data_marc,
                    profissional_solicitante=cns,
                    unidade_solicitante=cnes,
                    observacoes="Requisição de teste.",
                    documento="documentos_requisicao/exemplo.pdf",
                )

        self.stdout.write(
            self.style.SUCCESS(f"Pronto! {qtd} pacientes e suas requisições criados.")
        )
        self.stdout.write(
            f"Login dos usuários de teste: admin, gestor, funcionario1, funcionario2 | senha: {options['senha']}"
        )
