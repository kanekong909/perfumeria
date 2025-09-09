from django.db import models
from django.conf import settings

# Create your models here.
class Cliente(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    telefono = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.user.username
    
    class Meta:
        db_table = "clientes"   # 👈 importante