from django import forms
from django.utils import timezone

from .models import Aniversario


class AniversarioForm(forms.ModelForm):
    class Meta:
        model = Aniversario
        # "parabenizado" fica de fora: um aniversário novo sempre começa como pendente
        fields = ["nome", "data_nascimento", "relacao", "telefone", "observacoes"]
        widgets = {
            # format="%Y-%m-%d" faz o campo vir preenchido certinho na edição
            "data_nascimento": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "observacoes": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Ex.: gosta de chocolate, ideia de presente..."}
            ),
            "nome": forms.TextInput(attrs={"placeholder": "Nome da pessoa"}),
            "telefone": forms.TextInput(attrs={"placeholder": "19991234567", "inputmode": "tel"}),
        }

    def clean_data_nascimento(self):
        data = self.cleaned_data["data_nascimento"]
        if data > timezone.localdate():
            raise forms.ValidationError("A data de nascimento não pode estar no futuro.")
        return data

    def clean_telefone(self):
        """Guarda só os números. '(19) 99123-4567' vira '19991234567'."""
        telefone = "".join(c for c in self.cleaned_data["telefone"] if c.isdigit())
        if telefone and not 10 <= len(telefone) <= 13:
            raise forms.ValidationError("Digite o número com DDD, ex.: 19991234567.")
        return telefone
