/* =====================================================================
   MINI-JOGOS: ROLETA E QUIZ
   Os dados das pessoas vêm do Django pelo json_script (id="dados-jogos").
   ===================================================================== */

const dadosJogos = JSON.parse(document.getElementById("dados-jogos").textContent);
const pessoas = dadosJogos.pessoas;
const urls = document.getElementById("urls").dataset;

/* Troca o 0 do endereço pelo id: "/aniversarios/0/cartao/" -> "/aniversarios/7/cartao/" */
function urlDe(tipo, id) {
    return urls[tipo].replace("/0/", `/${id}/`);
}

function sortear(lista) {
    return lista[Math.floor(Math.random() * lista.length)];
}

function embaralhar(lista) {
    const copia = [...lista];
    for (let i = copia.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [copia[i], copia[j]] = [copia[j], copia[i]];
    }
    return copia;
}

/* =====================================================================
   1. ROLETA
   ===================================================================== */
const canvas = document.getElementById("roleta");
const ctx = canvas.getContext("2d");
const seta = document.getElementById("seta");
const resultado = document.getElementById("resultado-roleta");
const naRoleta = embaralhar(pessoas).slice(0, 16);   // no máximo 16 fatias
const fatia = (2 * Math.PI) / naRoleta.length;       // tamanho de cada fatia (radianos)
const CORES = ["#7c4dff", "#ff5c8a", "#ffc94d", "#3d9be9", "#22c55e", "#ff8a3d"];
let giroAtual = 0;   // radianos
let girando = false;

function desenharRoleta() {
    const r = canvas.width / 2;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.save();
    ctx.translate(r, r);
    ctx.rotate(giroAtual);
    naRoleta.forEach((pessoa, i) => {
        // A fatia 0 começa no topo (-90°) e as outras seguem no sentido horário
        const inicio = -Math.PI / 2 + i * fatia;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.arc(0, 0, r - 10, inicio, inicio + fatia);
        ctx.fillStyle = CORES[i % CORES.length];
        ctx.fill();
        ctx.strokeStyle = "#fff";
        ctx.lineWidth = 4;
        ctx.stroke();
        // Nome escrito ao longo da fatia
        ctx.save();
        ctx.rotate(inicio + fatia / 2);
        ctx.textAlign = "right";
        ctx.textBaseline = "middle";
        ctx.fillStyle = "#fff";
        ctx.font = "800 30px Nunito, sans-serif";
        ctx.fillText(pessoa.primeiro_nome.slice(0, 12), r - 36, 0);
        ctx.restore();
    });
    ctx.restore();
    // Miolo
    ctx.beginPath();
    ctx.arc(r, r, 46, 0, 2 * Math.PI);
    ctx.fillStyle = "#fff";
    ctx.fill();
    ctx.font = "50px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("🎂", r, r + 4);
}

function pessoaNaSeta() {
    // A seta fica no topo. Descobrimos qual fatia está embaixo dela depois do giro.
    const voltas = ((-giroAtual % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
    return naRoleta[Math.floor(voltas / fatia) % naRoleta.length];
}

function girarRoleta() {
    if (girando) return;
    girando = true;
    resultado.innerHTML = '<p class="muted">Girando... 🌀</p>';

    const inicio = giroAtual;
    const total = (5 + Math.random() * 3) * 2 * Math.PI;   // de 5 a 8 voltas
    const duracao = 4200;
    const comeco = performance.now();
    let ultimaFatia = -1;

    function animar(agora) {
        const t = Math.min(1, (agora - comeco) / duracao);
        const suavizado = 1 - Math.pow(1 - t, 4);   // começa rápido e vai freando
        giroAtual = inicio + total * suavizado;
        desenharRoleta();

        // "Tic" da seta toda vez que passa uma fatia
        const fatiaAgora = Math.floor(giroAtual / fatia);
        if (fatiaAgora !== ultimaFatia) {
            ultimaFatia = fatiaAgora;
            seta.classList.remove("tic");
            void seta.offsetWidth;
            seta.classList.add("tic");
        }

        if (t < 1) {
            requestAnimationFrame(animar);
        } else {
            girando = false;
            mostrarSorteado(pessoaNaSeta());
        }
    }
    requestAnimationFrame(animar);
}

function mostrarSorteado(pessoa) {
    resultado.innerHTML = `
        <div class="nome">🎉 ${pessoa.nome}!</div>
        <div class="muted">${pessoa.signo_emoji} ${pessoa.signo} · faz aniversário em ${pessoa.dia}/${pessoa.mes}</div>
        <div class="botoes">
            <a class="botao pequeno" href="${urlDe("detalhe", pessoa.id)}">Ver pessoa</a>
            <a class="botao secundario pequeno" href="${urlDe("cartao", pessoa.id)}">💌 Cartão</a>
            <button class="botao secundario pequeno" type="button" id="girar-de-novo">🎲 Girar de novo</button>
        </div>`;
    document.getElementById("girar-de-novo").addEventListener("click", girarRoleta);
    soltarConfete(120);
}

desenharRoleta();
document.getElementById("girar").addEventListener("click", girarRoleta);

/* =====================================================================
   2. QUIZ
   ===================================================================== */
const TOTAL_PERGUNTAS = 10;
const TEMPO_POR_PERGUNTA = 10000;   // 10 segundos
let perguntaAtual, pontos, acertos, sequencia, timer, inicioPergunta, respondida;

/* Cada função monta um tipo de pergunta: texto, opções e qual é a certa */
const TIPOS_DE_PERGUNTA = [
    function signo() {
        const p = sortear(pessoas);
        const erradas = embaralhar(dadosJogos.signos.filter((s) => s !== p.signo)).slice(0, 3);
        return { texto: `Qual é o signo de ${p.nome}?`, certa: p.signo, opcoes: embaralhar([p.signo, ...erradas]) };
    },
    function mes() {
        const p = sortear(pessoas);
        const certo = dadosJogos.meses[p.mes - 1];
        const erradas = embaralhar(dadosJogos.meses.filter((m) => m !== certo)).slice(0, 3);
        return { texto: `Em que mês ${p.nome} faz aniversário?`, certa: certo, opcoes: embaralhar([certo, ...erradas]) };
    },
    function quemPrimeiro() {
        const [a, b] = embaralhar(pessoas);
        if (a.dias_para === b.dias_para) return null;   // empate não serve, sorteia outra
        const certa = a.dias_para < b.dias_para ? a.nome : b.nome;
        return { texto: "Quem faz aniversário primeiro (a partir de hoje)?", certa, opcoes: [a.nome, b.nome] };
    },
    function dia() {
        const p = sortear(pessoas);
        const formatar = (d, m) => `${String(d).padStart(2, "0")}/${String(m).padStart(2, "0")}`;
        const certa = formatar(p.dia, p.mes);
        const opcoes = new Set([certa]);
        while (opcoes.size < 4) {
            // Datas parecidas para confundir: mesmo mês com outro dia, ou mês vizinho
            const d = Math.max(1, Math.min(28, p.dia + Math.floor(Math.random() * 11) - 5));
            const m = ((p.mes - 1 + [0, 0, 1, -1][Math.floor(Math.random() * 4)] + 12) % 12) + 1;
            opcoes.add(formatar(d, m));
        }
        return { texto: `Quando é o aniversário de ${p.nome}?`, certa, opcoes: embaralhar([...opcoes]) };
    },
];

function novaPergunta() {
    let pergunta = null;
    while (!pergunta) pergunta = sortear(TIPOS_DE_PERGUNTA)();
    return pergunta;
}

function lerRecorde() {
    try { return Number(localStorage.getItem("niver-recorde-quiz")) || 0; } catch { return 0; }
}
function salvarRecorde(valor) {
    try { localStorage.setItem("niver-recorde-quiz", valor); } catch { /* sem armazenamento, tudo bem */ }
}

function mostrarTela(id) {
    for (const tela of ["quiz-inicio", "quiz-jogo", "quiz-fim"]) {
        document.getElementById(tela).hidden = tela !== id;
    }
}

function comecarQuiz() {
    perguntaAtual = 0;
    pontos = 0;
    acertos = 0;
    sequencia = 0;
    mostrarTela("quiz-jogo");
    proximaPergunta();
}

function proximaPergunta() {
    perguntaAtual++;
    if (perguntaAtual > TOTAL_PERGUNTAS) return terminarQuiz();

    const pergunta = novaPergunta();
    respondida = false;
    document.getElementById("contador").textContent = `Pergunta ${perguntaAtual}/${TOTAL_PERGUNTAS}`;
    document.getElementById("pontos").textContent = `${pontos} pts`;
    document.getElementById("pergunta").textContent = pergunta.texto;
    document.getElementById("sequencia").textContent = sequencia >= 2 ? `🔥 ${sequencia} acertos seguidos!` : "";

    const caixa = document.getElementById("opcoes");
    caixa.innerHTML = "";
    pergunta.opcoes.forEach((opcao) => {
        const botao = document.createElement("button");
        botao.className = "opcao";
        botao.type = "button";
        botao.textContent = opcao;
        botao.addEventListener("click", () => responder(opcao, pergunta.certa));
        caixa.appendChild(botao);
    });

    // Barra de tempo diminuindo
    inicioPergunta = performance.now();
    cancelAnimationFrame(timer);
    (function contarTempo(agora) {
        const resta = Math.max(0, 1 - ((agora || performance.now()) - inicioPergunta) / TEMPO_POR_PERGUNTA);
        document.getElementById("tempo").style.width = resta * 100 + "%";
        if (respondida) return;
        if (resta === 0) return responder(null, pergunta.certa);   // acabou o tempo
        timer = requestAnimationFrame(contarTempo);
    })();
}

function responder(escolhida, certa) {
    if (respondida) return;
    respondida = true;
    cancelAnimationFrame(timer);

    const botoes = [...document.querySelectorAll(".opcao")];
    botoes.forEach((b) => {
        b.disabled = true;
        if (b.textContent === certa) b.classList.add("certa");
        else if (b.textContent === escolhida) b.classList.add("errada");
    });

    if (escolhida === certa) {
        acertos++;
        sequencia++;
        // 10 pontos + bônus pela rapidez (até 5) + bônus pela sequência
        const rapidez = Math.round(5 * (1 - (performance.now() - inicioPergunta) / TEMPO_POR_PERGUNTA));
        pontos += 10 + Math.max(0, rapidez) + (sequencia >= 2 ? sequencia * 2 : 0);
        document.getElementById("sequencia").textContent = sequencia >= 2 ? `🔥 ${sequencia} seguidos! Bônus!` : "✅ Acertou!";
    } else {
        sequencia = 0;
        document.getElementById("sequencia").textContent = escolhida === null ? "⏰ Acabou o tempo!" : "❌ Errou!";
    }
    document.getElementById("pontos").textContent = `${pontos} pts`;
    setTimeout(proximaPergunta, 1300);
}

function terminarQuiz() {
    mostrarTela("quiz-fim");
    const recordeAntigo = lerRecorde();
    const bateuRecorde = pontos > recordeAntigo;
    if (bateuRecorde) salvarRecorde(pontos);

    document.getElementById("fim-pontos").textContent = `${pontos} pontos`;
    const frases = [
        [9, "🏆", "Você é praticamente uma agenda humana!"],
        [6, "🎉", "Mandou bem! Conhece bem a galera."],
        [3, "🙂", "Dá pro gasto... mas confira a lista de vez em quando!"],
        [0, "🙈", "Ainda bem que o Niver existe, né?"],
    ];
    const [, emoji, frase] = frases.find(([minimo]) => acertos >= minimo);
    document.getElementById("fim-emoji").textContent = emoji;
    document.getElementById("fim-texto").textContent =
        `${acertos} de ${TOTAL_PERGUNTAS} acertos. ${frase}` + (bateuRecorde ? " 🥇 NOVO RECORDE!" : "");
    if (acertos >= 6 || bateuRecorde) soltarConfete();
    atualizarRecorde();
}

function atualizarRecorde() {
    const recorde = lerRecorde();
    document.getElementById("recorde").textContent = recorde ? `Seu recorde: ${recorde} pontos` : "";
}

document.getElementById("comecar-quiz").addEventListener("click", comecarQuiz);
document.getElementById("de-novo").addEventListener("click", comecarQuiz);
atualizarRecorde();
