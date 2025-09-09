from django.shortcuts import render, redirect, get_object_or_404
from .models import Producto, ImagenProducto, Categoria
from .forms import ProductoForm
from django.forms import modelformset_factory
from django.core.paginator import Paginator
from django.db.models import Q, Max, Min
from django.http import HttpResponse
import json
# Exportar excel
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image as XLImage
import os
from django.conf import settings
from django.db import transaction
from django.db.models import Min, Max

categoria_colores = {
    "Floral": "#f4c2c2",
    "Frutal": "#e94b4b",
    "Cítrica": "#a1e887",
    "Oriental": "#f5d451",
    "Amaderada": "#8b5a2b",
    "Acuatica": "#20d6d0",
    "Aromatica": "#40b55b",
    "Chipre": "#0F4645",
    "Gourmand": "#AA1CAC",
    "Cuero": "#5c4033",
}

# Listar productos
def lista_productos(request):
    productos = Producto.objects.all()

    # 🔍 Buscador global
    search = request.GET.get("search")
    if search:
        productos = productos.filter(
            Q(nombre__icontains=search) |
            Q(sku__icontains=search) |
            Q(categorias__nombre__icontains=search) |
            Q(compania__icontains=search)
        ).distinct()

    # 📌 Filtros
    categoria = request.GET.get('categoria')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    stock_disponible = request.GET.get('stock_disponible')
    orden = request.GET.get('orden')
    
    if min_price and max_price:
        try:
            min_price = int(min_price)
            max_price = int(max_price)
            productos = productos.filter(precio__gte=min_price, precio__lte=max_price)
        except ValueError:
            pass

    if categoria:
        productos = productos.filter(categorias__nombre=categoria)

    if stock_disponible == 'si':
        productos = productos.filter(stock__gt=0)

    if orden == "precio_asc":
        productos = productos.order_by("precio")
    elif orden == "precio_desc":
        productos = productos.order_by("-precio")
    elif orden == "nombre":
        productos = productos.order_by("nombre")

    # 📌 Categorías
    categorias = Categoria.objects.all()

    # 📌 Marcas
    marcas = (
        Producto.objects.values_list("compania", flat=True)
        .exclude(compania__isnull=True)
        .exclude(compania__exact="")
        .distinct()
    )

    # 📌 Rango de precios global
    rango_precios = Producto.objects.aggregate(
        precio_min=Min("precio"),
        precio_max=Max("precio")
    )

    # 📌 Paginación
    paginator = Paginator(productos, 5)
    page_number = request.GET.get("page")
    productos_page = paginator.get_page(page_number)

    # 📌 Mantener parámetros de query excepto "page"
    querydict = request.GET.copy()
    if "page" in querydict:
        querydict.pop("page")

    context = {
        "productos": productos_page,
        "categoria_colores": categoria_colores,
        "categorias": categorias,
        "precio_min": rango_precios["precio_min"] or 0,
        "precio_max": rango_precios["precio_max"] or 0,
        "marcas": marcas,
        "query_params": querydict.urlencode(),
    }

    # 📌 Si es AJAX devolvemos solo la tabla (partial)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return render(request, "catalogo/partials/_tabla_productos.html", context)

    # 📌 Render completo
    return render(request, "catalogo/lista_productos.html", context)

# Crear producto
def crear_producto(request):
    if request.method == "POST":
        form = ProductoForm(request.POST, request.FILES)
        formset = ImagenFormSet(request.POST, request.FILES, queryset=ImagenProducto.objects.none())

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                producto = form.save()

                galeria = formset.save(commit=False)
                for g in galeria:
                    g.producto = producto
                    g.save()

            return redirect("lista_productos")
    else:
        form = ProductoForm()
        formset = ImagenFormSet(queryset=ImagenProducto.objects.none())

    # Compañias
    companias = Producto.objects.values_list('compania', flat=True).distinct()

    return render(request, "catalogo/form_producto.html", {
        "form": form,
        "formset": formset,
        "accion": "Crear",
        "companias": companias
    })

# Editar producto
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    form = ProductoForm(request.POST or None, request.FILES or None, instance=producto)
    formset = ImagenFormSet(
        request.POST or None,
        request.FILES or None,
        queryset=ImagenProducto.objects.filter(producto=producto)
    )

    if request.method == "POST":
        if form.is_valid() and formset.is_valid():
            # Guarda el producto directamente (incluye categorías)
            producto = form.save()  

            # Galería de imágenes
            galeria = formset.save(commit=False)
            for g in galeria:
                g.producto = producto
                g.save()

            # Eliminar imágenes marcadas
            for obj in formset.deleted_objects:
                obj.delete()

            return redirect("lista_productos")


    return render(request, "catalogo/form_producto.html", {
        "form": form,
        "formset": formset,
        "accion": "Editar",
    })

# Eliminar producto
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        return redirect('lista_productos')
    return render(request, 'catalogo/confirmar_eliminar.html', {'producto': producto})

# Vista previa
def producto_vista_previa(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    # Relacionados: producto que compartan al menos una categoria
    relacionados = Producto.objects.filter(
        categorias__in=producto.categorias.all()
    ).exclude(pk=producto.pk).distinct()[:4] # Maximo 4 sugerencias

    return render(request, 'catalogo/producto_preview.html', {
        'producto': producto,
        'relacionados': relacionados
    })

# Exportar datos
def exportar_productos_excel(request):
    qs = Producto.objects.all()

    # Filtros por rango de precio
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    if min_price:
        qs = qs.filter(precio__gte=min_price)
    if max_price:
        qs = qs.filter(precio__lte=max_price)

    # Filtro de búsqueda
    search = request.GET.get("search")
    if search:
        qs = qs.filter(
            Q(nombre__icontains=search) |
            Q(sku__icontains=search) |
            Q(compania__icontains=search) |
            Q(categorias__nombre__icontains=search)
        ).distinct()

    qs = qs.prefetch_related("categorias")

    # Crear Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Productos"

    # ✅ Insertar logo dinámico
    logo_path = os.path.join(settings.BASE_DIR, "static/base/icons/camping.png")
    if os.path.exists(logo_path):
        img = XLImage(logo_path)
        img.width = 120  # Ajusta tamaño
        img.height = 60
        ws.add_image(img, "A1")  # Insertar en celda A1
        start_row = 6  # Mover tabla hacia abajo
    else:
        start_row = 2  # Si no hay logo, empieza normal

    # Estilos generales
    bold_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
    center_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    )

    # Encabezados
    columnas = ["SKU", "Nombre", "Precio", "Stock", "Categorías", "Compañía", "Creado", "Actualizado"]
    ws.append([""] * len(columnas))  # Relleno si hace falta
    for col_num, col_name in enumerate(columnas, 1):
        cell = ws.cell(row=start_row, column=col_num, value=col_name)
        cell.font = bold_font
        cell.fill = header_fill
        cell.alignment = center_alignment
        cell.border = thin_border

    # Filas
    for idx, p in enumerate(qs, start=start_row + 1):
        cats = ", ".join(c.nombre for c in p.categorias.all())
        row = [
            p.sku, p.nombre, float(p.precio), p.stock, cats,
            p.compania or "-",
            p.created.strftime("%d/%m/%Y %H:%M"),
            p.updated.strftime("%d/%m/%Y %H:%M"),
        ]
        for col_num, value in enumerate(row, 1):
            cell = ws.cell(row=idx, column=col_num, value=value)
            cell.alignment = center_alignment
            cell.border = thin_border

    # Ajustar ancho de columnas automáticamente
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        adjusted_width = max_length + 2
        ws.column_dimensions[column].width = adjusted_width

    # Respuesta HTTP
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="productos.xlsx"'
    wb.save(response)
    return response

# ✅ Aquí fuera de la clase definimos el formset
ImagenFormSet = modelformset_factory(
    ImagenProducto,
    fields=("imagen",),
    extra=3,  # número de inputs vacíos que aparecerán
    can_delete=True  # permite eliminar imágenes existentes
)