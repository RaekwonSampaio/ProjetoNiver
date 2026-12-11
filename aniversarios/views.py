import calendar

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import diversao
from .forms import AniversarioForm
from .models import Aniversario
from .views_diversao import montar_roda

MESES = [
    "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]


# ---------- Contas ----------

def cadastro(request):
    """GET mostra o formulário de criar conta; POST cria o usuário, já faz login e vai para a lista."""
    if request.user.is_authenticated:
        return redirect("lista_aniversarios")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f"Conta criada! Bem-vindo(a), {usuario.username}.")
            return redirect("lista_aniversarios")
    else:
        form = UserCreationForm()

    return render(request, "registration/cadastro.html", {"form": form})


def _aniversario_do_usuario(request, pk):
    """Busca o aniversário pelo pk, mas SÓ entre os do usuário logado.
    Se for de outra pessoa (ou não existir), dá 404."""
    return get_object_or_404(Aniversario, pk=pk, usuario=request.user)


# ---------- CRUD de aniversários ----------

@login_required
def lista_aniversarios(request):
    """GET /aniversarios/ — lista com filtro por status e busca por nome."""
    status = request.GET.get("status", "todos")
    busca = request.GET.get("q", "").strip()

    meus = Aniversario.objects.filter(usuario=request.user)
    aniversarios = meus

    if status == "pendentes":
        aniversarios = aniversarios.filter(parabenizado=False)
    elif status == "parabenizados":
        aniversarios = aniversarios.filter(parabenizado=True)
    else:
        status = "todos"

    if busca:
        aniversarios = aniversarios.filter(nome__icontains=busca)

    # Ordena pelo próximo aniversário: quem faz aniversário antes aparece primeiro.
    # (Feito em Python porque "dias até o aniversário" não é um campo do banco.)
    aniversarios = sorted(aniversarios, key=lambda a: a.dias_para_aniversario)

    todos = sorted(meus, key=lambda a: a.dias_para_aniversario)

    contexto = {
        "aniversarios": aniversarios,
        "status": status,
        "busca": busca,
        "total_pendentes": meus.filter(parabenizado=False).count(),
        "total_parabenizados": meus.filter(parabenizado=True).count(),
        "aniversariantes_hoje": [a for a in todos if a.e_hoje],
        # O primeiro da lista ordenada é quem faz aniversário mais cedo (contagem regressiva)
        "proximo": todos[0] if todos else None,
        # Dados para desenhar a roda do ano
        "roda": montar_roda(todos, timezone.localdate()),
    }
    return render(request, "aniversarios/lista.html", contexto)


@login_required
def criar_aniversario(request):
    """GET mostra o formulário vazio; POST valida, salva e volta para a lista."""
    if request.method == "POST":
        form = AniversarioForm(request.POST)
        if form.is_valid():
            aniversario = form.save(commit=False)  # ainda não salva no banco...
            aniversario.usuario = request.user     # ...primeiro define o dono
            aniversario.save()
            messages.success(request, f"Aniversário de {aniversario.nome} cadastrado!")
            return redirect("lista_aniversarios")
    else:
        form = AniversarioForm()

    return render(request, "aniversarios/formulario.html", {
        "form": form,
        "titulo_pagina": "Novo aniversário",
    })


@login_required
def detalhe_aniversario(request, pk):
    """GET /aniversarios/<pk>/ — dá 404 se não existir ou não for seu."""
    aniversario = _aniversario_do_usuario(request, pk)
    hoje = timezone.localdate()
    return render(request, "aniversarios/detalhe.html", {
        "aniversario": aniversario,
        "horoscopo": diversao.horoscopo_do_dia(aniversario.signo, hoje),
        "numeros": diversao.numeros_da_vida(aniversario.data_nascimento, hoje),
        "numero_sorte": diversao.numero_da_sorte(aniversario.data_nascimento),
    })


@login_required
def editar_aniversario(request, pk):
    """GET mostra o formulário preenchido; POST atualiza o MESMO registro."""
    aniversario = _aniversario_do_usuario(request, pk)

    if request.method == "POST":
        form = AniversarioForm(request.POST, instance=aniversario)
        if form.is_valid():
            form.save()
            messages.success(request, f"Aniversário de {aniversario.nome} atualizado!")
            return redirect("detalhe_aniversario", pk=aniversario.pk)
    else:
        form = AniversarioForm(instance=aniversario)

    return render(request, "aniversarios/formulario.html", {
        "form": form,
        "aniversario": aniversario,
        "titulo_pagina": f"Editar aniversário de {aniversario.nome}",
    })


@login_required
@require_POST
def alternar_aniversario(request, pk):
    """Só aceita POST: inverte o campo parabenizado e volta para os detalhes."""
    aniversario = _aniversario_do_usuario(request, pk)
    aniversario.parabenizado = not aniversario.parabenizado
    aniversario.save()

    if aniversario.parabenizado:
        messages.success(request, f"{aniversario.nome} marcado(a) como parabenizado(a). 🎉")
    else:
        messages.info(request, f"{aniversario.nome} voltou para pendente.")
    return redirect("detalhe_aniversario", pk=aniversario.pk)


@login_required
def excluir_aniversario(request, pk):
    """GET mostra a confirmação; a exclusão só acontece no POST."""
    aniversario = _aniversario_do_usuario(request, pk)

    if request.method == "POST":
        nome = aniversario.nome
        aniversario.delete()
        messages.success(request, f"Aniversário de {nome} excluído.")
        return redirect("lista_aniversarios")

    return render(request, "aniversarios/excluir.html", {"aniversario": aniversario})


@login_required
def calendario_mes(request):
    """Extra: GET /aniversarios/calendario/?mes=11&ano=2026 — visão de calendário do mês."""
    hoje = timezone.localdate()
    try:
        mes = int(request.GET.get("mes", hoje.month))
        ano = int(request.GET.get("ano", hoje.year))
        if not 1 <= mes <= 12 or not 1 <= ano <= 9999:
            raise ValueError
    except ValueError:
        mes, ano = hoje.month, hoje.year

    # Agrupa as pessoas pelo dia em que fazem aniversário neste mês/ano
    por_dia = {}
    for pessoa in Aniversario.objects.filter(usuario=request.user, data_nascimento__month=mes):
        dia = pessoa._data_no_ano(ano).day
        por_dia.setdefault(dia, []).append(pessoa)

    # Monta as semanas (começando no domingo). Dia 0 = espaço vazio fora do mês.
    semanas = []
    for semana in calendar.Calendar(firstweekday=6).monthdayscalendar(ano, mes):
        semanas.append([
            {
                "dia": dia,
                "pessoas": por_dia.get(dia, []),
                "hoje": dia != 0 and (ano, mes, dia) == (hoje.year, hoje.month, hoje.day),
            }
            for dia in semana
        ])

    mes_anterior, ano_anterior = (12, ano - 1) if mes == 1 else (mes - 1, ano)
    mes_seguinte, ano_seguinte = (1, ano + 1) if mes == 12 else (mes + 1, ano)

    return render(request, "aniversarios/calendario.html", {
        "semanas": semanas,
        "nome_mes": MESES[mes],
        "ano": ano,
        "dias_semana": ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"],
        "mes_anterior": mes_anterior,
        "ano_anterior": ano_anterior,
        "mes_seguinte": mes_seguinte,
        "ano_seguinte": ano_seguinte,
    })
