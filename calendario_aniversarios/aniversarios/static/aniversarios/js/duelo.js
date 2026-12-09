/* =====================================================================
   DUELO ANIMADO (tudo acontece no navegador, sem recarregar a página)

   Regras:
   - Cada lutador começa com 100 HP (pontos de vida).
   - São 5 atributos; cada um só pode ser usado uma vez (5 rodadas).
   - Na rodada, maior valor vence. Quem perde leva 34 de dano.
   - 3 derrotas = 0 HP = nocaute. Se acabarem as rodadas, vence quem
     tiver mais HP.

   Os valores vêm do Django pelo json_script (id="dados-duelo").
   ===================================================================== */

const dados = JSON.parse(document.getElementById("dados-duelo").textContent);
const DANO = 34;
const TOTAL_RODADAS = Object.keys(dados.nomes_atributos).length;

const cartas = { a: document.getElementById("carta-a"), b: document.getElementById("carta-b") };
const narrador = document.getElementById("narrador");
const botoes = [...document.querySelectorAll("#atributos button")];

let vida, rodada, ocupado;

function narrar(texto) {
    narrador.textContent = texto;
    narrador.classList.remove("pop");
    void narrador.offsetWidth;   // truque para reiniciar a animação CSS
    narrador.classList.add("pop");
}

function atualizarVida(lado) {
    const barra = document.getElementById("hp-" + lado);
    barra.style.width = vida[lado] + "%";
    barra.className = vida[lado] <= 34 ? "baixa" : vida[lado] <= 66 ? "media" : "";
    document.getElementById("hp-texto-" + lado).textContent = vida[lado] + " HP";
}

/* Efeito "caça-níquel": o número fica trocando aleatoriamente e para no valor certo */
function girarNumero(elemento, valorFinal, duracao = 1000) {
    return new Promise((pronto) => {
        const inicio = performance.now();
        const maximo = Math.max(valorFinal * 1.5, 10);
        function passo(agora) {
            if (agora - inicio < duracao) {
                elemento.textContent = Math.floor(Math.random() * maximo);
                requestAnimationFrame(passo);
            } else {
                elemento.textContent = valorFinal;
                pronto();
            }
        }
        requestAnimationFrame(passo);
    });
}

function linha(lado, atributo) {
    return cartas[lado].querySelector(`li[data-atributo="${atributo}"]`);
}

async function jogarRodada(atributo, botao) {
    if (ocupado) return;
    ocupado = true;
    botao.disabled = true;
    botoes.forEach((b) => (b.style.pointerEvents = "none"));

    const valorA = dados.a.atributos[atributo];
    const valorB = dados.b.atributos[atributo];
    const linhaA = linha("a", atributo);
    const linhaB = linha("b", atributo);

    narrar(`${dados.nomes_atributos[atributo]}... 🥁`);
    linhaA.classList.add("jogando");
    linhaB.classList.add("jogando");
    await Promise.all([
        girarNumero(linhaA.querySelector("strong"), valorA),
        girarNumero(linhaB.querySelector("strong"), valorB, 1300),
    ]);
    linhaA.classList.remove("jogando");
    linhaB.classList.remove("jogando");

    if (valorA === valorB) {
        linhaA.classList.add("empatou");
        linhaB.classList.add("empatou");
        narrar(`🤝 Empate! (${valorA} x ${valorB}) Ninguém se machucou.`);
    } else {
        const vencedor = valorA > valorB ? "a" : "b";
        const perdedor = vencedor === "a" ? "b" : "a";
        linha(vencedor, atributo).classList.add("ganhou");
        linha(perdedor, atributo).classList.add("perdeu");

        vida[perdedor] = Math.max(0, vida[perdedor] - DANO);
        atualizarVida(perdedor);
        cartas[perdedor].classList.remove("apanhando");
        void cartas[perdedor].offsetWidth;
        cartas[perdedor].classList.add("apanhando");

        const golpes = ["acertou em cheio", "mandou um golpe crítico", "deu um combo", "não teve dó"];
        const golpe = golpes[Math.floor(Math.random() * golpes.length)];
        narrar(`💥 ${dados[vencedor].nome} ${golpe}! (${Math.max(valorA, valorB)} x ${Math.min(valorA, valorB)})`);
    }

    rodada++;
    document.getElementById("rodada").textContent = `${Math.min(rodada, TOTAL_RODADAS)}/${TOTAL_RODADAS}`;

    const acabou = vida.a === 0 || vida.b === 0 || rodada > TOTAL_RODADAS;
    if (acabou) {
        setTimeout(terminar, 900);
    } else {
        botoes.forEach((b) => (b.style.pointerEvents = ""));
        ocupado = false;
    }
}

function terminar() {
    document.getElementById("atributos").style.display = "none";
    document.getElementById("fim").style.display = "block";
    let texto;
    if (vida.a === vida.b) {
        texto = "🤝 Empate técnico! Os dois vão ganhar bolo.";
    } else {
        const campeao = vida.a > vida.b ? "a" : "b";
        const derrotado = campeao === "a" ? "b" : "a";
        cartas[campeao].classList.add("campea");
        cartas[derrotado].classList.add("derrotada");
        texto = vida[derrotado] === 0
            ? `🏆 NOCAUTE! ${dados[campeao].nome} venceu!`
            : `🏆 ${dados[campeao].nome} venceu por pontos!`;
        soltarConfete();
    }
    document.getElementById("fim-texto").textContent = texto;
    narrar("Fim de jogo!");
}

function comecar() {
    vida = { a: 100, b: 100 };
    rodada = 1;
    ocupado = false;
    atualizarVida("a");
    atualizarVida("b");
    document.getElementById("rodada").textContent = `1/${TOTAL_RODADAS}`;
    document.getElementById("atributos").style.display = "";
    document.getElementById("fim").style.display = "none";
    botoes.forEach((b) => { b.disabled = false; b.style.pointerEvents = ""; });

    for (const lado of ["a", "b"]) {
        const carta = cartas[lado];
        carta.classList.remove("campea", "derrotada", "apanhando");
        carta.classList.add("virada");   // mostra o verso
        carta.querySelectorAll("li").forEach((li) => {
            li.className = "";
            li.querySelector("strong").textContent = "???";
        });
    }
    // Vira as cartas uma depois da outra
    setTimeout(() => cartas.a.classList.remove("virada"), 300);
    setTimeout(() => cartas.b.classList.remove("virada"), 650);
    narrar("Escolha um atributo para atacar! 👇");
}

botoes.forEach((botao) => {
    botao.addEventListener("click", () => jogarRodada(botao.dataset.atributo, botao));
});
document.getElementById("revanche").addEventListener("click", comecar);

comecar();
