/* =====================================================================
   CARTÃO DE PARABÉNS
   1. Presente: o cartão começa embrulhado; clicando, a tampa voa e ele aparece.
   2. Mensagem: o que você digita aparece no cartão e vai para o link do WhatsApp.
   3. Adesivos: arraste da paleta para o cartão; dentro do cartão dá para
      mudar de lugar; dois cliques removem.
   4. Cores: troca o fundo do cartão.
   ===================================================================== */

const cartao = document.getElementById("cartao");

// ----- 1. Presente -----
const presente = document.getElementById("presente");
if (presente) {
    function abrirPresente() {
        presente.classList.add("abrindo");
        setTimeout(() => {
            cartao.classList.remove("escondido");
            cartao.classList.add("revelado");
            soltarConfete(200);
        }, 450);
        setTimeout(() => presente.remove(), 1100);
    }
    presente.addEventListener("click", abrirPresente);
    presente.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") abrirPresente(); });
}

// ----- 2. Mensagem e WhatsApp -----
const campo = document.getElementById("mensagem");
const previa = document.getElementById("previa");
const enviar = document.getElementById("enviar");
const numero = document.getElementById("dados-cartao").dataset.numero;

/* Link do WhatsApp: https://wa.me/<número>?text=<mensagem codificada>
   Sem número, wa.me/?text=... deixa a pessoa escolher o contato. */
function atualizarMensagem() {
    previa.textContent = campo.value;
    enviar.href = "https://wa.me/" + numero + "?text=" + encodeURIComponent(campo.value);
}
campo.addEventListener("input", atualizarMensagem);
atualizarMensagem();

document.getElementById("copiar").addEventListener("click", async (evento) => {
    try {
        await navigator.clipboard.writeText(campo.value);
        evento.target.textContent = "✓ Copiado!";
    } catch {
        evento.target.textContent = "Não deu para copiar 😕";
    }
    setTimeout(() => (evento.target.textContent = "📋 Copiar"), 1500);
});

// ----- 3. Adesivos -----
let arrastado = null;          // adesivo que está sendo arrastado
let deslocX = 0, deslocY = 0;  // onde o dedo/mouse pegou no adesivo

function comecarArrasto(adesivo, evento) {
    arrastado = adesivo;
    const caixa = adesivo.getBoundingClientRect();
    deslocX = evento.clientX - caixa.left;
    deslocY = evento.clientY - caixa.top;
    adesivo.classList.add("arrastando");
    adesivo.setPointerCapture(evento.pointerId);
}

function criarAdesivo(emoji, evento) {
    const adesivo = document.createElement("span");
    adesivo.className = "adesivo";
    adesivo.textContent = emoji;
    // Começa "solto" na tela, seguindo o mouse; quando soltar, vai para dentro do cartão
    adesivo.style.position = "fixed";
    adesivo.style.left = evento.clientX - 22 + "px";
    adesivo.style.top = evento.clientY - 22 + "px";
    document.body.appendChild(adesivo);
    prepararAdesivo(adesivo);
    comecarArrasto(adesivo, evento);
}

function prepararAdesivo(adesivo) {
    adesivo.addEventListener("pointerdown", (evento) => {
        evento.preventDefault();
        comecarArrasto(adesivo, evento);
    });
    adesivo.addEventListener("pointermove", (evento) => {
        if (arrastado !== adesivo) return;
        if (adesivo.style.position === "fixed") {
            adesivo.style.left = evento.clientX - deslocX + "px";
            adesivo.style.top = evento.clientY - deslocY + "px";
        } else {
            const caixaCartao = cartao.getBoundingClientRect();
            adesivo.style.left = evento.clientX - caixaCartao.left - deslocX + "px";
            adesivo.style.top = evento.clientY - caixaCartao.top - deslocY + "px";
        }
    });
    adesivo.addEventListener("pointerup", (evento) => {
        if (arrastado !== adesivo) return;
        arrastado = null;
        adesivo.classList.remove("arrastando");
        const caixaCartao = cartao.getBoundingClientRect();
        const dentro = evento.clientX > caixaCartao.left && evento.clientX < caixaCartao.right &&
                       evento.clientY > caixaCartao.top && evento.clientY < caixaCartao.bottom;
        if (!dentro || cartao.classList.contains("escondido")) {
            adesivo.remove();   // soltou fora do cartão: some
            return;
        }
        if (adesivo.style.position === "fixed") {
            // Passa a "morar" dentro do cartão, com posição relativa a ele
            adesivo.style.position = "absolute";
            adesivo.style.left = evento.clientX - caixaCartao.left - deslocX + "px";
            adesivo.style.top = evento.clientY - caixaCartao.top - deslocY + "px";
            cartao.appendChild(adesivo);
        }
    });
    adesivo.addEventListener("dblclick", () => adesivo.remove());
}

document.querySelectorAll("#paleta span").forEach((item) => {
    item.addEventListener("pointerdown", (evento) => {
        evento.preventDefault();
        criarAdesivo(item.textContent, evento);
    });
});

document.getElementById("limpar").addEventListener("click", () => {
    cartao.querySelectorAll(".adesivo").forEach((a) => a.remove());
});

// ----- 4. Cores -----
document.querySelectorAll("#cores button").forEach((botao) => {
    botao.addEventListener("click", () => {
        cartao.style.background = botao.dataset.fundo;
        document.querySelectorAll("#cores button").forEach((b) => b.classList.remove("ativa"));
        botao.classList.add("ativa");
    });
});
