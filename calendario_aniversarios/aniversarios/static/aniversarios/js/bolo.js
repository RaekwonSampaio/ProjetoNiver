/* =====================================================================
   BOLO DE SOPRAR VELAS
   - Clicar numa vela apaga ela.
   - O botão do microfone pede permissão e "escuta" o volume. Quando o som
     passa de um limite (um sopro faz bastante barulho no microfone), as
     velas vão apagando, uma de cada vez.
   - Quando todas apagam: confete e a mensagem de parabéns.
   Obs.: o navegador só libera o microfone em sites seguros (https) ou em
   localhost, então funciona no runserver normalmente.
   ===================================================================== */

const velas = [...document.querySelectorAll(".vela")];
const palco = document.getElementById("palco");
const textoStatus = document.getElementById("status");
const final = document.getElementById("final");
const botaoMicrofone = document.getElementById("microfone");
const medidor = document.getElementById("medidor");
const medidorBarra = document.getElementById("medidor-barra");

const LIMITE_SOPRO = 0.12;   // volume mínimo para contar como sopro (0 a 1)
let microfoneLigado = false;
let ultimoApagao = 0;

function velasAcesas() {
    return velas.filter((v) => !v.classList.contains("apagada"));
}

function apagar(vela) {
    if (vela.classList.contains("apagada")) return;
    vela.classList.add("apagada");
    verificarFim();
}

function verificarFim() {
    const restantes = velasAcesas().length;
    if (restantes === 0) {
        palco.classList.add("apagado");
        textoStatus.textContent = "";
        final.style.display = "block";
        soltarConfete(250);
    } else {
        textoStatus.textContent = `Falta${restantes > 1 ? "m" : ""} ${restantes} vela${restantes > 1 ? "s" : ""}!`;
    }
}

// Clique em cada vela
velas.forEach((vela) => vela.addEventListener("click", () => apagar(vela)));

// Acender tudo de novo
document.getElementById("reacender").addEventListener("click", () => {
    velas.forEach((v) => v.classList.remove("apagada"));
    palco.classList.remove("apagado");
    final.style.display = "none";
    textoStatus.textContent = microfoneLigado ? "Pode soprar de novo! 🌬️" : "";
});

// ----- Microfone -----
botaoMicrofone.addEventListener("click", async () => {
    if (microfoneLigado) return;
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const contexto = new AudioContext();
        const analisador = contexto.createAnalyser();
        analisador.fftSize = 512;
        contexto.createMediaStreamSource(stream).connect(analisador);
        const amostras = new Uint8Array(analisador.fftSize);

        microfoneLigado = true;
        botaoMicrofone.textContent = "🎤 Microfone ligado, pode soprar!";
        botaoMicrofone.disabled = true;
        medidor.style.display = "block";
        textoStatus.textContent = "Sopre forte no microfone! 🌬️";

        function escutar() {
            // Lê o som e calcula o volume (RMS): quanto o sinal se afasta do "silêncio" (128)
            analisador.getByteTimeDomainData(amostras);
            let soma = 0;
            for (const amostra of amostras) {
                const valor = (amostra - 128) / 128;
                soma += valor * valor;
            }
            const volume = Math.sqrt(soma / amostras.length);
            medidorBarra.style.width = Math.min(100, volume / LIMITE_SOPRO * 60) + "%";

            // Sopro forte apaga uma vela a cada 150 ms
            const agora = performance.now();
            if (volume > LIMITE_SOPRO && agora - ultimoApagao > 150) {
                const acesas = velasAcesas();
                if (acesas.length) {
                    apagar(acesas[Math.floor(Math.random() * acesas.length)]);
                    ultimoApagao = agora;
                }
            }
            requestAnimationFrame(escutar);
        }
        escutar();
    } catch (erro) {
        textoStatus.textContent = "Não consegui usar o microfone 😕 Clique nas velas para apagar.";
    }
});
