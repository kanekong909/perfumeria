from django.http import HttpResponseForbidden
from functools import wraps

def rol_requerido(roles=[]):
    """
    Decorador para restringir visitas segun el rol del usuario.
    roles = lista de roles permitidos, ej: ['admin', 'vendedor']
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return HttpResponseForbidden("No autenticado")
            if request.user.rol not in roles:
                return HttpResponseForbidden("No autorizado")
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


            