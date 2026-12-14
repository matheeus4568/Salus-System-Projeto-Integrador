// ==========================================
// TOASTS - Funções globais
// ==========================================

function dismissToast(toast) {
    if (!toast) return;
    toast.classList.remove('fade-out');
    void toast.offsetWidth;
    toast.classList.add('fade-out');
    setTimeout(() => toast.remove(), 400);
}

function configurarToast(toast) {
    const AUTO_DISMISS_MS = 10000;
    let timeoutId = null;
    let remaining = AUTO_DISMISS_MS;
    let startTime = null;

    function iniciarTimer() {
        startTime = Date.now();
        timeoutId = setTimeout(() => dismissToast(toast), remaining);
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
        if (remaining > 0) iniciarTimer();
        else dismissToast(toast);
    }

    toast.addEventListener('mouseenter', pausarTimer);
    toast.addEventListener('mouseleave', retomarTimer);
    iniciarTimer();
}

function mostrarToast(mensagem, tipo = 'error') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const iconMap = {
        success: { icon: 'icon-big-check', color: 'var(--success)' },
        error:   { icon: 'icon-danger',    color: 'var(--error)' },
        warning: { icon: 'icon-danger',    color: 'var(--warning)' },
        info:    { icon: 'icon-information', color: 'var(--info)' },
    };
    const { icon, color } = iconMap[tipo] || iconMap.info;

    const toast = document.createElement('div');
    toast.className = `toast toast-${tipo}`;
    toast.innerHTML = `
        <span class="toast-icon">
            <span class="${icon}" style="color: ${color};"></span>
        </span>
        <span class="toast-message">${mensagem}</span>
        <button class="toast-close" onclick="dismissToast(this.parentElement)">
            <span class="icon-big-x" style="color: var(--white);"></span>
        </button>
    `;

    container.appendChild(toast);

    const MAX_TOASTS = 3;
    while (container.children.length > MAX_TOASTS) {
        container.firstElementChild.remove();
    }

    configurarToast(toast);
}

// Inicializa os toasts existentes (Django messages)
document.addEventListener("DOMContentLoaded", function() {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const MAX_TOASTS = 3;
    const toastsIniciais = container.querySelectorAll('.toast');
    if (toastsIniciais.length > MAX_TOASTS) {
        const excedente = toastsIniciais.length - MAX_TOASTS;
        for (let i = 0; i < excedente; i++) {
            toastsIniciais[i].remove();
        }
    }

    container.querySelectorAll('.toast').forEach(toast => {
        configurarToast(toast);
    });
});