from django.conf import settings


def api_config(request):
    """Disponibiliza API_BASE_URL nos templates (equivalente ao config do Flask)."""
    base = getattr(settings, "API_BASE_URL", "http://localhost")
    # Em DEBUG com localhost sem porta, usa a origem da requisição (porta correta)
    if settings.DEBUG and base.rstrip("/").endswith("localhost"):
        base = request.build_absolute_uri("/").rstrip("/")
    return {"api_base_url": base}


def campanhas_ativas(request):
    """Disponibiliza campanhas ativas para o select do modal de crédito."""
    from app.models import Campanha
    return {"campanhas_ativas": Campanha.objects.filter(ativa=True).order_by("nome")}
