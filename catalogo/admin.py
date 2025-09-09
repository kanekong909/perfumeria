from django.contrib import admin
from .models import Producto, Categoria

# Register your models here.
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('sku', 'nombre', 'precio', 'stock')  # 👈 quité categoria, no es un campo directo
    search_fields = ('sku', 'nombre')
    filter_horizontal = ('categorias',)  # 👈 así se muestran bien en admin

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')

