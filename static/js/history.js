function fecharModalHistorico() {
        document.getElementById('modal-historico').style.display = 'none';
    }

    document.addEventListener('DOMContentLoaded', function() {
        document.querySelectorAll('[data-historico-url]').forEach(btn => {
            btn.addEventListener('click', function() {
                const url = this.getAttribute('data-historico-url');
                const body = document.getElementById('modal-historico-body');
                const modal = document.getElementById('modal-historico');
                
                body.innerHTML = 'Carregando...';
                modal.style.display = 'flex';

                fetch(url)
                    .then(response => response.text())
                    .then(html => {
                        body.innerHTML = html;
                    })
                    .catch(() => {
                        body.innerHTML = 'Erro ao carregar histórico.';
                    });
            });
        });

        // Fecha ao clicar fora
        document.getElementById('modal-historico').addEventListener('click', function(e) {
            if (e.target.id === 'modal-historico') {
                fecharModalHistorico();
            }
        });
    });