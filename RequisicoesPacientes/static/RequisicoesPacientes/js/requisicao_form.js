document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // 1. Lógica de Unidade/Profissional
    // ==========================================
    const unidadeEl = document.getElementById("id_unidade_solicitante");
    const profissionalEl = document.getElementById("id_profissional_solicitante");

    if (unidadeEl && profissionalEl) {
        function syncProfissionalState() {
            const ts = profissionalEl.tomselect;
            const hasUnidade = unidadeEl.value && unidadeEl.value.trim() !== "";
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

        unidadeEl.addEventListener("change", syncProfissionalState);
        syncProfissionalState();

        let tries = 0;
        const timer = setInterval(function () {
            if (profissionalEl.tomselect || tries++ > 20) {
                clearInterval(timer);
                syncProfissionalState();
            }
        }, 50);
    }

    // ==========================================
    // 2. Lógica de Data de Marcação (SEM DIV)
    // ==========================================
    const statusEl = document.getElementById("id_status");
    const inputDataMarcada = document.getElementById("id_data_marcada");

    if (statusEl && inputDataMarcada) {
        // Encontra o container do campo (field-wrapper) subindo na árvore
        const wrapperDataMarcada = inputDataMarcada.closest('.field-wrapper');

        function toggleDataMarcada() {
            const statusValue = statusEl.tomselect ? statusEl.tomselect.getValue() : statusEl.value;

            if (statusValue === 'Marcada') {
                if (wrapperDataMarcada) {
                    wrapperDataMarcada.style.display = 'block';
                }
                setTimeout(() => {
                    inputDataMarcada.focus();
                }, 100);
            } else {
                if (wrapperDataMarcada) {
                    wrapperDataMarcada.style.display = 'none';
                }
                inputDataMarcada.value = '';
            }
        }

        if (statusEl.tomselect) {
            statusEl.tomselect.on('change', toggleDataMarcada);
        } else {
            statusEl.addEventListener('change', toggleDataMarcada);
        }

        setTimeout(toggleDataMarcada, 300);
    }
});