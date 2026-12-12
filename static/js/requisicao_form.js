document.addEventListener("DOMContentLoaded", function () {
    const unidadeEl = document.getElementById("id_unidade_solicitante");
    const profissionalEl = document.getElementById("id_profissional_solicitante");

    if (!unidadeEl || !profissionalEl) return;

    function syncProfissionalState() {
    const ts = profissionalEl.tomselect;
    const hasUnidade = unidadeEl.value && unidadeEl.value.trim() !== "";

    // Encontra o field-container pai
    const container = profissionalEl.closest('.field-container');

    if (ts) {
        if (hasUnidade) {
            ts.enable();
            container?.classList.remove('field-disabled');
        } else {
            ts.clear(true);
            ts.disable();
            container?.classList.add('field-disabled');
        }
    } else {
        profissionalEl.disabled = !hasUnidade;
        if (hasUnidade) {
            container?.classList.remove('field-disabled');
        } else {
            container?.classList.add('field-disabled');
        }
    }
    }

    // Escuta as mudanças na unidade
    unidadeEl.addEventListener("change", syncProfissionalState);

    // Executa uma vez ao carregar a página (para o caso de edição)
    syncProfissionalState();

    // Como o TomSelect inicializa de forma assíncrona, faz polling por um curto período para garantir a captura da instância
    let tries = 0;
    const timer = setInterval(function () {
        if (profissionalEl.tomselect || tries++ > 20) {
            clearInterval(timer);
            syncProfissionalState();
        }
    }, 50);
});