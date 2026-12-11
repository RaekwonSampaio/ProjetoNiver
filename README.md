# 🎂 Niver: Calendário de Aniversários

Hoje os aniversários ficam espalhados entre redes sociais, grupos de WhatsApp, agenda do
celular e a memória de cada um. O **Niver** junta tudo num lugar só, bonito e divertido de
usar: avisa quem faz aniversário, monta o cartão de parabéns e ainda tem jogos com a sua galera.

Projeto CRUD em **Django** feito para o curso de capacitação tecnológica em back-end do
IFSP Piracicaba. Segue os requisitos do "Projeto Prático: Lista de Tarefas", adaptados
para aniversários.

**Tecnologias:** Python · Django · SQLite · HTML · CSS · JavaScript (sem bibliotecas externas)

![Página inicial](docs/inicio.png)

| Duelo de aniversariantes | Cartão de parabéns |
|---|---|
| ![Duelo](docs/duelo.png) | ![Cartão](docs/cartao.png) |
| **Jogos: roleta e quiz** | **Página da pessoa** |
| ![Jogos](docs/jogos.png) | ![Detalhe](docs/detalhe.png) |
| **Bolo de soprar velas** | **Ranking da galera** |
| ![Bolo](docs/bolo.png) | ![Galera](docs/galera.png) |

## Como rodar

No terminal (Command Prompt):

```bash
git clone https://github.com/RaekwonSampaio/ProjetoNiver.git
cd ProjetoNiver

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # para entrar no /admin/
python manage.py runserver
```

Depois abra http://127.0.0.1:8000/. Você vai cair na tela de login: crie uma conta em
"Criar conta" ou entre com o superusuário.

## Login

| Página       | URL                  | Nome da rota |
|--------------|----------------------|--------------|
| Entrar       | `/contas/login/`     | `login`      |
| Sair (POST)  | `/contas/logout/`    | `logout`     |
| Criar conta  | `/contas/cadastro/`  | `cadastro`   |

- Todas as páginas de aniversário exigem login (`@login_required`).
- Cada aniversário pertence a um usuário (campo `usuario`, ForeignKey para `User`).
- Cada pessoa só vê, edita e exclui os próprios aniversários. Se tentar abrir o
  aniversário de outro usuário pelo endereço, recebe erro 404.
- Login e logout usam as views prontas do Django (`LoginView` e `LogoutView`), ligadas em `projetoAniversarios/urls.py`.
  O cadastro usa o `UserCreationForm`.

## Equivalência com o enunciado

| Enunciado (Tarefa)       | Este projeto (Aniversario)                                          |
|--------------------------|---------------------------------------------------------------------|
| app `tarefas`            | app `aniversarios`                                                  |
| projeto `projetoTarefas` | projeto `projetoAniversarios`                                       |
| `titulo` (CharField 120) | `nome` (CharField 120, obrigatório)                                 |
| `descricao` (TextField)  | `observacoes` (TextField, opcional)                                 |
| `prioridade` (baixa/media/alta) | `relacao` (familia/amigo/trabalho)                           |
| `concluida` (False)      | `parabenizado` (False): "já dei parabéns"                           |
| `criada_em` (automático) | `criado_em` (automático)                                            |
| (não tem)                | `data_nascimento` (DateField): a data do aniversário                |
| (não tem)                | `usuario` (ForeignKey): dono do aniversário                         |
| (não tem)                | `telefone` (CharField, opcional): WhatsApp para o cartão            |
| `TarefaForm`             | `AniversarioForm` (fields: nome, data_nascimento, relacao, telefone, observacoes) |
| filtro pendentes/concluídas | filtro pendentes/parabenizados (`?status=`)                      |

## Páginas e rotas

| Página        | URL                                | Nome da rota            | Método     |
|---------------|------------------------------------|-------------------------|------------|
| Lista         | `/aniversarios/`                   | `lista_aniversarios`    | GET        |
| Novo          | `/aniversarios/novo/`              | `criar_aniversario`     | GET e POST |
| Detalhe       | `/aniversarios/<int:pk>/`          | `detalhe_aniversario`   | GET        |
| Editar        | `/aniversarios/<int:pk>/editar/`   | `editar_aniversario`    | GET e POST |
| Alternar      | `/aniversarios/<int:pk>/alternar/` | `alternar_aniversario`  | só POST    |
| Excluir       | `/aniversarios/<int:pk>/excluir/`  | `excluir_aniversario`   | GET e POST |
| Calendário (extra) | `/aniversarios/calendario/?mes=&ano=` | `calendario_mes` | GET        |
| Duelo (extra) | `/aniversarios/duelo/?a=&b=&atributo=` | `duelo`             | GET        |
| Compatibilidade (extra) | `/aniversarios/compatibilidade/?a=&b=` | `compatibilidade` | GET  |
| Galera (extra) | `/aniversarios/galera/`           | `galera`                | GET        |
| Cartão (extra) | `/aniversarios/<int:pk>/cartao/?modelo=` | `cartao`         | GET        |
| Bolo (extra)  | `/aniversarios/<int:pk>/bolo/`     | `bolo`                  | GET        |
| Jogos (extra) | `/aniversarios/jogos/`             | `jogos`                 | GET        |

## Desafios opcionais feitos
- Contadores de pendentes e parabenizados na página inicial
- Lista ordenada pelo próximo aniversário, mostrando quantos dias faltam e quantos anos a pessoa vai fazer
- Destaque visual para aniversários de hoje e dos próximos 7 dias, com aviso "Hoje é aniversário de..."
- Busca por nome na página inicial
- Visão de calendário mensal com navegação entre os meses
- Quem nasceu em 29/02 aparece em 28/02 nos anos que não são bissextos

## Parte divertida
- **Roda do ano:** círculo com os 12 meses, uma bolinha por aniversário (na cor do elemento do signo) e um ponteiro marcando o dia de hoje. Dá para arrastar para girar (com inércia), e clicar numa bolinha abre um pop-up com a pessoa.
- **Contagem regressiva** ao vivo até o próximo aniversário.
- **Confete** quando é aniversário de alguém, quando alguém vence um duelo e quando a compatibilidade passa de 90%.
- **Signos:** signo, elemento, horóscopo chinês e um "horóscopo do dia" engraçado que muda todo dia.
- **Em números:** dias vividos, idade em Marte, idade de cachorro, batidas do coração, número da sorte e o dia em que a pessoa completa 10.000 dias.
- **Duelo animado:** cartas estilo Super Trunfo que viram na tela; em cada rodada você escolhe um atributo, os números giram como caça-níquel e quem perde leva dano na barra de vida (3 derrotas = nocaute). Tem revanche e sugestão automática para quem nasceu no mesmo dia ("gêmeos de data").
- **Bolo de soprar velas:** sopre no microfone (ou clique nas velas) para apagar; quando apagam todas, solta confete.
- **Jogos:** roleta que sorteia alguém da lista e quiz de 10 perguntas com tempo, pontos, bônus por sequência e recorde.
- **Compatibilidade** entre duas pessoas, com porcentagem animada e veredito.
- **Galera:** mais velho, caçula, mês da festa, signo e elemento dominantes, gráfico por mês e 9 conquistas.
- **Cartão de parabéns:** começa embrulhado num presente que você clica para abrir. Dá para arrastar adesivos, trocar a cor, editar ou trocar a mensagem, copiar e abrir o WhatsApp da pessoa com o texto já escrito.

## Mapa dos arquivos
| Arquivo | O que faz |
|---|---|
| `aniversarios/models.py` | A tabela `Aniversario` e as contas de data (próximo aniversário, dias que faltam, idade) |
| `aniversarios/forms.py` | Formulário de cadastro/edição e suas validações (data no futuro, telefone) |
| `aniversarios/views.py` | O que o enunciado pede: CRUD dos aniversários e cadastro de usuário |
| `aniversarios/diversao.py` | Toda a lógica divertida: signos, horóscopo, números, duelo, compatibilidade, ranking, conquistas e mensagens do cartão |
| `aniversarios/views_diversao.py` | Páginas extras: calendário do mês, duelo, compatibilidade, galera, cartão, bolo, jogos e a roda do ano |
| `aniversarios/urls.py` | Liga cada endereço à sua view |
| `aniversarios/admin.py` | Configuração do /admin/ |
| `aniversarios/templates/` | O HTML de cada página. `base.html` tem o visual geral; `_carta_duelo.html` é uma carta do duelo (usada 2x) |
| `aniversarios/static/aniversarios/js/` | Um arquivo JavaScript por interação: `confete.js`, `roda.js`, `duelo.js`, `bolo.js`, `jogos.js`, `cartao.js` |

**Como o Django conversa com o JavaScript:** nas páginas de duelo e de jogos, a view monta um dicionário Python e o template usa o filtro `json_script`, que coloca esses dados na página como JSON. O arquivo JS lê esse JSON e faz as animações sem recarregar a página.
