from django.urls import path

from . import views, views_diversao

urlpatterns = [
    # CRUD (o que o enunciado pede)
    path("", views.lista_aniversarios, name="lista_aniversarios"),
    path("novo/", views.criar_aniversario, name="criar_aniversario"),
    path("<int:pk>/", views.detalhe_aniversario, name="detalhe_aniversario"),
    path("<int:pk>/editar/", views.editar_aniversario, name="editar_aniversario"),
    path("<int:pk>/alternar/", views.alternar_aniversario, name="alternar_aniversario"),
    path("<int:pk>/excluir/", views.excluir_aniversario, name="excluir_aniversario"),

    # Extras
    path("calendario/", views_diversao.calendario_mes, name="calendario_mes"),
    path("duelo/", views_diversao.duelo, name="duelo"),
    path("compatibilidade/", views_diversao.compatibilidade, name="compatibilidade"),
    path("galera/", views_diversao.galera, name="galera"),
    path("<int:pk>/cartao/", views_diversao.cartao, name="cartao"),
    path("<int:pk>/bolo/", views_diversao.bolo, name="bolo"),
    path("jogos/", views_diversao.jogos, name="jogos"),
]
