from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from RequisicoesPacientes.forms import SecretariaForm
from .models import Secretaria, Paciente, Requisicao
from django.core.paginator import Paginator
# Create your views here.


def requisicaoLista(request):
    requisicoes = Requisicao.objects.all()
    requisicoes_totais = requisicoes.count() 
    requisicoes_pendentes = requisicoes.filter(status='pendente').count()
    requisicoes_marcadas = requisicoes.filter(status='marcada').count()
    requisicoes_encerradas = requisicoes.filter(status='encerrada').count()
    requisicoes_canceladas = requisicoes.filter(status='cancelada').count()
    
    lista_colunas = ['Recebimento', 'Paciente', 'Procedimento', 'Especificidades', 'Prioridade','Status', 'Ações']
    
    context = {
        'requisicoes': requisicoes,
        'requisicoes_totais': requisicoes_totais,
        'requisicoes_pendentes': requisicoes_pendentes,
        'requisicoes_marcadas': requisicoes_marcadas,
        'requisicoes_encerradas': requisicoes_encerradas,
        'requisicoes_canceladas': requisicoes_canceladas,
        'lista_colunas': lista_colunas,
    }
    return render(request, 'RequisicoesPacientes/requisicoes.html', context)

def requisicaoDetalhes(request, requisicaoId):
    requisicao = Requisicao.objects.get(id=requisicaoId)
    return render(request, 'RequisicoesPacientes/requisicao.html', {'requisicao': requisicao})

def requisicaoDeletar(request, requisicaoId):
    requisicao = get_object_or_404(Requisicao, id=requisicaoId)

    if request.method == 'POST':
        requisicao.delete()

        messages.success(request, 'Requisição excluída com sucesso!')

        return redirect('requisicoes')

    return redirect('requisicao', id=requisicaoId)

def pacienteLista(request):
    pacientes = Paciente.objects.all()
    pacientes_totais = pacientes.count() 
    pacientes_requisicoes_pendentes = pacientes.filter(requisicoes__status='pendente').count()
    pacientes_requisicoes_marcadas = pacientes.filter(requisicoes__status='marcada').count()
    lista_colunas = ['Nome', 'Especificidades', 'Cartão SUS','Mais', 'Ações']
    
    context = {
        'pacientes': pacientes,
        'pacientes_totais': pacientes_totais,
        'pacientes_requisicoes_pendentes': pacientes_requisicoes_pendentes,
        'pacientes_requisicoes_marcadas': pacientes_requisicoes_marcadas,
        'lista_colunas': lista_colunas,
    }
    
    return render(request, 'RequisicoesPacientes/pacientes.html', context)

def pacienteDetalhes(request, pacienteId):
    paciente = Paciente.objects.get(id=pacienteId)
    requisicoes = paciente.requisicoes.all()
    requisicoes_totais = requisicoes.count() 
    requisicoes_pendentes = requisicoes.filter(status='pendente').count()
    requisicoes_marcadas = requisicoes.filter(status='marcada').count()
    requisicoes_encerradas = requisicoes.filter(status='encerrada').count()
    requisicoes_canceladas = requisicoes.filter(status='cancelada').count()
    lista_colunas = ['Recebimento', 'Paciente', 'Procedimento', 'Especificidades', 'Prioridade','Status', 'Ações']
    
    context = {
        'paciente': paciente,
        'requisicoes': requisicoes,
        'requisicoes_totais': requisicoes_totais,
        'requisicoes_pendentes': requisicoes_pendentes,
        'requisicoes_marcadas': requisicoes_marcadas,
        'requisicoes_encerradas': requisicoes_encerradas,
        'requisicoes_canceladas': requisicoes_canceladas,
        'lista_colunas': lista_colunas,
    }
    return render(request, 'RequisicoesPacientes/paciente.html', context)

def pacienteDeletar(request, pacienteId):
    paciente = get_object_or_404(Paciente, id=pacienteId)

    if request.method == 'POST':
        paciente.delete()

        messages.success(request, 'Paciente excluído com sucesso!')

        return redirect('pacientes')

    return redirect('paciente', id=pacienteId)

def secretaria (request):
    lista = Secretaria.objects.all().order_by('id')
    paginator = Paginator(lista, 1)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    secretaria_atual = page_obj.object_list.first() if page_obj.object_list else None

    requisicao = Requisicao.objects.all()
    requisicoes_totais = requisicao.count()

    buscar = request.GET.get('q')
    if buscar:
        requisicao = requisicao.filter(
            Q(procedimento__icontains=buscar) |
            Q(profissional_solicitante__icontains=buscar) |
            Q(unidade_solicitante__icontains=buscar) 

        )

    filter_funcao = request.GET.get('funcao')
    if filter_funcao:
        requisicao = requisicao.filter(funcao=filter_funcao)

    ordenar = request.GET.get('ordenar')
    if ordenar == 'recentes':
        requisicao = requisicao.order_by('-id')
    elif ordenar == 'antigos':
        requisicao = requisicao.order_by('id')
    elif ordenar == 'nome':
        requisicao = requisicao.order_by('nome')
    elif ordenar == 'estado':
        requisicao = requisicao.order_by('estado')

    return render(request, 'requisicoesPacientes/secretaria.html', {
        'secretaria': secretaria_atual,
        'requisicao': requisicao,
        'requisicoes_totais': requisicoes_totais,
        'page_obj': page_obj,
    })

def secretarias (request):
    secretarias = Secretaria.objects.all()
    secretarias_totais = secretarias.count() 
    lista_colunas = ['Nome', 'Email', 'Telefone','Ações']
    
    context = {
        'secretarias': secretarias,
        'secretarias_totais': secretarias_totais,
        'lista_colunas': lista_colunas,
    }
    estado = request.GET.get('estado')
    if estado:
        secretarias = secretarias.filter(end_estado__iexact=estado)

    requisicao = Requisicao.objects.all()
    requisicoes_totais = requisicao.count()

    buscar = request.GET.get('q')
    if buscar:
        requisicao = requisicao.filter(
            Q(procedimento__icontains=buscar) |
            Q(profissional_solicitante__icontains=buscar) |
            Q(unidade_solicitante__icontains=buscar) |
            Q(cid__icontains=buscar) |
            Q(prioridade__icontains=buscar) |
            Q(status__icontains=buscar) 
        )
        status = request.GET.get('status')
        if status:
            requisicao = requisicao.filter(status=status)

        ordenar = request.GET.get('ordenar')
        if ordenar == 'recentes':
            requisicao = requisicao.order_by('-id')
        elif ordenar == 'ordem_alfabetica':
            requisicao = requisicao.order_by('procedimento')
        elif ordenar == 'prioridade':
            requisicao = requisicao.order_by('prioridade')
        else:
            requisicao = requisicao.order_by('id')

        return render(request, 'RequisicoesPacientes/secretarias.html', {
            'secretarias': secretarias,
            'secretarias_totais': secretarias_totais,
            'requisicao': requisicao,
            'requisicoes_totais': requisicoes_totais,
        })

    filter_funcao = request.GET.get('funcao')
    if filter_funcao:
        requisicao = requisicao.filter(funcao=filter_funcao)

    ordenar = request.GET.get('ordenar')
    if ordenar == 'recentes':
        requisicao = requisicao.order_by('-id')
    elif ordenar == 'antigos':
        requisicao = requisicao.order_by('id')
    elif ordenar == 'nome':
        requisicao = requisicao.order_by('nome')
    elif ordenar == 'estado':
        requisicao = requisicao.order_by('estado')

    return render(request, 'RequisicoesPacientes/secretarias.html', {
        'secretarias': secretarias,
        'secretarias_totais': secretarias_totais,
        'requisicao': requisicao,
        'requisicoes_totais': requisicoes_totais,
    })