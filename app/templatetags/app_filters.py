from django import template

register = template.Library()


@register.filter
def startswith(value, arg):
    """Retorna True se value começa com arg (para uso em templates Django)."""
    if value is None:
        return False
    return str(value).startswith(arg)
