document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-filter-form]").forEach((form) => {
        // Selects: continuam submetendo ao mudar
        form.querySelectorAll("select").forEach((select) => {
            select.addEventListener("change", () => form.requestSubmit());
        });

        const search = form.querySelector('input[name="q"]');

        if (search) {
            // Enter dentro do campo de pesquisa submete
            search.addEventListener("keydown", (event) => {
                if (event.key === "Enter") {
                    event.preventDefault();
                    form.requestSubmit();
                }
            });

            // Evento "search" (botão "x" nativo do type="search") submete
            search.addEventListener("search", () => {
                form.requestSubmit();
            });
        }

        // Lupa: procura o ícone dentro do container da pesquisa
        const searchContainer = form.querySelector(".filter-search");
        if (searchContainer) {
            searchContainer.addEventListener("click", (event) => {
                // Se clicou no ícone da lupa (dentro do .filter-search, fora do input), submete
                if (event.target !== search) {
                    form.requestSubmit();
                }
            });
        }

        // Não poluir a URL com parâmetros vazios
        form.addEventListener("formdata", (event) => {
            for (const [key, value] of [...event.formData.entries()]) {
                if (value === "") event.formData.delete(key);
            }
        });
    });
});