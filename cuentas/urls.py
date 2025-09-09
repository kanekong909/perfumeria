from django.urls import path
from django.shortcuts import render
from .views import UsuarioLoginView, UsuarioLogoutView, registrar_usuario, listar_usuarios, editar_usuario, eliminar_usuario, AdminDashboardView
from django.contrib.auth.decorators import login_required
from .decorators import rol_requerido
from django.http import HttpResponse
from . import views

# Dashboards básicos por rol (ejemplo inicial)
@login_required
@rol_requerido('admin')
def dashboard_admin(request):
    return render(request, 'cuentas/admin_dashboard.html')

@login_required
@rol_requerido(['vendedor'])
def dashboard_vendedor(request):
    return render(request, 'cuentas/vendedor_dashboard.html')

@login_required
@rol_requerido(['supervisor'])
def dashboard_supervisor(request):
    return render(request, 'cuentas/supervisor_dashboard.html')


urlpatterns = [
    path('login/', UsuarioLoginView.as_view(), name='login'), # Login 
    path('admin/registrar-usuario/', registrar_usuario, name='registrar_usuario'), # Registro de usuarios por admin
    path('logout/', UsuarioLogoutView.as_view(), name='logout'),

    # Dashboards de ejemplo
    path('admin/dashboard/', AdminDashboardView.as_view(), name='admin_dashboard'),
    path('vendedor/dashboard/', login_required(dashboard_vendedor), name='dashboard_vendedor'),
    path('supervisor/dashboard/', login_required(dashboard_supervisor), name='dashboard_supervisor'),

    # Crear usuarios Admin
    path('admin/usuarios/', listar_usuarios, name='listar_usuarios'),
    path('admin/usuarios/<int:user_id>/editar/', editar_usuario, name='editar_usuario'),
    path('admin/usuarios/<int:user_id>/eliminar/', eliminar_usuario, name='eliminar_usuario'),

    # Categorias
    path("categorias/", views.lista_categorias, name="lista_categorias"),
    # path("categorias/<int:pk>/imagen/", views.editar_categoria_imagen, name="editar_categoria_imagen"),
]