"""
Toda a "parte divertida" do projeto fica aqui.

São só funções Python comuns: recebem datas, nomes ou listas e devolvem
números, textos ou dicionários. Nada aqui mexe com banco de dados ou com
páginas, então dá para testar no shell sem rodar o servidor:

    python manage.py shell
    >>> from datetime import date
    >>> from aniversarios import diversao
    >>> diversao.signo_de(date(2008, 11, 28))

Importante: horóscopo, compatibilidade e "nível de festa" são de brincadeira.
Eles usam contas simples para sempre darem o MESMO resultado para os mesmos
dados (assim a brincadeira não muda toda vez que a página recarrega).
"""

from collections import Counter
from datetime import timedelta

# ---------------------------------------------------------------------------
# 1. SIGNOS
# ---------------------------------------------------------------------------

# Cada signo: (nome, emoji, elemento, mês e dia em que COMEÇA)
SIGNOS = [
    ("Capricórnio", "♑", "Terra", (12, 22)),
    ("Aquário", "♒", "Ar", (1, 20)),
    ("Peixes", "♓", "Água", (2, 19)),
    ("Áries", "♈", "Fogo", (3, 21)),
    ("Touro", "♉", "Terra", (4, 20)),
    ("Gêmeos", "♊", "Ar", (5, 21)),
    ("Câncer", "♋", "Água", (6, 21)),
    ("Leão", "♌", "Fogo", (7, 23)),
    ("Virgem", "♍", "Terra", (8, 23)),
    ("Libra", "♎", "Ar", (9, 23)),
    ("Escorpião", "♏", "Água", (10, 23)),
    ("Sagitário", "♐", "Fogo", (11, 22)),
]

# Cor e emoji de cada elemento (usados nos cards, avatares e na roda do ano)
ELEMENTOS = {
    "Fogo": {"cor": "#ff6b4a", "emoji": "🔥"},
    "Terra": {"cor": "#3fae74", "emoji": "🌱"},
    "Ar": {"cor": "#3d9be9", "emoji": "🌪️"},
    "Água": {"cor": "#7b5cff", "emoji": "🌊"},
}


def signo_de(data):
    """Descobre o signo de uma data.

    Ideia: percorre a lista de signos e fica com o último cujo início já
    passou naquele ano. Capricórnio é especial porque começa em dezembro e
    termina em janeiro, então ele é o "padrão" para o começo do ano.
    """
    escolhido = SIGNOS[0]  # Capricórnio
    for signo in SIGNOS[1:]:
        mes, dia = signo[3]
        if (data.month, data.day) >= (mes, dia):
            escolhido = signo
    # Datas de 22/12 a 31/12 caem em Sagitário no laço acima; corrigimos aqui
    if (data.month, data.day) >= (12, 22):
        escolhido = SIGNOS[0]

    nome, emoji, elemento, _ = escolhido
    return {
        "nome": nome,
        "emoji": emoji,
        "elemento": elemento,
        "elemento_emoji": ELEMENTOS[elemento]["emoji"],
        "cor": ELEMENTOS[elemento]["cor"],
        "indice": [s[0] for s in SIGNOS].index(nome),
    }


ANIMAIS_CHINESES = [
    ("Rato", "🐀"), ("Boi", "🐂"), ("Tigre", "🐅"), ("Coelho", "🐇"),
    ("Dragão", "🐉"), ("Serpente", "🐍"), ("Cavalo", "🐎"), ("Cabra", "🐐"),
    ("Macaco", "🐒"), ("Galo", "🐓"), ("Cão", "🐕"), ("Porco", "🐖"),
]


def signo_chines_de(data):
    """Horóscopo chinês: o animal muda a cada ano, num ciclo de 12.
    2020 foi ano do Rato, então (ano - 2020) % 12 dá a posição na lista.
    Simplificação: o Ano Novo Chinês cai entre janeiro e fevereiro, mas aqui
    usamos só o ano, então quem nasceu nesses meses pode ser do animal anterior."""
    nome, emoji = ANIMAIS_CHINESES[(data.year - 2020) % 12]
    return {"nome": nome, "emoji": emoji}


# Frases do "horóscopo" (todas inventadas, é só para rir)
FRASES_HOROSCOPO = [
    "Mercúrio está retrógrado. Não confie no seu Wi-Fi hoje.",
    "Os astros indicam: aquele bolo de pote é um investimento seguro.",
    "Hoje é um ótimo dia para fingir que leu os termos de uso.",
    "Cuidado com áudios de mais de 3 minutos. Eles escondem perigos.",
    "Vênus sugere que você responda aquela mensagem de 2 semanas atrás.",
    "Sua energia está alta. Use-a para finalmente organizar a pasta Downloads.",
    "Um amigo vai te pedir carona. Os astros dizem: cobre gasolina.",
    "Evite discutir futebol antes do almoço. Depois, liberado.",
    "O universo conspira a seu favor, mas não para passar no ônibus lotado.",
    "Hoje você vai encontrar dinheiro... no bolso da calça que vai lavar.",
    "Saturno avisa: o commit 'arrumei tudo' não arrumou tudo.",
    "Dia favorável para cochilos estratégicos de 20 minutos.",
    "Alguém vai mandar 'bom dia' com uma flor brilhante. Aceite o carinho.",
    "Os astros recomendam: salve o arquivo antes de fechar.",
    "Lua cheia no seu signo: ótimo dia para pedir pizza.",
    "Não é o momento de cortar a própria franja. Confie nos astros.",
    "Júpiter diz que aquele bug é na verdade uma feature.",
    "Seu carisma está em alta. Até o cachorro do vizinho vai gostar de você.",
    "Hoje é dia de beber água. Os astros também se preocupam com você.",
    "Uma surpresa te espera na geladeira. Pode ser só o pote de feijão.",
    "Plutão sugere sair do grupo da família por 5 minutos. Só 5.",
    "Você vai lembrar de algo importante assim que deitar para dormir.",
    "Ótimo dia para começar uma série nova e não dormir.",
    "Os astros pedem: pare de deixar a louça 'de molho' por três dias.",
]


def horoscopo_do_dia(signo, hoje):
    """Escolhe uma frase para o signo. A conta usa o dia do ano e a posição do
    signo, então a frase troca todo dia e é diferente para cada signo, mas
    fica igual o dia inteiro."""
    dia_do_ano = hoje.timetuple().tm_yday
    posicao = (dia_do_ano * 7 + signo["indice"] * 13) % len(FRASES_HOROSCOPO)
    return FRASES_HOROSCOPO[posicao]


# ---------------------------------------------------------------------------
# 2. "SEU ANIVERSÁRIO EM NÚMEROS"
# ---------------------------------------------------------------------------

def numeros_da_vida(data_nascimento, hoje):
    """Curiosidades calculadas a partir da data de nascimento."""
    dias_vividos = (hoje - data_nascimento).days
    idade = hoje.year - data_nascimento.year - (
        (hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day)
    )
    data_10mil = data_nascimento + timedelta(days=10000)

    return {
        "idade": idade,
        "dias_vividos": dias_vividos,
        "semanas_vividas": dias_vividos // 7,
        # Um ano em Marte dura 687 dias da Terra
        "idade_marte": round(dias_vividos / 687, 1),
        # A conta popular (e nada científica) de "1 ano humano = 7 anos de cachorro"
        "idade_cachorro": idade * 7,
        # Um coração bate umas 100 mil vezes por dia (aproximado!)
        "batimentos_milhoes": round(dias_vividos * 100_000 / 1_000_000),
        "data_10mil_dias": data_10mil,
        "faltam_10mil_dias": (data_10mil - hoje).days,
    }


def numero_da_sorte(data):
    """Numerologia de brincadeira: soma todos os dígitos de ddmmaaaa até
    sobrar um número de 1 a 9. Ex.: 28/11/2008 -> 2+8+1+1+2+0+0+8 = 22 -> 2+2 = 4."""
    total = sum(int(d) for d in data.strftime("%d%m%Y"))
    while total > 9:
        total = sum(int(d) for d in str(total))
    return total


def _numero_do_texto(texto):
    """Transforma um texto num número fixo (soma dos códigos das letras).
    O mesmo texto sempre dá o mesmo número. Base das brincadeiras abaixo."""
    return sum(ord(letra) for letra in texto.lower())


# ---------------------------------------------------------------------------
# 3. DUELO (estilo Super Trunfo)
# ---------------------------------------------------------------------------

# Cada elemento tem um "poder" fixo, inventado
PODER_ELEMENTO = {"Fogo": 92, "Terra": 85, "Água": 88, "Ar": 80}

# Atributos que podem ser escolhidos no duelo: chave -> (nome bonito, emoji)
ATRIBUTOS_DUELO = {
    "experiencia": ("Experiência (idade)", "🧓"),
    "dias": ("Dias vividos", "📅"),
    "sorte": ("Número da sorte", "🍀"),
    "elemento": ("Poder do elemento", "⚡"),
    "festa": ("Nível de festa", "🎉"),
}


def carta_do_duelo(aniversario, hoje):
    """Monta a "carta" de uma pessoa, com os atributos calculados da data."""
    signo = signo_de(aniversario.data_nascimento)
    numeros = numeros_da_vida(aniversario.data_nascimento, hoje)
    return {
        "pessoa": aniversario,
        "signo": signo,
        "atributos": {
            "experiencia": numeros["idade"],
            "dias": numeros["dias_vividos"],
            "sorte": numero_da_sorte(aniversario.data_nascimento),
            "elemento": PODER_ELEMENTO[signo["elemento"]],
            # De 0 a 100, fixo para cada nome
            "festa": (_numero_do_texto(aniversario.nome) * 37) % 101,
        },
    }


def gemeos_de_data(aniversarios):
    """Agrupa quem faz aniversário no mesmo dia e mês (sugestões de duelo)."""
    grupos = {}
    for pessoa in aniversarios:
        chave = (pessoa.data_nascimento.month, pessoa.data_nascimento.day)
        grupos.setdefault(chave, []).append(pessoa)
    return [grupo for grupo in grupos.values() if len(grupo) >= 2]


# ---------------------------------------------------------------------------
# 4. COMPATIBILIDADE
# ---------------------------------------------------------------------------

# Elementos que "combinam" na astrologia popular
PARES_QUE_COMBINAM = [{"Fogo", "Ar"}, {"Terra", "Água"}]

VEREDITOS = [
    (30, "Melhor cada um no seu canto. Mas no aniversário, manda um parabéns!"),
    (50, "Dupla de trabalho em grupo: um faz, o outro coloca o nome."),
    (70, "Amizade firme. Dividem a pizza sem brigar pela última fatia."),
    (90, "Dupla perfeita para dividir um combo no iFood."),
    (100, "Almas gêmeas cósmicas! Os astros mandaram até figurinha."),
]


def compatibilidade(pessoa_a, pessoa_b):
    """Porcentagem de 0 a 100 = parte "sorteada" pelos nomes + bônus dos elementos."""
    signo_a = signo_de(pessoa_a.data_nascimento)
    signo_b = signo_de(pessoa_b.data_nascimento)

    # Ordenamos os nomes para A+B dar o mesmo resultado que B+A
    nomes = "".join(sorted([pessoa_a.nome, pessoa_b.nome]))
    base = _numero_do_texto(nomes) % 61  # de 0 a 60

    elementos = {signo_a["elemento"], signo_b["elemento"]}
    if len(elementos) == 1:
        bonus, motivo = 40, f"os dois são de {signo_a['elemento']}"
    elif elementos in PARES_QUE_COMBINAM:
        bonus, motivo = 30, "os elementos de vocês se completam"
    else:
        bonus, motivo = 10, "elementos bem diferentes, mas os opostos se atraem"

    porcentagem = min(base + bonus, 100)
    veredito = next(texto for limite, texto in VEREDITOS if porcentagem <= limite)

    return {
        "porcentagem": porcentagem,
        "veredito": veredito,
        "motivo": motivo,
        "signo_a": signo_a,
        "signo_b": signo_b,
    }


# ---------------------------------------------------------------------------
# 5. RANKING DA GALERA
# ---------------------------------------------------------------------------

NOMES_MESES = [
    "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]


def ranking_da_galera(aniversarios):
    """Estatísticas da lista de aniversários do usuário."""
    if not aniversarios:
        return None

    por_mes = Counter(p.data_nascimento.month for p in aniversarios)
    por_signo = Counter(signo_de(p.data_nascimento)["nome"] for p in aniversarios)
    por_elemento = Counter(signo_de(p.data_nascimento)["elemento"] for p in aniversarios)

    mes_festa, qtd_mes = por_mes.most_common(1)[0]
    signo_top, qtd_signo = por_signo.most_common(1)[0]
    elemento_top, qtd_elemento = por_elemento.most_common(1)[0]
    maior_mes = max(por_mes.values())

    return {
        # Mais velho = nasceu antes = menor data
        "mais_velho": min(aniversarios, key=lambda p: p.data_nascimento),
        "mais_novo": max(aniversarios, key=lambda p: p.data_nascimento),
        "mes_da_festa": NOMES_MESES[mes_festa],
        "qtd_mes_da_festa": qtd_mes,
        "signo_dominante": signo_top,
        "qtd_signo": qtd_signo,
        "elemento_dominante": elemento_top,
        "elemento_emoji": ELEMENTOS[elemento_top]["emoji"],
        "qtd_elemento": qtd_elemento,
        # Barrinhas do gráfico: altura proporcional ao mês mais cheio
        "barras_meses": [
            {
                "mes": NOMES_MESES[m][:3],
                "qtd": por_mes.get(m, 0),
                "altura": round(por_mes.get(m, 0) / maior_mes * 100),
            }
            for m in range(1, 13)
        ],
    }


# ---------------------------------------------------------------------------
# 6. CONQUISTAS
# ---------------------------------------------------------------------------

def conquistas(aniversarios):
    """Lista de conquistas, calculadas na hora a partir dos aniversários.
    Não precisa de tabela no banco: se a condição é verdadeira, está conquistada."""
    total = len(aniversarios)
    parabenizados = sum(1 for p in aniversarios if p.parabenizado)
    elementos = {signo_de(p.data_nascimento)["elemento"] for p in aniversarios}
    meses = Counter(p.data_nascimento.month for p in aniversarios)

    lista = [
        ("🌱", "Primeiro passo", "Cadastrou o primeiro aniversário", total >= 1),
        ("📒", "Agenda cheia", "Cadastrou 10 aniversários", total >= 10),
        ("🏛️", "Enciclopédia", "Cadastrou 25 aniversários", total >= 25),
        ("🎈", "Primeiro parabéns", "Marcou alguém como parabenizado", parabenizados >= 1),
        ("💌", "Mensageiro", "Deu parabéns para 5 pessoas", parabenizados >= 5),
        ("🏆", "Nunca esquece", "Deu parabéns para 10 pessoas", parabenizados >= 10),
        ("✅", "Tudo em dia", "Nenhum aniversário pendente", total > 0 and parabenizados == total),
        ("🌈", "Quatro elementos", "Tem gente de Fogo, Terra, Ar e Água", len(elementos) == 4),
        ("🥳", "Mês lotado", "3 ou mais aniversários no mesmo mês", bool(meses) and max(meses.values()) >= 3),
    ]
    return [
        {"emoji": e, "nome": n, "descricao": d, "conquistada": c}
        for e, n, d, c in lista
    ]


# ---------------------------------------------------------------------------
# 7. CARTÃO DE PARABÉNS
# ---------------------------------------------------------------------------

# {nome} e {idade} são trocados pelos dados da pessoa
MENSAGENS = {
    "familia": [
        "Feliz aniversário, {nome}! 🎂 Que bom ter você na família. Que seus {idade} anos venham cheios de saúde, risadas e muito bolo (com a maior fatia pra você, claro)!",
        "Parabéns, {nome}! 💜 {idade} anos de muito amor espalhado por aí. A família inteira torce por você hoje e sempre!",
        "{nome}, hoje o dia é seu! 🎉 Que esse novo ano traga tudo de melhor. Te amo muito, feliz aniversário!",
    ],
    "amigo": [
        "Feliz aniversário, {nome}! 🥳 {idade} anos e ainda aguentando minhas piadas, isso é amizade verdadeira. Bora comemorar!",
        "Parabéns, {nome}! 🎈 Que seus {idade} anos venham com muita grana, pouco boleto e rolês épicos. Tamo junto!",
        "{nome}, hoje é dia de bolo, festa e zero responsabilidade! 🎂 Feliz aniversário, que venham muitos anos de parceria!",
    ],
    "trabalho": [
        "Feliz aniversário, {nome}! 🎉 Desejo um ano novo cheio de conquistas, saúde e sucesso. Parabéns pelos seus {idade} anos!",
        "Parabéns, {nome}! 🎂 Que esse novo ciclo traga muitas realizações. Um ótimo dia pra você!",
        "{nome}, feliz aniversário! 🥳 É muito bom trabalhar com você. Que seus {idade} anos sejam incríveis!",
    ],
}


def mensagem_de_parabens(aniversario, modelo):
    """Monta a mensagem a partir de um dos modelos da relação da pessoa.
    'modelo' pode ser qualquer número: o % faz ele dar a volta na lista."""
    opcoes = MENSAGENS.get(aniversario.relacao, MENSAGENS["amigo"])
    texto = opcoes[modelo % len(opcoes)]
    primeiro_nome = aniversario.nome.split()[0]
    return texto.format(nome=primeiro_nome, idade=aniversario.idade_que_vai_fazer)
