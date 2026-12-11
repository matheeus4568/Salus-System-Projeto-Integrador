from django.contrib import messages

class SuccessMessageMixin:
    """
    Adiciona uma mensagem de sucesso automaticamente após a validação do formulário.
    Basta definir `success_message` na view, com um placeholder {object} opcional.
    Exemplo: success_message = "Paciente '{object}' criado com sucesso!"
    """
    success_message = ""

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.success_message:
            # Substitui {object} pelo __str__ do objeto criado/editado
            message = self.success_message.format(object=self.object)
            messages.success(self.request, message)
        return response

class IndicadorMixin:
    """
    Adiciona indicadores visuais de obrigatório/opcional nos labels.
    Modo: 'required' (mostra *), 'optional' (mostra opcional), 'none' (nada).
    """
    indicador_modo = 'required'  # padrão global

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        modo = getattr(self, 'indicador_modo', 'required')

        if modo == 'none':
            return

        for field_name, field in self.fields.items():
            
            if field.required:
                if modo == 'required':
                    field.label = f'{field.label} <span class="required-asterisk">*</span>'
            else:
                if field_name == 'data_marcada':
                    continue
            
                if modo == 'optional':
                    field.label = f'{field.label} <span class="optional-tag">(opcional)</span>'