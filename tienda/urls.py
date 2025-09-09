from django.urls import path
from .views import tienda_view, productos_por_categoria, productos_por_genero, productos_por_marca, agregar_al_carrito, ver_carrito, restar_del_carrito, sumar_al_carrito, carrito_fragment, checkout, procesar_pago

urlpatterns = [
    path('', tienda_view, name='tienda_index'),
    path("categoria/<int:categoria_id>/", productos_por_categoria, name="productos_por_categoria"),
    path("genero/<str:genero>/", productos_por_genero, name="productos_por_genero"),
    path("marca/<slug:marca_slug>/", productos_por_marca, name="productos_por_marca"),
    path('agregar/<int:producto_id>/', agregar_al_carrito, name='agregar_carrito'),
    path('carrito/', ver_carrito, name='ver_carrito'),
    path('carrito/restar/<int:producto_id>/', restar_del_carrito, name='restar_del_carrito'),
    path('carrito/sumar/<int:producto_id>/', sumar_al_carrito, name='sumar_al_carrito'),

     # 👇 nuevo endpoint solo para AJAX
    path("carrito/fragment/", carrito_fragment, name="carrito_fragment"),
    
    # Pago
    path('checkout/', checkout, name='checkout'),
    path('procesar_pago', procesar_pago, name='procesar_pago')
]