from django import template

register = template.Library()

@register.filter
def booleano_si_no(value):
    if value is True:
        return 'Sí'
    elif value is False:
        return 'No'
    return '-'