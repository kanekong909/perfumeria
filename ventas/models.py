from django.db import models
from django.conf import settings
from catalogo.models import Producto

# Create your models here.
class Venta(models.Model):
    ESTADOS_CHOICES = [
        ('pagado', 'Pagado'),
        ('pendiente', 'Pendiente'),
        ('cancelado', 'Cancelado'),
        ('devuelto', 'Devuelto'),
    ]

    METODO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('otro', 'Otro'),
    ]

    ENTREGA_CHOICES = [
        ('tienda', 'Tienda'),
        ('domicilio', 'Domicilio'),
    ]

    cliente = models.CharField(max_length=150, null=True, blank=True)  # ⚠️ luego podemos hacer tabla Cliente
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS_CHOICES, default='pendiente')
    metodo_pago = models.CharField(max_length=20, choices=METODO_CHOICES, null=True, blank=True)
    medio_entrega = models.CharField(max_length=20, choices=ENTREGA_CHOICES, null=True, blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"Venta #{self.id} - {self.estado}"
    
class VentaDetalle(models.Model):
    venta = models.ForeignKey(
        'Venta',
        related_name="detalles",
        on_delete=models.CASCADE,
        db_column='venta_id'  # nombre exacto de columna en DB
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        null=True,
        db_column='producto_id'
    )
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'venta_detalle'
        managed = False

