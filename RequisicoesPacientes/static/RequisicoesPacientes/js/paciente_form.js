document.addEventListener("DOMContentLoaded", function () {
    // Função genérica para sincronizar o estado do campo filho
    function syncChildState(parentEl, childEl) {
        if (!parentEl || !childEl) return;

        const tsChild = childEl.tomselect;
        const hasParentValue = parentEl.value && parentEl.value.trim() !== "";
        const container = childEl.closest('.field-container');

        if (tsChild) {
            if (hasParentValue) {
                tsChild.enable();
                container?.classList.remove('field-disabled');
            } else {
                tsChild.clear(true); // Limpa o valor selecionado
                tsChild.disable();
                container?.classList.add('field-disabled');
            }
        } else {
            childEl.disabled = !hasParentValue;
            if (hasParentValue) {
                container?.classList.remove('field-disabled');
            } else {
                container?.classList.add('field-disabled');
            }
        }
    }

    // Mapeamento dos campos encadeados
    const chains = [
        { parentId: "id_end_estado", childId: "id_end_municipio" },
        { parentId: "id_end_municipio", childId: "id_end_bairro" }
    ];

    chains.forEach(({ parentId, childId }) => {
        const parentEl = document.getElementById(parentId);
        const childEl = document.getElementById(childId);
        if (!parentEl || !childEl) return;

        // Escuta mudanças no pai
        parentEl.addEventListener("change", () => syncChildState(parentEl, childEl));

        // Executa uma vez ao carregar (para edição)
        syncChildState(parentEl, childEl);

        // Polling para garantir que a instância do TomSelect já foi inicializada
        let tries = 0;
        const timer = setInterval(() => {
            if (childEl.tomselect || tries++ > 20) {
                clearInterval(timer);
                syncChildState(parentEl, childEl);
            }
        }, 50);
    });
});