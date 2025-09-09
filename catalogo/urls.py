from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('productos/', views.lista_productos, name='lista_productos'),   # 👈 corregido
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path('productos/editar/<int:pk>/', views.editar_producto, name='editar_producto'),
    path('productos/eliminar/<int:pk>/', views.eliminar_producto, name='eliminar_producto'),
    path('productos/<int:pk>/preview/', views.producto_vista_previa, name='producto_vista_previa'), 
    path('exportar/excel', views.exportar_productos_excel, name='exportar_productos_excel'),
]

