from django import template

register = template.Library()

BADGE_CLASSES = {
    "Floral": "badge-floral",
    "Frutal": "badge-frutal",
    "Cítrica": "badge-citrica",
    "Oriental": "badge-oriental",
    "Amaderada": "badge-amaderada",
    "Acuática": "badge-acuatica",
    "Aromática": "badge-aromatica",
    "Chipre": "badge-chipre",
    "Gourmand": "badge-gourmand",
    "Cuero": "badge-cuero",
}

@register.filter
def badge_class(nombre_categoria):
    return BADGE_CLASSES.get(nombre_categoria, "badge-secondary")  # default
