/* =====================================================================
   CONFETE (feito na mão, sem biblioteca)
   Cria pedacinhos coloridos no topo da tela, que caem com "gravidade" e
   giram. Para usar em qualquer página: soltarConfete();
   Ou coloque o atributo data-confete em algum elemento do HTML, que ele
   dispara sozinho quando a página carrega.
   ===================================================================== */

function soltarConfete(quantidade = 180) {
    const canvas = document.getElementById("confete");
    const ctx = canvas.getContext("2d");
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const cores = ["#7c4dff", "#ff5c8a", "#ffc94d", "#22c55e", "#3d9be9"];

    const pedacos = [];
    for (let i = 0; i < quantidade; i++) {
        pedacos.push({
            x: Math.random() * canvas.width,
            y: -20 - Math.random() * canvas.height * 0.5,
            largura: 6 + Math.random() * 6,
            altura: 10 + Math.random() * 8,
            cor: cores[Math.floor(Math.random() * cores.length)],
            vx: -2 + Math.random() * 4,      // velocidade para os lados
            vy: 2 + Math.random() * 4,       // velocidade para baixo
            giro: Math.random() * 360,
            velGiro: -8 + Math.random() * 16,
        });
    }

    const inicio = performance.now();
    function desenhar(agora) {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (const p of pedacos) {
            p.x += p.vx;
            p.y += p.vy;
            p.vy += 0.05;          // gravidade
            p.giro += p.velGiro;
            ctx.save();
            ctx.translate(p.x, p.y);
            ctx.rotate(p.giro * Math.PI / 180);
            ctx.fillStyle = p.cor;
            ctx.fillRect(-p.largura / 2, -p.altura / 2, p.largura, p.altura);
            ctx.restore();
        }
        if (agora - inicio < 4500) {
            requestAnimationFrame(desenhar);
        } else {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
    }
    requestAnimationFrame(desenhar);
}

if (document.querySelector("[data-confete]")) {
    window.addEventListener("load", () => soltarConfete());
}
