from django import forms
from .models import Producto, Categoria

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'})
        } 

class ProductoForm(forms.ModelForm):
    class Meta:
        OPCIONES_BOOLEAN = [
            (True, 'Sí'),
            (False, 'No'),
        ]

        recargable = forms.ChoiceField(
            choices=OPCIONES_BOOLEAN,
            widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
            label="Recargable"
        )

        dermatologico = forms.ChoiceField(
            choices=OPCIONES_BOOLEAN,
            widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
            label="Dermatológico"
        )

        model = Producto
        fields = [
            'sku', 'nombre', 'compania', 'cantidad_ml', 'precio',
            'descripcion', 'imagen_principal', 'stock', 'categorias',
            'genero', 'tipo_perfume', 'recargable', 'cuidado_producto',
            'dermatologico', 'recomendaciones_uso', 'pais_origen'
        ]
        widgets = {
            'sku': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'compania': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad_ml': forms.NumberInput(attrs={'class': 'form-control'}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control'}),
            'imagen_principal': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'galeria': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'categorias': forms.CheckboxSelectMultiple(),
            'genero': forms.Select(attrs={'class': 'form-select'}),
            'tipo_perfume': forms.Select(attrs={'class': 'form-select'}),
            # 👇 CAMBIADOS A RadioSelect
            'recargable': forms.RadioSelect(choices=OPCIONES_BOOLEAN),
            'dermatologico': forms.RadioSelect(choices=OPCIONES_BOOLEAN),
            'cuidado_producto': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'recomendaciones_uso': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'pais_origen': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_precio(self):
        precio = self.cleaned_data.get("precio")
        if precio < 0:
            raise forms.ValidationError("El precio no puede ser negativo")
        return precio
    
    def clean_stock(self):
        stock = self.cleaned_data.get("stock")
        if stock < 0:
            raise forms.ValidationError("El stock no puede ser negativo.")
        return stock

