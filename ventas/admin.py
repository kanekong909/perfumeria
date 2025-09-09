from django.contrib import admin
from .models import Venta, VentaDetalle

# Register your models here.

# Inline: permite mostrar los detalles de la venta dentro de la venta en el admin
class VentaDetalleInline(admin.TabularInline):
    model = VentaDetalle
    extra = 1 # cantidad de filas extra vacias que se mostraran para agregar
    autocomplete_fields = ['producto'] # si usas productos de catalogo

@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'usuario', 'fecha', 'estado', 'metodo_pago', 'total')
    search_fields = ('cliente', 'usuario_username')
    list_filter = ('estado', 'metodo_pago', 'medio_entrega', 'fecha')
    date_hierarchy = 'fecha'
    inlines = [VentaDetalleInline]

@admin.register(VentaDetalle)
class VentaDetalleAdmin(admin.ModelAdmin):
    list_display = ('venta', 'producto', 'cantidad', 'precio_unitario', 'subtotal')
    list_filter = ('venta', 'producto')  # ✅ en tupla/lista


    