from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from .decorators import rol_requerido
from django.http import HttpResponseForbidden
from .forms import UsuarioForm, LoginForm, UsuarioChangeForm
from django.contrib import messages
from django.db.models import Sum, Count
from catalogo.models import Producto, Categoria
from django.views import View
# from ventas.models import Pedido
from .forms import CategoriaImagenForm
# Create your views here.

Usuario = get_user_model()

# Vista de login
class UsuarioLoginView(LoginView):
    template_name = 'cuentas/login.html' # 👈 Mi template
    authentication_form = LoginForm  # 👈 le decimos qué formulario usar

    def get_success_url(self):
        # Redirigir segun rol
        rol = getattr(self.request.user, 'rol', None)

        if rol == 'admin':
            return reverse_lazy('admin_dashboard')
        elif rol == 'vendedor':
            return reverse_lazy('dashboard_vendedor')
        elif rol == 'supervisor':  
            return reverse_lazy('dashboard_supervisor')
        elif rol == 'cliente':
            return reverse_lazy('tienda_index') # Cliente
        
        # fallback
        return reverse_lazy('dashboard_admin')

# --------------------
# ADMIN
# --------------------
@method_decorator(login_required, name='dispatch')
class AdminDashboardView(View):
    def get(self, request):
        productos_stock_bajo = Producto.objects.filter(stock__lte=5)

        context = {
            "total_productos": Producto.objects.count(),
            "stock_bajo": productos_stock_bajo.count(),   # ✅ ahora sí coincide
            "productos_stock_bajo": productos_stock_bajo,
            "total_usuarios": Usuario.objects.count(),
            "ultimos_productos": Producto.objects.order_by("-created")[:5],
            "categorias": Categoria.objects.all(),  # 👈 añadimos las categorías
        }
        return render(request, "cuentas/admin_dashboard.html", context)


# ----------------
# VENDEDOR
# ----------------
# @method_decorator(login_required, name='dispatch')
# class VendedorDashboardView(View):
#     def get(self, request):
#         # Vendedor solo ve lo suyo
#         pedidos = Pedido.objects.filter(vendedor=request.user)
#         context = {
#             "mis_ventas": pedidos.aggregate(Sum("monto_total"))["monto_total_sum"] or 0,
#             "productos_disponibles": Producto.objects.filter(activo=True).count(),
#             "ultimos_productos": Producto.objects.order_by("-created")[:5],
#         }
#         return render(render, "cuentas/vendedor_dashboard.html", context)

# Usuarios
@login_required
def registrar_usuario(request):
    print("Método:", request.method)  # 👈 debug
    if request.user.rol != 'admin':
        return HttpResponseForbidden("No tienes permiso para registrar usuarios")

    if request.method == "POST":
        form = UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario registrado exitosamente 🎉")
            return redirect('registrar_usuario')  # 👈 redirect para que sí salga el modal
        else:
            messages.error(request, "Corrige los errores en el formulario ⚠️")
    else:
        form = UsuarioForm()

    return render(request, 'cuentas/registrar_usuario.html', {'form': form})

@login_required
def listar_usuarios(request):
    if request.user.rol != 'admin':
        return HttpResponseForbidden("No tienes permiso para ver la lista de usuarios")

    usuarios = Usuario.objects.all()
    return render(request, 'cuentas/listar_usuarios.html', {'usuarios': usuarios})

@login_required
def editar_usuario(request, user_id):
    if request.user.rol != 'admin':
        return HttpResponseForbidden("No tienes permiso para editar usuarios")

    usuario = get_object_or_404(Usuario, id=user_id)
    if request.method == "POST":
        form = UsuarioChangeForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            return redirect('listar_usuarios')
    else:
        form = UsuarioForm(instance=usuario)

    return render(request, 'cuentas/editar_usuario.html', {'form': form, 'usuario': usuario})

@login_required
def eliminar_usuario(request, user_id):
    if request.user.rol != 'admin':
        return HttpResponseForbidden("No tienes permiso para eliminar usuarios")

    if request.method == "POST":
        usuario = get_object_or_404(Usuario, id=user_id)
        usuario.delete()
        messages.success(request, "✅ Usuario eliminado correctamente")
    else:
        messages.error(request, "⚠️ Acción inválida")

    return redirect('listar_usuarios')

# Categorias
@login_required
def lista_categorias(request):
    categorias = Categoria.objects.all()

    if request.method == "POST":
        pk = request.POST.get("categoria_id")
        categoria = Categoria.objects.get(pk=pk)
        form = CategoriaImagenForm(request.POST, request.FILES, instance=categoria)
        if form.is_valid():
            form.save()
            return redirect("lista_categorias")

    forms_dict = {cat.id: CategoriaImagenForm(instance=cat) for cat in categorias}

    return render(request, "cuentas/lista_categorias.html", {
        "categorias": categorias,
        "forms_dict": forms_dict
    })


# Vista de logout
class UsuarioLogoutView(LogoutView):
    next_page = reverse_lazy('login')  
