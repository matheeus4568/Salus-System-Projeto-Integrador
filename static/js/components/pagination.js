document.addEventListener('DOMContentLoaded', function() {
    // Restaura a posição do scroll ao carregar a página
    const scrollPos = sessionStorage.getItem('scrollPosPaginator');
    if (scrollPos) {
        window.scrollTo(0, parseInt(scrollPos));
        sessionStorage.removeItem('scrollPosPaginator'); 
    }

    // Salva a posição do scroll ao clicar em qualquer link de paginação
    const paginationLinks = document.querySelectorAll('.pagination-list a');
    paginationLinks.forEach(link => {
        link.addEventListener('click', function() {
            sessionStorage.setItem('scrollPosPaginator', window.scrollY);
        });
    });
});