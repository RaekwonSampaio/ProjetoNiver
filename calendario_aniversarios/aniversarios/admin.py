from django.contrib import admin

from .models import Aniversario


@admin.register(Aniversario)
class AniversarioAdmin(admin.ModelAdmin):
    # Colunas da listagem: nome, relação, status e data de criação
    list_display = ("nome", "data_nascimento", "relacao", "parabenizado", "criado_em", "usuario")
    # Filtros laterais
    list_filter = ("relacao", "parabenizado", "usuario")
    # Busca pelo nome
    search_fields = ("nome",)
    # 20 por página
    list_per_page = 20
    # criado_em é preenchido sozinho, então fica somente leitura
    readonly_fields = ("criado_em",)
    # Formulário de edição em duas seções
    fieldsets = (
        ("Informações do aniversário", {
            "fields": ("usuario", "nome", "data_nascimento", "telefone", "observacoes", "relacao"),
        }),
        ("Status", {
            "fields": ("parabenizado", "criado_em"),
        }),
    )
