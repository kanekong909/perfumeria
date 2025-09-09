from django import template

register = template.Library()

@register.filter
def formato_cop(value):
    try:
        return "${:,.0f} COP".format(float(value))
    except (ValueError, TypeError):
        return value
