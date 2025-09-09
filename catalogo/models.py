from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.timezone import now
from datetime import timedelta

# Create your models here.
class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    # descripcion = models.TextField(blank=True, null=True)
    imagen = models.ImageField(upload_to='categorias/', blank=True, null=True)

    def __str__(self):
        return self.nombre
    
    class Meta:
        db_table = 'categorias'  # usar la tabla existente
        managed = True  # 👈 si no quieres que Django intente crear/borrar esa tabla
    
from django.db import models
from django.utils.timezone import now
from datetime import timedelta

class Producto(models.Model):
    GENERO_CHOICES = [
        ('Hombre', 'Hombre'),
        ('Mujer', 'Mujer'),
        ('Unisex', 'Unisex'),
    ]

    TIPO_PERFUME_CHOICES = [
        ('Eau de fraiche', 'Eau de fraiche'),
        ('Eau de cologne', 'Eau de cologne'),
        ('Eau de toilette', 'Eau de toilette'),
        ('Eau de parfum', 'Eau de parfum'),
        ('Elixir', 'Elixir'),
        ('Extracto', 'Extracto'),
    ]

    sku = models.CharField(max_length=100, unique=True)
    nombre = models.CharField(max_length=150, unique=True)
    compania = models.CharField(max_length=150, null=True, blank=True)
    cantidad_ml = models.IntegerField(null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.TextField(null=True, blank=True)
    imagen_principal = models.ImageField(upload_to="productos/")
    galeria = models.JSONField(null=True, blank=True)  # Galería en formato JSON
    stock = models.PositiveIntegerField(default=0)

    # Relaciones
    categorias = models.ManyToManyField("Categoria", related_name="productos")

    # Timestamps
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    # Nuevos campos
    genero = models.CharField(max_length=10, choices=GENERO_CHOICES, default='Hombre')
    tipo_perfume = models.CharField(max_length=20, choices=TIPO_PERFUME_CHOICES, default='Eau de toilette')

    recargable = models.BooleanField(default=False)
    cuidado_producto = models.TextField(
        default="Guárdalas en lugares frescos, secos y alejados de la luz directa y fuentes de calor. "
                "Evita cambios bruscos de temperatura. Mantén el frasco bien cerrado para prevenir la evaporación "
                "y oxidación. Evitar exponerlo a productos químicos."
    )
    dermatologico = models.BooleanField(default=False)
    recomendaciones_uso = models.TextField(
        default="Aplicar sobre la piel limpia, preferiblemente en muñecas y cuello. Evitar contacto con ojos y mucosas. "
                "No exponer al sol tras la aplicación. Revisar las instrucciones de uso del fabricante."
    )
    pais_origen = models.CharField(max_length=100, null=True, blank=True)

    # --- Métodos de utilidad ---
    def __str__(self):
        return f"{self.nombre} ({self.sku})"

    @property
    def es_nuevo(self):
        """Devuelve True si el producto fue creado en los últimos 15 días"""
        return self.created >= now() - timedelta(days=15)

    @property
    def poco_stock(self):
        """True si el stock es bajo (entre 1 y 5 unidades)"""
        return 0 < self.stock <= 5

    @property
    def sin_stock(self):
        """True si el stock es 0"""
        return self.stock == 0

    # Ejemplo si tuvieras un modelo de Ofertas
    # @property
    # def en_oferta(self):
    #     return hasattr(self, 'oferta') and self.oferta.activa

    class Meta:
        db_table = 'productos'  # 👈 usar la tabla existente
        managed = True          # 👈 Django controla la tabla
    
class ImagenProducto(models.Model):
    producto = models.ForeignKey(
        "Producto",
        related_name="imagenes",
        on_delete=models.CASCADE,
        db_column="producto_id"   # 👈 importante para que coincida con tu DB
    )
    imagen = models.ImageField(upload_to="productos/galeria/")

    class Meta:
        db_table = "catalogo_imagenproducto"  # Django la creará aquí
