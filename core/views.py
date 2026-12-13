def _rotular_historico(historico):
    resultado = []
    for entry in historico.order_by('-history_date'):
        if entry.history_type == '+':
            rotulo = "Criação"
        elif entry.history_type == '-':
            rotulo = "Exclusão"
        elif entry.history_change_reason:
            rotulo = entry.history_change_reason  # "Exclusão" ou "Restauração"
        else:
            rotulo = "Edição"
        resultado.append((entry, rotulo))
    return resultado