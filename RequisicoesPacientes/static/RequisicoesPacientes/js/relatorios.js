// Painel de relatórios: desenha os gráficos usando o Chart.js e atualiza cada um quando o Ano ou Mês dele muda lançando um GET em RelatorioDadosView, que devolve JSON.
document.addEventListener("DOMContentLoaded", () => {
    configurarDialogRelatorio();
    if (typeof Chart === "undefined") {
        console.error("Chart.js não carregou; os gráficos não serão exibidos.");
        return;
    }

    const estilo = getComputedStyle(document.documentElement);
    const corTexto = estilo.getPropertyValue("--black").trim() || "#484848";
    const corGrade = estilo.getPropertyValue("--light-gray").trim() || "#E9E9E9";

    Chart.defaults.font.family = estilo.getPropertyValue("--system-font").trim() || "Inter, sans-serif";
    Chart.defaults.color = corTexto;


    // Corta nomes longos de procedimento no eixo 
    const encurtar = (texto, max = 17) => (texto.length > max ? texto.slice(0, max - 1) + "…" : texto);

    function opcoesBarra(dados) {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: Boolean(dados.legenda),
                    position: "bottom",
                    align: "start",
                    labels: { boxWidth: 22, boxHeight: 22, useBorderRadius: true, borderRadius: 4 },
                },
                tooltip: {
                    callbacks: { title: (itens) => dados.labels[itens[0].dataIndex] },
                },
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: {
                        autoSkip: false,
                        maxRotation: 0,
                        callback: (_, i) => [encurtar(String(dados.labels[i])), String(dados.valores[i])],
                    },
                },
                y: {
                    beginAtZero: true,
                    grid: { color: corGrade },
                    border: { display: true },
                    ticks: { precision: 0 },
                },
            },
        };
    }

    function opcoesRosca() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "42%",
            plugins: {
                legend: {
                    position: "right",
                    labels: { boxWidth: 22, boxHeight: 22, useBorderRadius: true, borderRadius: 4, padding: 12 },
                },
            },
        };
    }

    function configuracao(dados) {
        const conjunto = {
            label: dados.legenda || "Requisições",
            data: dados.valores,
            backgroundColor: dados.cores,
        };
        if (dados.tipo === "bar") {
            conjunto.borderRadius = { topLeft: 6, topRight: 6 };
            conjunto.maxBarThickness = 50;
        } else {
            conjunto.borderWidth = 0;
        }
        return {
            type: dados.tipo,
            data: { labels: dados.labels, datasets: [conjunto] },
            options: dados.tipo === "bar" ? opcoesBarra(dados) : opcoesRosca(),
        };
    }

    function mostrar(card, dados) {
        card.querySelector("[data-titulo]").textContent = dados.titulo;
        card.querySelector("canvas").setAttribute("aria-label", dados.titulo);
        const vazio = dados.valores.every((v) => v === 0);
        card.querySelector("[data-vazio]").hidden = !vazio;

        if (card.grafico) card.grafico.destroy();
        card.grafico = new Chart(card.querySelector("canvas"), configuracao(dados));
    }

    document.querySelectorAll(".relatorio-grafico").forEach((card) => {
        const inicial = JSON.parse(card.querySelector('script[type="application/json"]').textContent);
        mostrar(card, inicial);

        let requisicaoAtual = null;
        card.querySelectorAll("select[data-filtro]").forEach((select) => {
            select.addEventListener("change", async () => {
                const params = new URLSearchParams();
                card.querySelectorAll("select[data-filtro]").forEach((s) => params.set(s.name, s.value));

                // Se o usuário trocar de novo antes da resposta, a anterior é cancelada
                if (requisicaoAtual) requisicaoAtual.abort();
                requisicaoAtual = new AbortController();
                card.classList.add("is-carregando");
                try {
                    const resposta = await fetch(`${card.dataset.url}?${params}`, {
                        headers: { Accept: "application/json" },
                        signal: requisicaoAtual.signal,
                    });
                    if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
                    mostrar(card, await resposta.json());
                } catch (erro) {
                    if (erro.name !== "AbortError") {
                        console.error("Erro ao atualizar o gráfico", card.dataset.grafico, erro);
                    }
                } finally {
                    card.classList.remove("is-carregando");
                }
            });
        });
    });

});


function configurarDialogRelatorio() {
    const dialog = document.querySelector("[data-dialog-relatorio]");
    if (!dialog) return;
    document.querySelectorAll("[data-abrir-relatorio]").forEach((botao) => {
        botao.addEventListener("click", () => dialog.showModal());
    });
    dialog.querySelector("[data-fechar-relatorio]").addEventListener("click", () => dialog.close());
    dialog.querySelector("form").addEventListener("submit", () => dialog.close());
    dialog.addEventListener("click", (evento) => {
        if (evento.target === dialog) dialog.close();
    });
}