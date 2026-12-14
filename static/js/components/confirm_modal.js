// Função para abrir o modal
function abrirModal({
    url,
    titulo,
    mensagem,
    submensagem = '',
    ilustracao = '',
    acao = 'Confirmar',
    tipo = 'danger',  // 'danger', 'neutral', 'warning', etc.
}) {
    const modal = document.getElementById('modal-confirmacao');
    document.getElementById('modal-titulo').textContent = titulo;
    document.getElementById('modal-mensagem').textContent = mensagem;

    // --- Submensagem (com ícone condicional) ---
    const subContainer = document.getElementById('modal-submensagem-container');
    const subTexto = document.getElementById('modal-submensagem');
    
    if (submensagem && submensagem.trim() !== '') {
        subTexto.textContent = submensagem;
        subContainer.style.display = 'flex';
    } else {
        subTexto.textContent = '';
        subContainer.style.display = 'none';
    }

    // --- Ilustração ---
    document.getElementById('modal-ilustracao').innerHTML = ilustracao ? `<img src="${ilustracao}" alt="">` : '';

    // --- Form e botão ---
    const form = document.getElementById('modal-form');
    form.action = url;

    const btnConfirmar = document.getElementById('modal-btn-confirmar');
    btnConfirmar.querySelector('p').textContent = acao;
    // Monta a classe dinamicamente: 'primary-' + tipo
    btnConfirmar.className = `button small primary-${tipo}`;

    modal.style.display = 'flex';
}

function fecharModal() {
    document.getElementById('modal-confirmacao').style.display = 'none';
}

// Fecha ao clicar fora
document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('modal-confirmacao');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) fecharModal();
        });
    }

    // Escuta o clique nos botões que disparam o modal
    document.querySelectorAll('[data-confirmar-modal]').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            abrirModal({
                url: this.dataset.url,
                titulo: this.dataset.titulo,
                mensagem: this.dataset.mensagem,
                submensagem: this.dataset.submensagem || '',
                ilustracao: this.dataset.ilustracao || '',
                acao: this.dataset.acao || 'Confirmar',
                tipo: this.dataset.tipo || 'danger',
            });
        });
    });
});