from django.contrib import admin
from .models import Estabelecimento, Cliente, Campanha, Transacao

# Register your models here.
admin.site.register(Estabelecimento)
admin.site.register(Cliente)
admin.site.register(Campanha)


class TransacaoAdmin(admin.ModelAdmin):
    list_display = ["cliente", "campanha", "moedas_creditadas", "signature", "criada_em"]
    list_filter = ["campanha", "criada_em"]
    search_fields = ["cliente__nome", "signature"]
    ordering = ["-criada_em"]

admin.site.register(Transacao, TransacaoAdmin)

