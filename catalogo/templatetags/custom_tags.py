from django import template
register = template.Library()

@register.filter
def get_item(dictionary, key): 
    return dictionary.get(key, '#6c757d')  # color por defecto

@register.simple_tag
def querystring_without_page(request):
    querydict = request.GET.copy()
    if 'page' in querydict:
        querydict.pop('page')
    return querydict.urlencode()