# clientes/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from .forms import RegistroClienteForm, LoginClienteForm
from django.contrib import messages

def registro_cliente(request):
    if request.method == "POST":
        form = RegistroClienteForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # auto-login tras registro
            return redirect("tienda_index")  # 👈 redirige a la tienda
    else:
        form = RegistroClienteForm()

    return render(request, "clientes/registro.html", {"form": form})

def login_cliente(request):
    form = LoginClienteForm(request, data=request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            user = form.get_user()
            if user.rol == "cliente":
                login(request, user)
                return redirect("tienda_index")
            else:
                messages.error(request, "Este usuario no tiene rol de cliente.")
        else:
            messages.error(request, "Usuario o contraseña incorrectos.")

    return render(request, "clientes/login.html", {"form": form})


def logout_cliente(request):
    logout(request)
    return redirect("login_cliente")
