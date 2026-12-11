from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from django.views.generic import RedirectView
from aniversarios.views import cadastrar


urlpatterns = [
    path('admin/', admin.site.urls),
    path("contas/login/", auth_views.LoginView.as_view(),
         name="login"),
    path("contas/logout/", auth_views.LogoutView.as_view(),
         name="logout"),
    path("contas/cadastro/", cadastrar,
         name="cadastro"),
    path('aniversarios/', include('aniversarios.urls')),
    # Quem abrir só o endereço do site (/) vai direto para a lista
    path('', RedirectView.as_view(pattern_name="lista_aniversarios")),
]
