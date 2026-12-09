"""
Views da parte divertida: duelo, compatibilidade, galera (ranking + conquistas)
e cartão de parabéns. Também tem o ajudante que desenha a "roda do ano".

As contas ficam em diversao.py; aqui só buscamos os dados do usuário logado,
chamamos essas funções e mandamos o resultado para o template.
"""
import math
from datetime import date

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from . import diversao
from .models import Aniversario


def _meus(request):
    """Todos os aniversários do usuário logado."""
    return list(Aniversario.objects.filter(usuario=request.user))


def _pega_pessoa(request, nome_parametro):
    """Lê ?a=5 ou ?b=7 da URL e devolve o aniversário (só se for do usuário)."""
    valor = request.GET.get(nome_parametro, "")
    if not valor.isdigit():
        return None
    return Aniversario.objects.filter(pk=int(valor), usuario=request.user).first()


# ---------------------------------------------------------------------------
# Roda do ano (usada na página inicial)
# ---------------------------------------------------------------------------

CENTRO = 200      # o desenho tem 400x400, então o centro é (200, 200)
RAIO_RODA = 150   # raio do anel onde ficam as bolinhas


def _ponto(angulo_graus, raio):
    """Converte um ângulo (0° = topo, sentido horário) e um raio em x, y."""
    rad = math.radians(angulo_graus - 90)  # -90 para o 0° ficar no topo
    return round(CENTRO + raio * math.cos(rad), 1), round(CENTRO + raio * math.sin(rad), 1)


def _angulo_da_data(mes, dia):
    """O ano é um círculo de 360°: 1º de janeiro no topo, girando no sentido horário."""
    dia_do_ano = (_data_base(mes, dia) - _data_base(1, 1)).days
    return dia_do_ano / 365 * 360


def _data_base(mes, dia):
    """Data num ano qualquer que não é bissexto (2001), só para medir o ângulo.
    29/02 vira 28/02."""
    if mes == 2 and dia == 29:
        dia = 28
    return date(2001, mes, dia)


def montar_roda(aniversarios, hoje):
    """Calcula tudo que o SVG da roda precisa: bolinhas, meses e ponteiro de hoje."""
    bolinhas = []
    ja_no_dia = {}  # para empilhar quem faz aniversário no mesmo dia
    for pessoa in aniversarios:
        mes, dia = pessoa.data_nascimento.month, pessoa.data_nascimento.day
        empilhadas = ja_no_dia.get((mes, dia), 0)
        ja_no_dia[(mes, dia)] = empilhadas + 1
        x, y = _ponto(_angulo_da_data(mes, dia), RAIO_RODA - empilhadas * 18)
        bolinhas.append({
            "x": x, "y": y,
            "pessoa": pessoa,
            "cor": pessoa.signo["cor"],
        })

    meses = []
    for mes in range(1, 13):
        inicio = _angulo_da_data(mes, 1)
        x1, y1 = _ponto(inicio, RAIO_RODA - 26)
        x2, y2 = _ponto(inicio, RAIO_RODA + 22)
        tx, ty = _ponto(inicio + 15, RAIO_RODA + 36)  # rótulo no meio do mês
        meses.append({
            "nome": diversao.NOMES_MESES[mes][:3],
            "x1": x1, "y1": y1, "x2": x2, "y2": y2, "tx": tx, "ty": ty,
            "atual": mes == hoje.month,
        })

    hx, hy = _ponto(_angulo_da_data(hoje.month, hoje.day), RAIO_RODA - 30)
    return {"bolinhas": bolinhas, "meses": meses, "hoje_x": hx, "hoje_y": hy}


# ---------------------------------------------------------------------------
# Duelo
# ---------------------------------------------------------------------------

@login_required
def duelo(request):
    """GET /aniversarios/duelo/?a=1&b=2

    O Django só monta as duas cartas. A batalha em si (rodadas, barra de vida,
    animações) acontece no navegador, em static/aniversarios/js/duelo.js,
    então não precisa recarregar a página a cada jogada."""
    hoje = timezone.localdate()
    pessoa_a = _pega_pessoa(request, "a")
    pessoa_b = _pega_pessoa(request, "b")
    meus = _meus(request)

    contexto = {
        "aniversarios": meus,
        "gemeos": diversao.gemeos_de_data(meus),
        "atributos": diversao.ATRIBUTOS_DUELO,
        "pessoa_a": pessoa_a,
        "pessoa_b": pessoa_b,
    }

    if pessoa_a and pessoa_b and pessoa_a != pessoa_b:
        carta_a = diversao.carta_do_duelo(pessoa_a, hoje)
        carta_b = diversao.carta_do_duelo(pessoa_b, hoje)
        contexto["carta_a"] = carta_a
        contexto["carta_b"] = carta_b
        # Dados que o JavaScript vai ler (via json_script no template)
        contexto["dados_duelo"] = {
            "a": {"nome": pessoa_a.nome.split()[0], "atributos": carta_a["atributos"]},
            "b": {"nome": pessoa_b.nome.split()[0], "atributos": carta_b["atributos"]},
            "nomes_atributos": {chave: info[0] for chave, info in diversao.ATRIBUTOS_DUELO.items()},
        }

    return render(request, "aniversarios/duelo.html", contexto)


# ---------------------------------------------------------------------------
# Compatibilidade
# ---------------------------------------------------------------------------

@login_required
def compatibilidade(request):
    """GET /aniversarios/compatibilidade/?a=1&b=2"""
    pessoa_a = _pega_pessoa(request, "a")
    pessoa_b = _pega_pessoa(request, "b")

    contexto = {
        "aniversarios": _meus(request),
        "pessoa_a": pessoa_a,
        "pessoa_b": pessoa_b,
    }
    if pessoa_a and pessoa_b and pessoa_a != pessoa_b:
        contexto["resultado"] = diversao.compatibilidade(pessoa_a, pessoa_b)

    return render(request, "aniversarios/compatibilidade.html", contexto)


# ---------------------------------------------------------------------------
# Galera: ranking + conquistas
# ---------------------------------------------------------------------------

@login_required
def galera(request):
    """GET /aniversarios/galera/"""
    aniversarios = _meus(request)
    return render(request, "aniversarios/galera.html", {
        "ranking": diversao.ranking_da_galera(aniversarios),
        "conquistas": diversao.conquistas(aniversarios),
        "total_conquistadas": sum(1 for c in diversao.conquistas(aniversarios) if c["conquistada"]),
    })


# ---------------------------------------------------------------------------
# Cartão de parabéns
# ---------------------------------------------------------------------------

@login_required
def cartao(request, pk):
    """GET /aniversarios/<pk>/cartao/?modelo=0 — monta o cartão e o link do WhatsApp."""
    aniversario = get_object_or_404(Aniversario, pk=pk, usuario=request.user)

    modelo = request.GET.get("modelo", "0")
    modelo = int(modelo) if modelo.isdigit() else 0

    # wa.me precisa do número com código do país (55 = Brasil)
    numero = aniversario.telefone
    if numero and not (numero.startswith("55") and len(numero) >= 12):
        numero = "55" + numero

    return render(request, "aniversarios/cartao.html", {
        "aniversario": aniversario,
        "mensagem": diversao.mensagem_de_parabens(aniversario, modelo),
        "proximo_modelo": modelo + 1,
        "numero_whatsapp": numero,
    })


# ---------------------------------------------------------------------------
# Bolo de soprar velas
# ---------------------------------------------------------------------------

@login_required
def bolo(request, pk):
    """GET /aniversarios/<pk>/bolo/ — o bolo e as velas são desenhados no template;
    o microfone e o "sopro" ficam em static/aniversarios/js/bolo.js."""
    aniversario = get_object_or_404(Aniversario, pk=pk, usuario=request.user)
    idade = aniversario.idade_que_vai_fazer
    return render(request, "aniversarios/bolo.html", {
        "aniversario": aniversario,
        # Até 12 velinhas, senão o bolo não cabe (a idade aparece escrita no bolo)
        "velas": range(min(max(idade, 1), 12)),
    })


# ---------------------------------------------------------------------------
# Mini-jogos: roleta e quiz
# ---------------------------------------------------------------------------

@login_required
def jogos(request):
    """GET /aniversarios/jogos/ — manda a lista de pessoas para o JavaScript.
    A roleta e o quiz rodam em static/aniversarios/js/jogos.js."""
    pessoas = [
        {
            "id": p.pk,
            "nome": p.nome,
            "primeiro_nome": p.nome.split()[0],
            "dia": p.data_nascimento.day,
            "mes": p.data_nascimento.month,
            "signo": p.signo["nome"],
            "signo_emoji": p.signo["emoji"],
            "cor": p.signo["cor"],
            "dias_para": p.dias_para_aniversario,
        }
        for p in _meus(request)
    ]
    return render(request, "aniversarios/jogos.html", {
        "dados_jogos": {
            "pessoas": pessoas,
            "signos": [s[0] for s in diversao.SIGNOS],
            "meses": diversao.NOMES_MESES[1:],
        },
        "total": len(pessoas),
    })
