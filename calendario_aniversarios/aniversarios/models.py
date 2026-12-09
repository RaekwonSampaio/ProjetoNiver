import calendar
from datetime import date

from django.conf import settings
from django.db import models
from django.utils import timezone

from . import diversao


class Aniversario(models.Model):
    """
    Um aniversário guardado no calendário.

    Equivalências com o enunciado da Lista de Tarefas:
        titulo      -> nome
        descricao   -> observacoes
        prioridade  -> relacao (só aceita familia, amigo ou trabalho)
        concluida   -> parabenizado (começa como False)
        criada_em   -> criado_em (preenchido automaticamente)
    E campos a mais:
        data_nascimento -> o coração do calendário
        usuario         -> dono do aniversário (cada usuário só vê os seus)
        telefone        -> WhatsApp da pessoa, para mandar o cartão de parabéns
    """

    RELACAO_CHOICES = [
        ("familia", "Família"),
        ("amigo", "Amigo(a)"),
        ("trabalho", "Trabalho/Escola"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,  # se o usuário for apagado, os aniversários dele também são
        related_name="aniversarios",
        verbose_name="usuário",
    )
    nome = models.CharField("nome", max_length=120)
    data_nascimento = models.DateField("data de nascimento")
    observacoes = models.TextField("observações", blank=True)
    relacao = models.CharField(
        "relação", max_length=10, choices=RELACAO_CHOICES, default="amigo"
    )
    telefone = models.CharField(
        "WhatsApp (com DDD)", max_length=20, blank=True,
        help_text="Opcional. Só números, ex.: 19991234567",
    )
    parabenizado = models.BooleanField("já dei parabéns", default=False)
    criado_em = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        verbose_name = "aniversário"
        verbose_name_plural = "aniversários"
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.data_nascimento:%d/%m})"

    # ---------- Ajudantes do calendário ----------

    def _data_no_ano(self, ano):
        """Data do aniversário no ano informado.
        Quem nasceu em 29/02 comemora em 28/02 nos anos que não são bissextos."""
        dia = self.data_nascimento.day
        mes = self.data_nascimento.month
        if mes == 2 and dia == 29 and not calendar.isleap(ano):
            dia = 28
        return date(ano, mes, dia)

    @property
    def proximo_aniversario(self):
        hoje = timezone.localdate()
        data = self._data_no_ano(hoje.year)
        if data < hoje:
            data = self._data_no_ano(hoje.year + 1)
        return data

    @property
    def dias_para_aniversario(self):
        return (self.proximo_aniversario - timezone.localdate()).days

    @property
    def e_hoje(self):
        return self.dias_para_aniversario == 0

    @property
    def e_esta_semana(self):
        return 0 <= self.dias_para_aniversario <= 7

    @property
    def idade_que_vai_fazer(self):
        return self.proximo_aniversario.year - self.data_nascimento.year

    # ---------- Atalhos para a parte divertida (a lógica fica em diversao.py) ----------

    @property
    def signo(self):
        return diversao.signo_de(self.data_nascimento)

    @property
    def signo_chines(self):
        return diversao.signo_chines_de(self.data_nascimento)

    @property
    def iniciais(self):
        """'Maria Clara Souza' -> 'MS' (primeira letra do primeiro e do último nome)."""
        partes = self.nome.split()
        if len(partes) == 1:
            return partes[0][:2].upper()
        return (partes[0][0] + partes[-1][0]).upper()
