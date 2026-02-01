from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Estabelecimento(models.Model):
    """Parceiro/comércio que credita moedas aos clientes."""
    nome = models.CharField(max_length=200)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Estabelecimento"
        verbose_name_plural = "Estabelecimentos"

    def __str__(self):
        return self.nome


class Cliente(models.Model):
    """Cliente cadastrado com carteira Phantom e dados de contato."""
    nome = models.CharField(max_length=255)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(max_length=254, blank=True)
    carteira_phantom = models.CharField(max_length=48, unique=True)
    canal_principal = models.CharField(max_length=50, blank=True)
    vip = models.BooleanField(default=False)
    id_tokn = models.CharField(max_length=30, unique=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.nome


class Campanha(models.Model):
    """Campanha de fidelidade (ex: Outubro em Dobro, Cashback)."""
    nome = models.CharField(max_length=100)
    ativa = models.BooleanField(default=True)
    regra = models.TextField(blank=True, help_text="Regra para cálculo de moedas (futuro)")
    data_inicio = models.DateField(null=True, blank=True)
    data_fim = models.DateField(null=True, blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Campanha"
        verbose_name_plural = "Campanhas"

    def __str__(self):
        return self.nome


class Transacao(models.Model):
    """Registro de crédito de moedas a um cliente."""
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="transacoes"
    )
    campanha = models.ForeignKey(
        Campanha,
        on_delete=models.PROTECT,
        related_name="transacoes"
    )
    valor_compra = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    moedas_creditadas = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        validators=[MinValueValidator(0)]
    )
    signature = models.CharField(max_length=100, blank=True)
    criada_em = models.DateTimeField(default=timezone.now)
    estabelecimento = models.ForeignKey(
        Estabelecimento,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="transacoes"
    )

    class Meta:
        verbose_name = "Transação"
        verbose_name_plural = "Transações"
        indexes = [
            models.Index(fields=["cliente"]),
            models.Index(fields=["campanha"]),
            models.Index(fields=["criada_em"]),
            models.Index(fields=["signature"]),
        ]

    def __str__(self):
        return f"{self.cliente} - {self.moedas_creditadas} moedas ({self.criada_em:%d/%m/%Y %H:%M})"
