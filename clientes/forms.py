from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Cliente
from django.contrib.auth.forms import AuthenticationForm

Usuario = get_user_model()  # 👈 usa tu modelo personalizado

class RegistroClienteForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = Usuario
        fields = ["username", "email", "password1", "password2"]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.rol = "cliente"   # 👈 Siempre será cliente
        if commit:
            user.save()
        return user

class LoginClienteForm(AuthenticationForm):
    username = forms.CharField(label="Usuario o Email", widget=forms.TextInput(attrs={
        "class": "form-control",
        "placeholder": "Ingrese su usuario o email"
    }))
    password = forms.CharField(label="Contraseña", widget=forms.PasswordInput(attrs={
        "class": "form-control",
        "placeholder": "Ingrese su contraseña"
    }))