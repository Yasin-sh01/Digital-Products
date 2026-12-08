
from django import template

register = template.Library()


@register.filter
def price_format(value):
    if value is None or value == "":
        return "۰"

    try:
        return f"{int(value):,}"
    except (ValueError, TypeError):
        return value
