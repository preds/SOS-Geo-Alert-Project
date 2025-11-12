from django import template

register = template.Library()

@register.filter
def split(value, delimiter=" "):
    """Découpe une chaîne en liste selon un délimiteur."""
    return value.split(delimiter)
