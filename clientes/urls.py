from django.urls import path
from .views import registro_cliente, login_cliente, logout_cliente

urlpatterns = [
    path('registro/', registro_cliente, name='registro_cliente'),
    path('login/', login_cliente, name='login_cliente'),
    path('logout/', logout_cliente, name='logout_cliente'),
]