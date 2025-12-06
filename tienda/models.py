from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone 

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    icono = models.CharField(max_length=50, blank=True)
    
    def __str__(self):
        return self.nombre
    
    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

# models.py - Actualiza la clase Producto
class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    disponible = models.BooleanField(default=True)
    
    # Nuevos campos para valoración
    puntuacion_promedio = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    total_valoraciones = models.IntegerField(default=0)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.nombre
    
    def actualizar_puntuacion(self, nueva_valoracion):
        """Actualiza la puntuación promedio del producto"""
        if nueva_valoracion < 1 or nueva_valoracion > 5:
            raise ValueError("La valoración debe estar entre 1 y 5")
        
        # Calcular nueva puntuación promedio
        total_puntos = (self.puntuacion_promedio * self.total_valoraciones) + nueva_valoracion
        self.total_valoraciones += 1
        self.puntuacion_promedio = total_puntos / self.total_valoraciones
        self.save()
    
    def get_estrellas_html(self):
        """Genera HTML para mostrar estrellas de valoración"""
        estrellas = ""
        puntuacion = round(self.puntuacion_promedio)
        
        for i in range(1, 6):
            if i <= puntuacion:
                estrellas += '<i class="fas fa-star text-warning"></i>'
            elif i - 0.5 <= self.puntuacion_promedio < i:
                estrellas += '<i class="fas fa-star-half-alt text-warning"></i>'
            else:
                estrellas += '<i class="far fa-star text-warning"></i>'
        
        return estrellas
    
    class Meta:
        ordering = ['-fecha_creacion']

class Proveedor(models.Model):
    nombre = models.CharField(max_length=200)
    contacto = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    email = models.EmailField()
    direccion = models.TextField()
    
    def __str__(self):
        return self.nombre

class Pedido(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('procesando', 'Procesando'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado'),
    ]
    
    METODOS_PAGO = [
        ('efectivo', 'Efectivo'),
        ('tarjeta_credito', 'Tarjeta de Crédito'),
        ('tarjeta_debito', 'Tarjeta de Débito'),
        ('paypal', 'PayPal'),
    ]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    fecha_pedido = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO)
    direccion_envio = models.TextField()
    telefono_contacto = models.CharField(max_length=20)
    
    def __str__(self):
        return f"Pedido #{self.id} - {self.usuario.username}"
    
    class Meta:
        ordering = ['-fecha_pedido']

class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Campo para valoración
    valoracion = models.IntegerField(choices=[(i, i) for i in range(1, 6)], null=True, blank=True)
    comentario_valoracion = models.TextField(blank=True)
    fecha_valoracion = models.DateTimeField(null=True, blank=True)
    
    def save(self, *args, **kwargs):
        self.subtotal = self.precio_unitario * self.cantidad
        super().save(*args, **kwargs)
    
    def valorar_producto(self, puntuacion, comentario=""):
        """Registra una valoración para este producto"""
        if self.valoracion:
            raise ValueError("Este producto ya fue valorado")
        
        if puntuacion < 1 or puntuacion > 5:
            raise ValueError("La puntuación debe estar entre 1 y 5")
        
        self.valoracion = puntuacion
        self.comentario_valoracion = comentario
        self.fecha_valoracion = timezone.now()
        self.save()
        
        # Actualizar la puntuación del producto
        self.producto.actualizar_puntuacion(puntuacion)

class Resena(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='resenas')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    calificacion = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Reseña de {self.usuario.username} para {self.producto.nombre}"

class Galeria(models.Model):
    titulo = models.CharField(max_length=200)
    imagen = models.ImageField(upload_to='galeria/')
    descripcion = models.TextField(blank=True)
    fecha_subida = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.titulo

class PerfilUsuario(models.Model):
    ROLES = [
        ('cliente', 'Cliente'),
        ('administrador', 'Administrador'),
        ('repostero', 'Repostero'),
        ('cajero', 'Cajero'),
    ]
    
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    rol = models.CharField(max_length=20, choices=ROLES, default='cliente')
    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.TextField(blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    foto_perfil = models.ImageField(upload_to='perfiles/', blank=True, null=True)
    
    def __str__(self):
        return f"{self.usuario.username} - {self.rol}"