document.addEventListener("DOMContentLoaded", () => {
    const barra = document.querySelector("[data-lote-barra]");
    const tabela = document.querySelector("[data-tabela-lote]");
    if (!barra || !tabela) return;

    const selectAcao = barra.querySelector("[data-lote-acao]");
    const campoData = barra.querySelector("[data-lote-data]");
    const inputData = campoData.querySelector("input");
    const botaoAplicar = barra.querySelector("[data-lote-aplicar]");
    const contador = barra.querySelector("[data-lote-contador]");
    const botaoLimpar = barra.querySelector("[data-lote-limpar]");
    const erro = barra.querySelector("[data-lote-erro]");
    const marcarTodas = tabela.querySelector("[data-lote-todas]");
    const urlLote = new URL(barra.dataset.url, window.location.href);

    const selecionadas = new Set(
        (new URLSearchParams(window.location.search).get("sel") || "")
            .split(",")
            .filter((v) => /^\d+$/.test(v))
    );
    const caixas = () => [...tabela.querySelectorAll("tbody .lote-checkbox")];

    // URL com (ou sem) a seleção atual
    function comSelecao(href, manter = true) {
        const url = new URL(href, window.location.href);
        if (manter && selecionadas.size) url.searchParams.set("sel", [...selecionadas].join(","));
        else url.searchParams.delete("sel");
        return url.pathname + url.search + url.hash;
    }

    function sincronizar() {
        const total = selecionadas.size;
        contador.textContent = `${total} ${total === 1 ? "item selecionado" : "itens selecionados"}`;
        botaoLimpar.hidden = total === 0;

        caixas().forEach((c) => c.closest("tr").classList.toggle("is-selecionada", c.checked));
        const visiveis = caixas();
        const marcadas = visiveis.filter((c) => c.checked).length;
        marcarTodas.checked = visiveis.length > 0 && marcadas === visiveis.length;
        marcarTodas.indeterminate = marcadas > 0 && marcadas < visiveis.length;

        // Paginação e "Limpar filtros" levam a seleção junto
        history.replaceState(null, "", comSelecao(window.location.href));
        document
            .querySelectorAll(".pagination-list a[href], .filter-clear-item a[href]")
            .forEach((link) => link.setAttribute("href", comSelecao(link.getAttribute("href"))));
    }

    caixas().forEach((caixa) => {
        caixa.addEventListener("change", () => {
            if (caixa.checked) selecionadas.add(caixa.value);
            else selecionadas.delete(caixa.value);
            erro.textContent = "";
            sincronizar();
        });
    });

    marcarTodas.addEventListener("change", () => {
        caixas().forEach((caixa) => {
            caixa.checked = marcarTodas.checked;
            if (caixa.checked) selecionadas.add(caixa.value);
            else selecionadas.delete(caixa.value);
        });
        sincronizar();
    });

    botaoLimpar.addEventListener("click", () => {
        selecionadas.clear();
        // Recarrega para sumirem as linhas "selecionadas em outras páginas"
        if (tabela.querySelector(".lote-linha-fixada")) {
            window.location.href = comSelecao(window.location.href, false);
            return;
        }
        caixas().forEach((c) => (c.checked = false));
        sincronizar();
    });

    // Pesquisar/filtrar também mantém a seleção
    document.querySelectorAll("[data-filter-form]").forEach((form) => {
        form.addEventListener("formdata", (evento) => {
            if (selecionadas.size) evento.formData.set("sel", [...selecionadas].join(","));
        });
    });

    // "Marcar requisições" pede a data da marcação
    selectAcao.addEventListener("change", () => {
        campoData.hidden = selectAcao.value !== "marcar";
        erro.textContent = "";
    });

    botaoAplicar.addEventListener("click", () => {
        const acao = selectAcao.value;
        const rotulo = selectAcao.selectedOptions[0].textContent.trim();
        if (!selecionadas.size) return (erro.textContent = "Selecione ao menos uma requisição.");
        if (!acao) return (erro.textContent = "Escolha uma ação.");
        if (acao === "marcar" && !inputData.value) return (erro.textContent = "Informe a data da marcação.");
        erro.textContent = "";

        const n = selecionadas.size;
        const quantidade = `${n} ${n === 1 ? "requisição" : "requisições"}`;
        let detalhe = "O status de todas as requisições selecionadas será alterado.";
        if (acao === "marcar") {
            detalhe = `Data da marcação: ${inputData.value.split("-").reverse().join("/")}.`;
        } else if (acao === "pendente") {
            detalhe = "As datas de marcação dessas requisições serão apagadas.";
        }

        abrirModal({
            url: urlLote.href,
            titulo: rotulo,
            mensagem: `${rotulo}: ${quantidade}?`,
            submensagem: detalhe,
            acao: "Aplicar",
            tipo: acao === "cancelar" ? "danger" : "neutral",
        });
    });

    // O modal do projeto só envia o CSRF: na hora de confirmar, acrescenta os dados do lote
    const modalForm = document.getElementById("modal-form");
    if (modalForm) {
        modalForm.addEventListener("submit", () => {
            modalForm.querySelectorAll("[data-lote-injetado]").forEach((el) => el.remove());
            if (new URL(modalForm.action, window.location.href).pathname !== urlLote.pathname) return;

            const campos = {
                acao: selectAcao.value,
                data_marcada: inputData.value,
                next: comSelecao(window.location.href, false), // depois de aplicar, a seleção zera
            };
            const adicionar = (nome, valor) => {
                const input = document.createElement("input");
                input.type = "hidden";
                input.name = nome;
                input.value = valor;
                input.dataset.loteInjetado = "";
                modalForm.appendChild(input);
            };
            Object.entries(campos).forEach(([nome, valor]) => adicionar(nome, valor));
            selecionadas.forEach((id) => adicionar("ids", id));
        });
    }

    sincronizar();
});
