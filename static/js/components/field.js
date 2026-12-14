document.addEventListener('DOMContentLoaded', function() {

    // ==========================================
    // 1. Lógica de Upload de Arquivo (campo + modal)
    // ==========================================
    const fileContainers = document.querySelectorAll('.file-upload-container');
    let uploadInputAtivo = null; // input do campo que abriu o modal

    fileContainers.forEach(container => {
        const fileInput = container.querySelector('input[type="file"]');
        const btnUpload = container.querySelector('.btn-upload');
        const fileNameDisplay = container.querySelector('.file-name-display');

        if (fileInput && btnUpload && fileNameDisplay) {
            // Remove qualquer evento anterior para evitar duplicação
            const newBtnUpload = btnUpload.cloneNode(true);
            btnUpload.replaceWith(newBtnUpload);

            // Ao clicar no botão do campo, abre o modal (não o fileInput diretamente)
            newBtnUpload.addEventListener('click', function(event) {
                event.preventDefault();
                abrirModalUpload(fileInput);
            });

            fileInput.addEventListener('change', function() {
                // Limpa o estado anterior
                const iconElement = newBtnUpload.querySelector('i, span, svg');
                const btnText = newBtnUpload.querySelector('p');

                // Se não houver arquivo, reseta o visual
                if (!this.files || this.files.length === 0) {
                    fileNameDisplay.textContent = "Nenhum arquivo selecionado";
                    if (btnText) btnText.textContent = "Selecionar arquivo";
                    if (iconElement) {
                        iconElement.classList.remove('icon-big-check');
                        iconElement.classList.add('icon-file');
                    }
                    return;
                }

                const file = this.files[0];
                const maxSize = 5 * 1024 * 1024; // 5MB
                const validExtensions = ['.pdf', '.jpg', '.jpeg', '.png'];
                const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase();

                // 1. Validação de Extensão
                if (!validExtensions.includes(ext)) {
                    mostrarToast(`Extensão inválida. Envie apenas: ${validExtensions.join(', ')}`, 'error');
                    this.value = '';
                    fileNameDisplay.textContent = "Nenhum arquivo selecionado";
                    if (btnText) btnText.textContent = "Selecionar arquivo";
                    if (iconElement) {
                        iconElement.classList.remove('icon-big-check');
                        iconElement.classList.add('icon-file');
                    }
                    return;
                }

                // 2. Validação de Tamanho
                if (file.size > maxSize) {
                    mostrarToast(`Arquivo muito grande. Máximo permitido: 5MB. Tamanho atual: ${(file.size / (1024*1024)).toFixed(2)}MB`, 'error');
                    this.value = '';
                    fileNameDisplay.textContent = "Nenhum arquivo selecionado";
                    if (btnText) btnText.textContent = "Selecionar arquivo";
                    if (iconElement) {
                        iconElement.classList.remove('icon-big-check');
                        iconElement.classList.add('icon-file');
                    }
                    return;
                }

                // 3. Se passou nas validações, atualiza o visual
                fileNameDisplay.textContent = file.name;
                fileNameDisplay.classList.add('black');
                if (btnText) btnText.textContent = "Arquivo selecionado";
                if (iconElement) {
                    iconElement.classList.remove('icon-file');
                    iconElement.classList.add('icon-big-check');
                }
            });
        }
    });

    // ==========================================
    // 2. Lógica do Modal de Upload
    // ==========================================
    const modalUpload = document.getElementById('modal-upload');
    const dropzone = document.getElementById('upload-dropzone');
    const btnProcurar = document.getElementById('upload-btn-procurar');

    function abrirModalUpload(input) {
        uploadInputAtivo = input;
        if (modalUpload) modalUpload.style.display = 'flex';
        if (dropzone) dropzone.classList.remove('drag-over');
    }

    function fecharModalUpload() {
        if (modalUpload) modalUpload.style.display = 'none';
        uploadInputAtivo = null;
    }

    function aplicarArquivoNoInput(file) {
        if (!uploadInputAtivo || !file) return;

        // Cria DataTransfer para setar o file no input original
        const dt = new DataTransfer();
        dt.items.add(file);
        uploadInputAtivo.files = dt.files;

        // Dispara change para o field.js atualizar o visual (nome, ícone)
        uploadInputAtivo.dispatchEvent(new Event('change', { bubbles: true }));

        fecharModalUpload();
    }

    if (modalUpload) {
        // Botão "Procurar" dispara o input ativo
        if (btnProcurar) {
            btnProcurar.addEventListener('click', function(e) {
                e.stopPropagation();
                if (uploadInputAtivo) uploadInputAtivo.click();
            });
        }

        // Clique na dropzone (fora do botão) também dispara o input
        
        if (dropzone) {
            /*
            dropzone.addEventListener('click', function(e) {
                if (e.target === btnProcurar || (btnProcurar && btnProcurar.contains(e.target))) return;
                if (uploadInputAtivo) uploadInputAtivo.click();
            });
            */

            // Drag & drop
            dropzone.addEventListener('dragover', function(e) {
                e.preventDefault();
                dropzone.classList.add('drag-over');
            });

            dropzone.addEventListener('dragleave', function() {
                dropzone.classList.remove('drag-over');
            });

            dropzone.addEventListener('drop', function(e) {
                e.preventDefault();
                dropzone.classList.remove('drag-over');
                const files = e.dataTransfer.files;
                if (files && files.length > 0) {
                    aplicarArquivoNoInput(files[0]);
                }
            });
        }

        // Fecha ao clicar fora
        modalUpload.addEventListener('click', function(e) {
            if (e.target === modalUpload) fecharModalUpload();
        });

        // Fecha quando o input original recebe um arquivo (via clique em "Procurar")
        document.querySelectorAll('.file-upload-container input[type="file"]').forEach(input => {
            input.addEventListener('change', function() {
                if (this.files && this.files.length > 0) {
                    fecharModalUpload();
                }
            });
        });
    }

    // ==========================================
    // 3. Lógica de Data (mantida)
    // ==========================================
    const dateContainers = document.querySelectorAll('.field-container:has(input[type="date"])');
    dateContainers.forEach(container => {
        const input = container.querySelector('input[type="date"]');
        container.addEventListener('click', function(event) {
            const rect = container.getBoundingClientRect();
            const clickX = event.clientX - rect.left;
            if (clickX > (rect.width - 40)) {
                if (input.showPicker) {
                    input.showPicker();
                }
            }
        });
    });
});