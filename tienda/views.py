from django.shortcuts import render, get_object_or_404, redirect
from catalogo.models import Producto, Categoria
from django.utils.text import slugify
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from decimal import Decimal
from ventas.models import Venta, VentaDetalle
from django.contrib import messages
from django.db import transaction

# Create your views here.
def tienda_view(request):
    productos = Producto.objects.all()
    categorias = Categoria.objects.all()
    marcas = Producto.objects.values_list('compania', flat=True).distinct()

     # productos por genero
    productos_hombre = Producto.objects.filter(genero__iexact="Hombre")[:1]  # solo uno para mostrar
    productos_mujer = Producto.objects.filter(genero__iexact="Mujer")[:1]
    productos_unisex = Producto.objects.filter(genero__iexact="Unisex")[:1]

    return render(request, 'tienda/index.html', {
        'productos': productos,
        'categorias': categorias,
        'productos_hombre': productos_hombre,
        'productos_mujer': productos_mujer,
        'productos_unisex': productos_unisex,
        'marcas': marcas
    })

def productos_por_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, pk=categoria_id)
    # Opción correcta para ManyToMany:
    productos = Producto.objects.filter(categorias=categoria)

    return render(request, 'tienda/productos_por_categoria.html', {
        'categoria': categoria,
        'productos': productos
    })

def productos_por_genero(request, genero):
    productos = Producto.objects.filter(genero__iexact=genero)
    return render(request, 'tienda/productos_por_genero.html', {
        'productos': productos, 
        'genero': genero,
    })

def productos_por_marca(request, marca_slug):
    # Traemos todas las marcas únicas
    marcas = Producto.objects.values_list("compania", flat=True).distinct()

    # Buscar la marca real que coincide con el slug
    marca_real = next((m for m in marcas if slugify(m) == marca_slug), None)

    if marca_real:
        productos = Producto.objects.filter(compania=marca_real)
    else:
        productos = Producto.objects.none()

    return render(request, "tienda/productos_por_marca.html", {
        "marca": marca_real or marca_slug,
        "productos": productos,
    })

def build_carrito_context(request):
    carrito = request.session.get("carrito", {})
    productos = []
    total = Decimal("0")

    for pid, item in carrito.items():
        producto = Producto.objects.get(id=pid)
        subtotal = item["cantidad"] * producto.precio
        total += subtotal
        productos.append({
            "id": pid,
            "nombre": producto.nombre,
            "precio": producto.precio,  # 👈 ya no float
            "cantidad": item["cantidad"],
            "subtotal": subtotal,       # 👈 ya no float
            "imagen_url": producto.imagen_principal.url if producto.imagen_principal else "/static/img/no-image.png"
        })

    carrito_count = sum(p["cantidad"] for p in productos)

    return {
        "productos": productos,
        "total": total,
        "carrito_count": carrito_count,
    }

def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)

    carrito = request.session.get("carrito", {})
    if str(producto_id) in carrito:
        carrito[str(producto_id)]["cantidad"] += 1
    else:
        carrito[str(producto_id)] = {"cantidad": 1}

    request.session["carrito"] = carrito
    request.session.modified = True

    context = build_carrito_context(request)

    # Si es AJAX, devolvemos JSON con los dos fragmentos
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        html_fragment = render_to_string("tienda/partials/carrito_fragment.html", context, request=request)
        html_items = render_to_string("tienda/carrito_items.html", context, request=request)
        return JsonResponse({
            "html_fragment": html_fragment,
            "html_items": html_items,
            "carrito_count": context["carrito_count"]
        })

    return render(request, "tienda/carrito.html", context)

def ver_carrito(request):
    context = build_carrito_context(request)
    return render(request, "tienda/carrito.html", context)

def restar_del_carrito(request, producto_id):
    carrito = request.session.get("carrito", {})
    producto_id = str(producto_id)

    if producto_id in carrito:
        if carrito[producto_id]["cantidad"] > 1:
            carrito[producto_id]["cantidad"] -= 1
        else:
            del carrito[producto_id]
        request.session["carrito"] = carrito
        request.session.modified = True

    context = build_carrito_context(request)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        html_fragment = render_to_string("tienda/partials/carrito_fragment.html", context, request=request)
        html_items = render_to_string("tienda/carrito_items.html", context, request=request)
        return JsonResponse({
            "html_fragment": html_fragment,
            "html_items": html_items,
            "carrito_count": context["carrito_count"]
        })

    return render(request, "tienda/carrito.html", context)

def sumar_al_carrito(request, producto_id):
    carrito = request.session.get("carrito", {})
    producto_id = str(producto_id)

    if producto_id in carrito:
        carrito[producto_id]["cantidad"] += 1
        request.session["carrito"] = carrito
        request.session.modified = True

    context = build_carrito_context(request)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        html_fragment = render_to_string("tienda/partials/carrito_fragment.html", context, request=request)
        html_items = render_to_string("tienda/carrito_items.html", context, request=request)
        return JsonResponse({
            "html_fragment": html_fragment,
            "html_items": html_items,
            "carrito_count": context["carrito_count"]
        })

    return render(request, "tienda/carrito.html", context)

def carrito_fragment(request):
    context = build_carrito_context(request)
    return render(request, "tienda/partials/carrito_fragment.html", context)

def checkout(request):
    context = build_carrito_context(request)
    if request.method == "POST":
        carrito = context["productos"]
        total = context["total"]
        
        # Crear venta
        venta = Venta.objects.create(
            usuario=request.user if request.user.is_authenticated else None,
            total=total,
            estado="pendiente",
            metodo_pago=request.POST.get("metodo_pago"),
            medio_entrega=request.POST.get("medio_entrega")
        )
        
        # Crear detalles
        for item in carrito:
            VentaDetalle.objects.create(
                venta=venta,
                producto_id=item["id"],
                cantidad=item["cantidad"],
                precio_unitario=item["precio"],
                subtotal=item["subtotal"]
            )
        
        # Vaciar carrito
        request.session["carrito"] = {}
        request.session.modified = True
        
        return redirect("compra_exitosa", venta_id=venta.id)
    
    return render(request, "tienda/checkout.html", context)

def procesar_pago(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")
        direccion = request.POST.get("direccion")
        metodo_pago = request.POST.get("metodo_pago")
        carrito = request.session.get("carrito", {})

        # Construir contexto para calcular total
        context = build_carrito_context(request)
        total = context["total"]

        # Usar transacción atómica para evitar inconsistencias
        with transaction.atomic():
            # 1️⃣ Crear la venta
            venta = Venta.objects.create(
                cliente=nombre,
                usuario=request.user if request.user.is_authenticated else None,
                total=total,
                metodo_pago=metodo_pago,
                medio_entrega="domicilio",
            )

            # 2️⃣ Crear detalles de venta
            for pid, item in carrito.items():
                producto = Producto.objects.get(id=pid)
                subtotal = item["cantidad"] * producto.precio
                descuento = Decimal("0.00")  # ajusta si aplicas descuento
                impuestos = subtotal * Decimal("0.19")  # ejemplo 19% IVA

                VentaDetalle.objects.create(
                    venta=venta,           # FK correcta a ventas_venta
                    producto=producto,
                    cantidad=item["cantidad"],
                    precio_unitario=producto.precio,
                    descuento=descuento,
                    impuestos=impuestos,
                    subtotal=subtotal + impuestos - descuento
                )

            # 3️⃣ Limpiar carrito
            request.session["carrito"] = {}
            request.session.modified = True

        # 4️⃣ Mostrar página de éxito
        return render(request, "tienda/checkout_exito.html", {"venta": venta})

