from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *
from .models import PerfilUsuario
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit, Layout, Field, Div

def es_administrador(user):
    """
    Verifica si un usuario es administrador.
    Primero verifica en PerfilUsuario, luego en is_superuser.
    """
    if not user or not user.is_authenticated:
        return False
    
    try:
        # Verificar si tiene perfil y es administrador
        return user.perfilusuario.rol == 'administrador'
    except PerfilUsuario.DoesNotExist:
        # Si no tiene perfil, verificar si es superusuario
        return user.is_superuser
    except AttributeError:
        # Por si acaso
        return False

class RegistroForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'ejemplo@gmail.com'
        })
    )
    first_name = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre(s)'
        })
    )
    last_name = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Apellido(s)'
        })
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Opcional - 555-123-4567'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personalizar mensajes de ayuda
        self.fields['username'].help_text = 'Requerido. 150 caracteres o menos. Letras, números y @/./+/-/_ solamente.'
        self.fields['password1'].help_text = [
            'Tu contraseña no puede ser demasiado similar a tu información personal.',
            'Tu contraseña debe contener al menos 8 caracteres.',
            'Tu contraseña no puede ser una contraseña común.',
            'Tu contraseña no puede ser completamente numérica.'
        ]
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # Crear perfil de usuario
            PerfilUsuario.objects.create(
                usuario=user,
                rol='cliente',
                telefono=self.cleaned_data.get('telefono', '')
            )
        
        return user

class PerfilForm(forms.ModelForm):
    class Meta:
        model = PerfilUsuario
        fields = ['telefono', 'direccion', 'foto_perfil', 'rol']
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)  # Obtener el usuario
        super().__init__(*args, **kwargs)
        
        # Hacer que el campo foto no sea obligatorio
        self.fields['foto_perfil'].required = False
        self.fields['foto_perfil'].widget.attrs.update({
            'class': 'form-control',
            'accept': 'image/*'
        })
        
        # Configurar las opciones del campo rol basado en el usuario
        if self.user:
            if es_administrador(self.user):
                # Si es administrador, solo puede seleccionar 'administrador'
                self.fields['rol'].choices = [('administrador', 'Administrador')]
            else:
                # Si no es administrador, puede seleccionar 'cliente' o 'empleado'
                self.fields['rol'].choices = [
                    ('cliente', 'Cliente'),
                    ('empleado', 'Empleado')
                ]
        
        self.fields['telefono'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Ej: +34 123 456 789'
        })
        self.fields['direccion'].widget.attrs.update({
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Ingresa tu dirección completa'
        })
        self.fields['rol'].widget.attrs.update({
            'class': 'form-select'
        })
    
    def clean_foto_perfil(self):
        foto = self.cleaned_data.get('foto_perfil')
        
        if foto:
            # Validar tamaño máximo (2MB)
            if foto.size > 2 * 1024 * 1024:  # 2MB
                raise forms.ValidationError('La imagen es demasiado grande. El tamaño máximo es 2MB.')
            
            # Validar tipo de archivo
            valid_extensions = ['.jpg', '.jpeg', '.png', '.gif']
            import os
            ext = os.path.splitext(foto.name)[1].lower()
            if ext not in valid_extensions:
                raise forms.ValidationError('Formato de imagen no válido. Use JPG, PNG o GIF.')
        
        return foto
    
    def clean_rol(self):
        rol = self.cleaned_data.get('rol')
        usuario = self.user
        
        # Si el usuario NO es administrador y trata de seleccionar 'administrador'
        if usuario and not es_administrador(usuario) and rol == 'administrador':
            raise forms.ValidationError('No tienes permiso para seleccionar el rol de administrador.')
        
        return rol

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio', 'stock', 'imagen', 'categoria', 'disponible']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'precio': forms.NumberInput(attrs={'class': 'form-control'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
        }

class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre', 'contacto', 'telefono', 'email', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'contacto': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class GaleriaForm(forms.ModelForm):
    class Meta:
        model = Galeria
        fields = ['titulo', 'imagen', 'descripcion']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'icono']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'icono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'fas fa-cake'}),
        }

class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['estado']
        widgets = {
            'estado': forms.Select(attrs={'class': 'form-control'}),
        }

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit, Layout

class MiFormulario(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        # NO agregar botones aquí, para que uses los del template
        self.helper.form_show_labels = True