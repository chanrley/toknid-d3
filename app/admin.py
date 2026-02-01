from django import forms
from django.contrib import admin
from .models import Estabelecimento, Cliente, Campanha, Transacao


class TransacaoAdminForm(forms.ModelForm):
    """Form que inclui criada_em editável (o modelo tem auto_now_add, que deixa o campo não editável)."""
    criada_em = forms.SplitDateTimeField(
        label=Transacao._meta.get_field("criada_em").verbose_name,
        required=True,
        widget=admin.widgets.AdminSplitDateTime(),
    )

    class Meta:
        model = Transacao
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk and "criada_em" not in self.data:
            from django.utils import timezone
            self.initial["criada_em"] = timezone.now()


class TransacaoAdmin(admin.ModelAdmin):
    form = TransacaoAdminForm
    list_display = ["cliente", "campanha", "valor_compra", "moedas_creditadas", "signature", "criada_em"]
    list_filter = ["campanha", "criada_em"]
    search_fields = ["cliente__nome", "signature"]
    ordering = ["-criada_em"]
    date_hierarchy = "criada_em"


admin.site.register(Estabelecimento)
admin.site.register(Cliente)
admin.site.register(Campanha)
admin.site.register(Transacao, TransacaoAdmin)

