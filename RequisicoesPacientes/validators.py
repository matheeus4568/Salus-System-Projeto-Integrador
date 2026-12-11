# validators.py
from django.core.exceptions import ValidationError
import os

from django.forms import forms

def validate_file_size(value):
    """Limita o arquivo a 5MB."""
    limit = 5 * 1024 * 1024
    if value.size > limit:
        raise ValidationError(f'O arquivo não pode ter mais de 5MB. Tamanho atual: {value.size / (1024*1024):.2f}MB.')

def validate_file_extension(value):
    """Permite apenas PDF, JPG e PNG."""
    ext = os.path.splitext(value.name)[1].lower()
    valid_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
    if ext not in valid_extensions:
        raise ValidationError(f'Extensão não permitida. Envie apenas: {", ".join(valid_extensions)}.')
    
def validate_data_não_futura(value):
        from django.utils import timezone
        if value > timezone.localdate():
            raise forms.ValidationError("A data não pode ser no futuro.")

def validate_data_não_passada(value):
        from django.utils import timezone
        if value < timezone.localdate():
            raise forms.ValidationError("A data não pode ser no passado.")