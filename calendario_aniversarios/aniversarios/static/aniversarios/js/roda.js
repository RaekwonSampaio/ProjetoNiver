/* =====================================================================
   RODA DO ANO GIRÁVEL
   - Arrastar (mouse ou dedo) gira a roda. Soltando com força, ela continua
     girando um pouco e vai parando (inércia).
   - Os nomes dos meses giram ao contrário, para ficarem sempre de pé.
   - Clicar numa bolinha (sem arrastar) abre o pop-up com a pessoa.
   ===================================================================== */

const svg = document.getElementById("roda");
const grupo = document.getElementById("roda-giratoria");
const textos = [...grupo.querySelectorAll("text")];

let angulo = 0;            // quanto a roda está girada, em graus
let arrastando = false;
let anguloInicialMouse = 0;
let anguloInicialRoda = 0;
let alvoDoClique = null;
let distanciaArrastada = 0;
let velocidade = 0;        // graus por quadro, para a inércia
let ultimoAngulo = 0;

function aplicarGiro() {
    grupo.style.transform = `rotate(${angulo}deg)`;
    textos.forEach((t) => (t.style.transform = `rotate(${-angulo}deg)`));
}

/* Ângulo (em graus) do ponteiro do mouse em relação ao centro da roda */
function anguloDoMouse(evento) {
    const caixa = svg.getBoundingClientRect();
    const cx = caixa.left + caixa.width / 2;
    const cy = caixa.top + caixa.height / 2;
    return Math.atan2(evento.clientY - cy, evento.clientX - cx) * 180 / Math.PI;
}

svg.addEventListener("pointerdown", (evento) => {
    arrastando = true;
    grupo.classList.remove("voltando");
    alvoDoClique = evento.target;
    distanciaArrastada = 0;
    velocidade = 0;
    anguloInicialMouse = anguloDoMouse(evento);
    anguloInicialRoda = angulo;
    ultimoAngulo = angulo;
    svg.setPointerCapture(evento.pointerId);
    svg.classList.add("arrastando");
});

svg.addEventListener("pointermove", (evento) => {
    if (!arrastando) return;
    let diferenca = anguloDoMouse(evento) - anguloInicialMouse;
    // Corrige o "pulo" quando o ângulo passa de 180° para -180°
    if (diferenca > 180) diferenca -= 360;
    if (diferenca < -180) diferenca += 360;
    distanciaArrastada = Math.max(distanciaArrastada, Math.abs(diferenca));
    angulo = anguloInicialRoda + diferenca;
    velocidade = angulo - ultimoAngulo;
    ultimoAngulo = angulo;
    aplicarGiro();
});

svg.addEventListener("pointerup", () => {
    arrastando = false;
    svg.classList.remove("arrastando");

    // Quase não arrastou + soltou em cima de uma bolinha = clique
    if (distanciaArrastada < 3 && alvoDoClique.classList.contains("bolinha")) {
        abrirPopup(alvoDoClique.dataset);
        return;
    }
    // Inércia: continua girando e vai freando
    function frear() {
        if (arrastando || Math.abs(velocidade) < 0.1) return;
        angulo += velocidade;
        velocidade *= 0.94;
        aplicarGiro();
        requestAnimationFrame(frear);
    }
    requestAnimationFrame(frear);
});

/* Botão "Voltar para hoje": desgira suavemente (a transição está no CSS, classe .voltando) */
document.getElementById("roda-hoje").addEventListener("click", () => {
    velocidade = 0;
    angulo = Math.round(angulo / 360) * 360;  // volta para a volta completa mais próxima
    grupo.classList.add("voltando");
    aplicarGiro();
});

// ----- Pop-up -----
const popup = document.getElementById("popup");

function abrirPopup(dados) {
    const avatar = document.getElementById("popup-avatar");
    avatar.textContent = dados.iniciais;
    avatar.style.background = dados.cor;
    document.getElementById("popup-nome").textContent = dados.nome;
    document.getElementById("popup-info").textContent = `${dados.data} · ${dados.signo}`;
    const dias = Number(dados.dias);
    document.getElementById("popup-quando").textContent =
        dias === 0 ? `🎂 É hoje! ${dados.idade} anos` :
        dias === 1 ? `⏰ Amanhã faz ${dados.idade} anos` :
        `Faz ${dados.idade} anos em ${dias} dias`;
    document.getElementById("popup-detalhe").href = dados.detalhe;
    document.getElementById("popup-cartao").href = dados.cartao;
    document.getElementById("popup-bolo").href = dados.bolo;
    popup.hidden = false;
}

function fecharPopup() { popup.hidden = true; }
document.getElementById("popup-fechar").addEventListener("click", fecharPopup);
popup.addEventListener("click", (evento) => { if (evento.target === popup) fecharPopup(); });
document.addEventListener("keydown", (evento) => { if (evento.key === "Escape") fecharPopup(); });
