document.addEventListener('DOMContentLoaded', function() {
    
    // --- Lógica de Upload de Arquivo ---
    const fileContainers = document.querySelectorAll('.file-upload-container');
    
    fileContainers.forEach(container => {
        const fileInput = container.querySelector('input[type="file"]');
        const btnUpload = container.querySelector('.btn-upload');
        const fileNameDisplay = container.querySelector('.file-name-display');

        if (fileInput && btnUpload && fileNameDisplay) {
            // Remove qualquer evento anterior para evitar duplicação
            const newBtnUpload = btnUpload.cloneNode(true);
            btnUpload.replaceWith(newBtnUpload);

            newBtnUpload.addEventListener('click', function(event) {
                event.preventDefault(); 
                fileInput.click(); // Abre o seletor de arquivos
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
                    alert(`Extensão inválida.\nEnvie apenas: ${validExtensions.join(', ')}`);
                    this.value = ''; // Limpa o input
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
                    alert(`Arquivo muito grande.\nMáximo permitido: 5MB.\nTamanho atual: ${(file.size / (1024*1024)).toFixed(2)}MB`);
                    this.value = ''; // Limpa o input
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
                
                if (btnText) {
                    btnText.textContent = "Arquivo selecionado";
                }
                
                if (iconElement) {
                    iconElement.classList.remove('icon-file');
                    iconElement.classList.add('icon-big-check');
                }
            });
        }
    });

    // --- Lógica de Data (mantida) ---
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