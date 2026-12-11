from .models import Aniversario
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .forms import AniversarioForm
from . import diversao
from .views_diversao import montar_roda

# Aqui ficam só as views do CRUD e do cadastro (o que o enunciado pede).
# As páginas divertidas (duelo, jogos, bolo, cartão...) ficam em views_diversao.py.


def cadastrar(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()

    return render(
        request,
        "registration/cadastro.html",
        {"form": form},
    )


@login_required
def lista_aniversarios(request):
    # Só os aniversários do usuário logado
    meus = Aniversario.objects.filter(usuario=request.user)

    # Filtro por status: ?status=pendentes ou ?status=parabenizados
    status = request.GET.get("status", "todos")
    if status == "pendentes":
        aniversarios = meus.filter(parabenizado=False)
    elif status == "parabenizados":
        aniversarios = meus.filter(parabenizado=True)
    else:
        aniversarios = meus

    # Busca pelo nome: ?q=ana
    busca = request.GET.get("q", "")
    if busca:
        aniversarios = aniversarios.filter(nome__icontains=busca)

    # Ordena por quem faz aniversário primeiro.
    # É feito em Python (sorted) porque "dias até o aniversário" não é um campo do banco.
    aniversarios = sorted(aniversarios, key=lambda a: a.dias_para_aniversario)
    todos = sorted(meus, key=lambda a: a.dias_para_aniversario)

    if todos:
        proximo = todos[0]
    else:
        proximo = None

    return render(
        request, "aniversarios/lista.html",
        {
            "aniversarios": aniversarios,
            "status": status,
            "busca": busca,
            "total_pendentes": meus.filter(parabenizado=False).count(),
            "total_parabenizados": meus.filter(parabenizado=True).count(),
            "aniversariantes_hoje": [a for a in todos if a.e_hoje],
            "proximo": proximo,
            "roda": montar_roda(todos, timezone.localdate()),
        }
    )


@login_required
def criar_aniversario(request):
    if request.method == "POST":
        form = AniversarioForm(request.POST)
        if form.is_valid():
            aniversario = form.save(commit=False)
            aniversario.usuario = request.user
            aniversario.save()
            return redirect("lista_aniversarios")

    else:
        form = AniversarioForm()

    return render(
        request, "aniversarios/formulario.html",
        {"form": form}
    )


@login_required
def detalhe_aniversario(request, pk):
    aniversario = get_object_or_404(Aniversario, pk=pk, usuario=request.user)
    hoje = timezone.localdate()
    return render(
        request, "aniversarios/detalhe.html",
        {
            "aniversario": aniversario,
            # Partes divertidas (as contas ficam em diversao.py)
            "horoscopo": diversao.horoscopo_do_dia(aniversario.signo, hoje),
            "numeros": diversao.numeros_da_vida(aniversario.data_nascimento, hoje),
            "numero_sorte": diversao.numero_da_sorte(aniversario.data_nascimento),
        }
    )


@login_required
def editar_aniversario(request, pk):
    aniversario = get_object_or_404(Aniversario, pk=pk, usuario=request.user)

    if request.method == "POST":
        form = AniversarioForm(
            request.POST, instance=aniversario
        )
        if form.is_valid():
            form.save()
            return redirect(
                "detalhe_aniversario", pk=aniversario.pk
            )
    else:
        form = AniversarioForm(instance=aniversario)

    return render(
        request, "aniversarios/formulario.html",
        {"form": form, "aniversario": aniversario}
    )


@login_required
def alternar_aniversario(request, pk):
    aniversario = get_object_or_404(Aniversario, pk=pk, usuario=request.user)

    # Só muda o status se vier de um formulário (POST)
    if request.method == "POST":
        aniversario.parabenizado = not aniversario.parabenizado
        aniversario.save()

    return redirect("detalhe_aniversario", pk=aniversario.pk)


@login_required
def excluir_aniversario(request, pk):
    aniversario = get_object_or_404(Aniversario, pk=pk, usuario=request.user)

    if request.method == "POST":
        aniversario.delete()
        return redirect("lista_aniversarios")

    return render(
        request, "aniversarios/excluir.html",
        {"aniversario": aniversario}
    )
