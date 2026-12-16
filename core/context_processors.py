# core/context_processors.py
def navbar_links(request):
    from users.permissoes import eh_admin, eh_gestor

    # Admin vai para a lista de secretarias; gestor e funcionário, para a própria
    if eh_admin(request.user):
        secretaria = {"label": "Secretarias", "url_name": "RequisicoesPacientes:secretarias"}
        from users.permissoes import eh_admin
        is_adm = True
    else:
        secretaria = {"label": "Secretaria", "url_name": "RequisicoesPacientes:minhaSecretaria"}
        is_adm = False
        
    if eh_gestor(request.user):
        is_ges = True
    else:
        is_ges = False


    if eh_admin(request.user):
        return {
            "navbar_links": [
                {**secretaria, "icon": "icon-secretary", "active_icon": "icon-secretary-solid"},
                {"label": "Perfil", "url_name": "users:perfil", "icon": "icon-profile", "active_icon": "icon-profile-solid"},
            ], "is_adm": is_adm
        }
    else:
        return {
            "navbar_links": [
                {"label": "Painel", "url_name": "RequisicoesPacientes:home", "icon": "icon-monitor", "active_icon": "icon-monitor-solid"},
                {"label": "Requisições",  "url_name": "RequisicoesPacientes:requisicoes", "icon": "icon-folders", "active_icon": "icon-folders-solid"},
                {"label": "Pacientes",   "url_name": "RequisicoesPacientes:pacientes", "icon": "icon-people", "active_icon": "icon-people-solid"},
                {**secretaria, "icon": "icon-secretary", "active_icon": "icon-secretary-solid"},
                {"label": "Perfil", "url_name": "users:perfil", "icon": "icon-profile", "active_icon": "icon-profile-solid"},
            ], "is_adm": is_adm, "is_ges": is_ges
        }

def breadcrumbs(request):
    if request.path == '/' or request.path.startswith('/admin/'):
        return {'breadcrumbs': []}

    caminho = request.path.strip('/').split('/')
    
    breadcrumbs = []
    url_acumulada = ''

    for parte in caminho:
        url_acumulada += f'/{parte}'
        
        titulo = parte.replace('-', ' ').replace('_', ' ').title()
        
        is_id = parte.isdigit()
        if is_id:
            titulo = f"Detalhes"
            

        breadcrumbs.append({
            'title': titulo,
            'url': url_acumulada 
        })
        
    if breadcrumbs:
        breadcrumbs[-1]['url'] = None

    return {'breadcrumbs': breadcrumbs}
