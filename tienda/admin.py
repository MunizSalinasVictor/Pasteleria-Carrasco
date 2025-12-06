from django.contrib import admin
from .models import *

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre']

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'precio', 'stock', 'categoria', 'disponible']
    list_filter = ['categoria', 'disponible']
    search_fields = ['nombre', 'descripcion']
    list_editable = ['precio', 'stock', 'disponible']

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'contacto', 'telefono', 'email']
    search_fields = ['nombre', 'contacto']

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'total', 'estado', 'metodo_pago', 'fecha_pedido']
    list_filter = ['estado', 'metodo_pago', 'fecha_pedido']
    search_fields = ['usuario__username', 'direccion_envio']

@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ['pedido', 'producto', 'cantidad', 'precio_unitario', 'subtotal']

@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'usuario', 'calificacion', 'fecha_creacion']
    list_filter = ['calificacion']
    search_fields = ['producto__nombre', 'usuario__username']

@admin.register(Galeria)
class GaleriaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'fecha_subida']
    search_fields = ['titulo']

@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'rol', 'telefono']
    list_filter = ['rol']
    search_fields = ['usuario__username', 'telefono']