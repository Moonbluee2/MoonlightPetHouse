from django import template

register = template.Library()

@register.filter
def make_range(value, arg):
    """Genera un rango del tipo range(value, arg), manejando errores de conversión"""
    try:
        start = int(value)
        end = int(arg)
        return range(start, end)
    except (ValueError, TypeError):
        return range(0)