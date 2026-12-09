from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from aniversarios.views import cadastro

urlpatterns = [
    path("admin/", admin.site.urls),
    # Login, logout e troca de senha prontos do Django:
    # /contas/login/ (name="login") e /contas/logout/ (name="logout")
    path("contas/", include("django.contrib.auth.urls")),
    path("contas/cadastro/", cadastro, name="cadastro"),
    path("aniversarios/", include("aniversarios.urls")),
    # Quem acessar a raiz do site vai direto para a lista
    path("", RedirectView.as_view(pattern_name="lista_aniversarios", permanent=False)),
]
