// Função global para dispensar o toast com animação de saída
function dismissToast(toast) {
    if (!toast) return;
    toast.classList.add('fade-out');
    setTimeout(() => toast.remove(), 400);
}

document.addEventListener("DOMContentLoaded", function() {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const MAX_TOASTS = 3;
    const AUTO_DISMISS_MS = 5000;

    // --- Limita a quantidade de toasts visíveis ---
    const toastsIniciais = container.querySelectorAll('.toast');
    if (toastsIniciais.length > MAX_TOASTS) {
        const excedente = toastsIniciais.length - MAX_TOASTS;
        for (let i = 0; i < excedente; i++) {
            toastsIniciais[i].remove();
        }
    }

    // --- Configura cada toast ---
    container.querySelectorAll('.toast').forEach(toast => {
        let timeoutId = null;
        let remaining = AUTO_DISMISS_MS;
        let startTime = null;

        function iniciarTimer() {
            startTime = Date.now();
            timeoutId = setTimeout(() => {
                dismissToast(toast);
            }, remaining);
        }

        function pausarTimer() {
            if (timeoutId) {
                clearTimeout(timeoutId);
                timeoutId = null;
                const elapsed = Date.now() - startTime;
                remaining = Math.max(0, remaining - elapsed);
            }
        }

        function retomarTimer() {
            if (remaining > 0) {
                iniciarTimer();
            } else {
                dismissToast(toast);
            }
        }

        // Pausa ao passar o mouse, retoma ao sair
        toast.addEventListener('mouseenter', pausarTimer);
        toast.addEventListener('mouseleave', retomarTimer);

        // Inicia o timer
        iniciarTimer();
    });
});