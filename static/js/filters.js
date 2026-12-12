document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-filter-form]").forEach((form) => {
        form.querySelectorAll("select").forEach((select) => {
            select.addEventListener("change", () => form.requestSubmit());
        });

        const search = form.querySelector('input[name="q"]');
        if (search) {
            search.addEventListener("search", () => {
                if (search.value === "") form.requestSubmit();
            });
        }

        // Não poluir a URL com parâmetros vazios (?q=&status=...)
        form.addEventListener("formdata", (event) => {
            for (const [key, value] of [...event.formData.entries()]) {
                if (value === "") event.formData.delete(key);
            }
        });
    });
});
