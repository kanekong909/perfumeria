from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

class UsuarioManager(BaseUserManager):
    def create_user(self, username, email=None, password=None, **extra_fields):
        if not username:
            raise ValueError("El usuario debe tener un username")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('rol', 'admin')   # 👈 siempre admin

        return self.create_user(username, email, password, **extra_fields)

class Usuario(AbstractUser):
    ROLES = (
        ('admin', 'Administrador'),
        ('vendedor', 'Vendedor'),
        ('supervisor', 'Supervisor'),
        ("cliente", "Cliente"),
    )
    rol = models.CharField(max_length=20, choices=ROLES, default='cliente')

    objects = UsuarioManager()  # 👈 usamos el manager personalizado

    def __str__(self):
        return f"{self.username} ({self.rol})"
