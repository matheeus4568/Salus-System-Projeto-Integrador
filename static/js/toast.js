document.addEventListener("DOMContentLoaded", function() {
            const toasts = document.querySelectorAll('.toast');
            toasts.forEach(toast => {
                // Fecha automaticamente após 5 segundos
                setTimeout(() => {
                    toast.classList.add('fade-out');
                    // Remove do DOM após a animação
                    setTimeout(() => toast.remove(), 300);
                }, 5000);
            });
        });