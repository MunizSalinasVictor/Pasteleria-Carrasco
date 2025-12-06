import os
import sys
import django
import random
from decimal import Decimal
from datetime import datetime, timedelta

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pasteleria_carrasco.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from tienda.models import *
from faker import Faker

fake = Faker('es_MX')

def clear_database():
    """Limpiar la base de datos (opcional, comenta si quieres mantener datos existentes)"""
    print("Limpiando base de datos...")
    DetallePedido.objects.all().delete()
    Pedido.objects.all().delete()
    Resena.objects.all().delete()
    Galeria.objects.all().delete()
    Producto.objects.all().delete()
    Categoria.objects.all().delete()
    Proveedor.objects.all().delete()
    PerfilUsuario.objects.all().delete()
    User.objects.exclude(username='admin@gmail.com').delete()
    print("Base de datos limpiada.")

def crear_categorias():
    """Crear categorías de pastelería"""
    categorias_data = [
        {'nombre': 'Pasteles', 'descripcion': 'Pasteles de todos los tamaños y sabores', 'icono': 'fas fa-birthday-cake'},
        {'nombre': 'Galletas', 'descripcion': 'Galletas artesanales y decoradas', 'icono': 'fas fa-cookie-bite'},
        {'nombre': 'Pan Dulce', 'descripcion': 'Panadería tradicional mexicana', 'icono': 'fas fa-bread-slice'},
        {'nombre': 'Cupcakes', 'descripcion': 'Pequeños pasteles individuales', 'icono': 'fas fa-cupcake'},
        {'nombre': 'Postres', 'descripcion': 'Postres fríos y especiales', 'icono': 'fas fa-ice-cream'},
        {'nombre': 'Tartas', 'descripcion': 'Tartas dulces y saladas', 'icono': 'fas fa-pie-chart'},
        {'nombre': 'Chocolates', 'descripcion': 'Chocolates artesanales', 'icono': 'fas fa-candy-cane'},
        {'nombre': 'Donas', 'descripcion': 'Donas glaseadas y rellenas', 'icono': 'fas fa-doughnut'},
    ]
    
    categorias = []
    for data in categorias_data:
        categoria, created = Categoria.objects.get_or_create(
            nombre=data['nombre'],
            defaults={'descripcion': data['descripcion'], 'icono': data['icono']}
        )
        categorias.append(categoria)
        print(f"Categoría creada: {categoria.nombre}")
    
    return categorias

def crear_proveedores():
    """Crear proveedores"""
    proveedores_data = [
        {
            'nombre': 'Harinas Selectas S.A.',
            'contacto': 'Ing. Roberto Martínez',
            'telefono': '555-1234-567',
            'email': 'ventas@harinasselectas.com',
            'direccion': 'Av. Industrial 123, Naucalpan, Edo. México'
        },
        {
            'nombre': 'Chocolates Finos de México',
            'contacto': 'Lic. Ana García',
            'telefono': '555-9876-543',
            'email': 'ana.garcia@chocolatesfinos.com',
            'direccion': 'Calle Cacao 45, Tlalnepantla, Edo. México'
        },
        {
            'nombre': 'Frutas Frescas del Valle',
            'contacto': 'Sr. Miguel Torres',
            'telefono': '555-4567-890',
            'email': 'miguel@frutasfrescas.com',
            'direccion': 'Mercado de Abastos, Central de Abastos, CDMX'
        },
        {
            'nombre': 'Lácteos Premium',
            'contacto': 'Ing. Laura Sánchez',
            'telefono': '555-2345-678',
            'email': 'laura@lacteospremium.com',
            'direccion': 'Carretera Lechería km 12, Ecatepec, Edo. México'
        },
        {
            'nombre': 'Azúcares y Endulzantes',
            'contacto': 'Sra. Carmen Ruiz',
            'telefono': '555-8765-432',
            'email': 'carmen@azucrendulzantes.com',
            'direccion': 'Calzada de la Viga 789, Iztacalco, CDMX'
        },
        {
            'nombre': 'Decoraciones Dulces',
            'contacto': 'Diseñadora Fernanda López',
            'telefono': '555-3456-789',
            'email': 'fernanda@decoracionesdulces.com',
            'direccion': 'Av. Revolución 456, San Ángel, CDMX'
        },
        {
            'nombre': 'Huevos Frescos del Campo',
            'contacto': 'Productor Juan Hernández',
            'telefono': '555-7654-321',
            'email': 'juan@huevoscampo.com',
            'direccion': 'Rancho Los Pinos, Texcoco, Edo. México'
        },
        {
            'nombre': 'Especias y Sabores',
            'contacto': 'Quím. David Mendoza',
            'telefono': '555-9871-234',
            'email': 'david@especiassabores.com',
            'direccion': 'Calle Canela 67, Xochimilco, CDMX'
        },
    ]
    
    proveedores = []
    for data in proveedores_data:
        proveedor, created = Proveedor.objects.get_or_create(
            nombre=data['nombre'],
            defaults=data
        )
        proveedores.append(proveedor)
        print(f"Proveedor creado: {proveedor.nombre}")
    
    return proveedores

def crear_productos(categorias, proveedores):
    """Crear productos de pastelería"""
    productos_data = [
        # Pasteles
        {
            'nombre': 'Pastel de Chocolate Tres Leches',
            'descripcion': 'Delicioso pastel de chocolate con baño de tres leches y cubierta de ganache',
            'precio': Decimal('450.00'),
            'stock': 15,
            'categoria': categorias[0],  # Pasteles
            'disponible': True
        },
        {
            'nombre': 'Pastel de Zanahoria con Queso Crema',
            'descripcion': 'Pastel de zanahoria esponjoso con frosting de queso crema y nueces',
            'precio': Decimal('380.00'),
            'stock': 12,
            'categoria': categorias[0],
            'disponible': True
        },
        {
            'nombre': 'Pastel Red Velvet',
            'descripcion': 'Clásico pastel rojo velvet con frosting de queso crema y virutas de chocolate',
            'precio': Decimal('520.00'),
            'stock': 8,
            'categoria': categorias[0],
            'disponible': True
        },
        {
            'nombre': 'Pastel de Frutas Tropicales',
            'descripcion': 'Pastel de vainilla relleno de frutas tropicales y crema chantilly',
            'precio': Decimal('480.00'),
            'stock': 10,
            'categoria': categorias[0],
            'disponible': True
        },
        
        # Galletas
        {
            'nombre': 'Galletas de Chocolate con Chips',
            'descripcion': 'Galletas crujientes con chips de chocolate semiamargo, paquete de 12 piezas',
            'precio': Decimal('120.00'),
            'stock': 50,
            'categoria': categorias[1],  # Galletas
            'disponible': True
        },
        {
            'nombre': 'Galletas de Mantequilla Decoradas',
            'descripcion': 'Galletas de mantequilla con decoración personalizada, paquete de 6 piezas',
            'precio': Decimal('180.00'),
            'stock': 30,
            'categoria': categorias[1],
            'disponible': True
        },
        {
            'nombre': 'Galletas de Avena y Pasas',
            'descripcion': 'Galletas saludables de avena con pasas y canela, paquete de 10 piezas',
            'precio': Decimal('95.00'),
            'stock': 40,
            'categoria': categorias[1],
            'disponible': True
        },
        
        # Pan Dulce
        {
            'nombre': 'Conchas Tradicionales',
            'descripcion': 'Pan dulce tradicional mexicano, paquete de 6 piezas (3 chocolate, 3 vainilla)',
            'precio': Decimal('75.00'),
            'stock': 60,
            'categoria': categorias[2],  # Pan Dulce
            'disponible': True
        },
        {
            'nombre': 'Cuernitos de Crema',
            'descripcion': 'Cuernitos de hojaldre rellenos de crema pastelera, paquete de 4 piezas',
            'precio': Decimal('110.00'),
            'stock': 35,
            'categoria': categorias[2],
            'disponible': True
        },
        {
            'nombre': 'Orejas de Hojaldre',
            'descripcion': 'Hojaldres crujientes espolvoreados con azúcar glass, paquete de 8 piezas',
            'precio': Decimal('90.00'),
            'stock': 45,
            'categoria': categorias[2],
            'disponible': True
        },
        
        # Cupcakes
        {
            'nombre': 'Cupcakes de Vainilla con Buttercream',
            'descripcion': 'Cupcakes de vainilla con frosting de buttercream y decoración colorida, paquete de 6',
            'precio': Decimal('180.00'),
            'stock': 25,
            'categoria': categorias[3],  # Cupcakes
            'disponible': True
        },
        {
            'nombre': 'Cupcakes de Chocolate con Nutella',
            'descripcion': 'Cupcakes de chocolate rellenos de Nutella y topping de avellanas',
            'precio': Decimal('220.00'),
            'stock': 20,
            'categoria': categorias[3],
            'disponible': True
        },
        
        # Postres
        {
            'nombre': 'Flan Napolitano',
            'descripcion': 'Clásico flan napolitano con caramelo, porción individual',
            'precio': Decimal('65.00'),
            'stock': 30,
            'categoria': categorias[4],  # Postres
            'disponible': True
        },
        {
            'nombre': 'Pay de Queso con Zarzamora',
            'descripcion': 'Pay de queso con salsa de zarzamora, porción individual',
            'precio': Decimal('85.00'),
            'stock': 25,
            'categoria': categorias[4],
            'disponible': True
        },
        {
            'nombre': 'Mousse de Chocolate Belga',
            'descripcion': 'Mousse suave de chocolate belga 70% cacao, porción individual',
            'precio': Decimal('95.00'),
            'stock': 20,
            'categoria': categorias[4],
            'disponible': True
        },
        
        # Tartas
        {
            'nombre': 'Tarta de Manzana Canela',
            'descripcion': 'Tarta de manzana con canela y crujiente de avena, porción',
            'precio': Decimal('75.00'),
            'stock': 18,
            'categoria': categorias[5],  # Tartas
            'disponible': True
        },
        {
            'nombre': 'Tarta de Limón Merengue',
            'descripcion': 'Tarta de limón con merengue italiano tostado, porción',
            'precio': Decimal('80.00'),
            'stock': 15,
            'categoria': categorias[5],
            'disponible': True
        },
        
        # Chocolates
        {
            'nombre': 'Trufas de Chocolate Amargo',
            'descripcion': 'Trufas de chocolate amargo 70% cacao, caja de 8 piezas',
            'precio': Decimal('150.00'),
            'stock': 40,
            'categoria': categorias[6],  # Chocolates
            'disponible': True
        },
        {
            'nombre': 'Chocolates Rellenos de Licor',
            'descripcion': 'Chocolates rellenos de licor de crema, caja de 6 piezas',
            'precio': Decimal('180.00'),
            'stock': 30,
            'categoria': categorias[6],
            'disponible': True
        },
        
        # Donas
        {
            'nombre': 'Donas Glaseadas de Colores',
            'descripcion': 'Donas esponjosas con glaseado de colores, paquete de 6',
            'precio': Decimal('130.00'),
            'stock': 50,
            'categoria': categorias[7],  # Donas
            'disponible': True
        },
        {
            'nombre': 'Donas Rellenas de Crema',
            'descripcion': 'Donas rellenas de crema pastelera y espolvoreadas con azúcar glass',
            'precio': Decimal('160.00'),
            'stock': 35,
            'categoria': categorias[7],
            'disponible': True
        },
    ]
    
    productos = []
    for data in productos_data:
        producto = Producto.objects.create(**data)
        productos.append(producto)
        print(f"Producto creado: {producto.nombre} - ${producto.precio}")
    
    return productos

def crear_usuarios():
    """Crear usuarios de prueba"""
    usuarios_data = [
        # Administrador
        {
            'username': 'carrascoadmin',
            'email': 'carrascoadmin@gmail.com',
            'password': 'admin',
            'first_name': 'Omar',
            'last_name': 'Carrasco',
            'rol': 'administrador',
            'telefono': '555-1111-111',
            'direccion': 'Av. Principal 123, Pastelería Carrasco'
        },
        # Repostero
        {
            'username': 'repostero1',
            'email': 'repostero@pasteleriacarrasco.com',
            'password': 'repostero123',
            'first_name': 'Carlos',
            'last_name': 'Rodríguez',
            'rol': 'repostero',
            'telefono': '555-2222-222',
            'direccion': 'Calle Repostería 45, Col. Centro'
        },
        # Cajero
        {
            'username': 'cajero1',
            'email': 'cajero@pasteleriacarrasco.com',
            'password': 'cajero123',
            'first_name': 'Laura',
            'last_name': 'Gómez',
            'rol': 'cajero',
            'telefono': '555-3333-333',
            'direccion': 'Av. Caja 67, Col. Norte'
        },
    ]
    
    # Crear 10 clientes adicionales
    clientes = []
    for i in range(10):
        username = f'cliente{i+1}'
        first_name = fake.first_name()
        last_name = fake.last_name()
        usuarios_data.append({
            'username': username,
            'email': f'{username}@gmail.com',
            'password': 'cliente123',
            'first_name': first_name,
            'last_name': last_name,
            'rol': 'cliente',
            'telefono': fake.phone_number(),
            'direccion': fake.address()
        })
    
    usuarios = []
    for data in usuarios_data:
        user, created = User.objects.get_or_create(
            username=data['username'],
            defaults={
                'email': data['email'],
                'first_name': data['first_name'],
                'last_name': data['last_name']
            }
        )
        
        if created:
            user.set_password(data['password'])
            user.save()
        
        # Crear o actualizar perfil
        perfil, created = PerfilUsuario.objects.get_or_create(
            usuario=user,
            defaults={
                'rol': data['rol'],
                'telefono': data['telefono'],
                'direccion': data['direccion']
            }
        )
        
        if not created:
            perfil.rol = data['rol']
            perfil.telefono = data['telefono']
            perfil.direccion = data['direccion']
            perfil.save()
        
        usuarios.append(user)
        print(f"Usuario creado: {user.username} - Rol: {perfil.rol}")
    
    return usuarios

def crear_galeria():
    """Crear imágenes para la galería"""
    galeria_data = [
        {
            'titulo': 'Pastel de Bodas Elegante',
            'descripcion': 'Pastel de bodas de 3 pisos con decoración en fondant y flores comestibles'
        },
        {
            'titulo': 'Decoración de Cupcakes',
            'descripcion': 'Set de cupcakes decorados para fiesta infantil'
        },
        {
            'titulo': 'Panadería Tradicional',
            'descripcion': 'Selección de nuestro pan dulce recién horneado'
        },
        {
            'titulo': 'Chocolates Artesanales',
            'descripcion': 'Nuestra colección de chocolates finos y trufas'
        },
        {
            'titulo': 'Pastel de Cumpleaños',
            'descripcion': 'Pastel decorado con personajes animados para cumpleaños'
        },
        {
            'titulo': 'Postres Gourmet',
            'descripcion': 'Selección de postres gourmet para ocasiones especiales'
        },
        {
            'titulo': 'Galletas Personalizadas',
            'descripcion': 'Galletas decoradas con diseños personalizados'
        },
        {
            'titulo': 'Tartas de Temporada',
            'descripcion': 'Nuestras tartas hechas con frutas de temporada'
        },
    ]
    
    galeria_items = []
    for data in galeria_data:
        galeria = Galeria.objects.create(**data)
        galeria_items.append(galeria)
        print(f"Galería creada: {galeria.titulo}")
    
    return galeria_items

def crear_pedidos(usuarios, productos):
    """Crear pedidos de ejemplo"""
    metodos_pago = ['efectivo', 'tarjeta_credito', 'tarjeta_debito', 'paypal']
    estados = ['pendiente', 'procesando', 'completado', 'cancelado']
    
    # Obtener solo usuarios clientes
    clientes = [user for user in usuarios if hasattr(user, 'perfilusuario') and user.perfilusuario.rol == 'cliente']
    
    pedidos = []
    for i in range(15):  # 15 pedidos en total
        cliente = random.choice(clientes)
        fecha_pedido = fake.date_time_between(start_date='-60d', end_date='now')
        
        # Crear pedido
        pedido = Pedido.objects.create(
            usuario=cliente,
            fecha_pedido=fecha_pedido,
            total=Decimal('0.00'),  # Se actualizará después
            estado=random.choices(estados, weights=[0.2, 0.3, 0.4, 0.1])[0],
            metodo_pago=random.choice(metodos_pago),
            direccion_envio=cliente.perfilusuario.direccion,
            telefono_contacto=cliente.perfilusuario.telefono
        )
        
        # Crear detalles del pedido
        num_productos = random.randint(1, 5)
        productos_pedido = random.sample(productos, min(num_productos, len(productos)))
        
        total_pedido = Decimal('0.00')
        for producto in productos_pedido:
            cantidad = random.randint(1, 3)
            precio_unitario = producto.precio
            subtotal = precio_unitario * cantidad
            
            DetallePedido.objects.create(
                pedido=pedido,
                producto=producto,
                cantidad=cantidad,
                precio_unitario=precio_unitario,
                subtotal=subtotal
            )
            
            total_pedido += subtotal
            
            # Reducir stock
            producto.stock -= cantidad
            if producto.stock < 0:
                producto.stock = 0
                producto.disponible = False
            producto.save()
        
        # Actualizar total del pedido
        pedido.total = total_pedido
        pedido.save()
        
        pedidos.append(pedido)
        print(f"Pedido creado: #{pedido.id} - Cliente: {cliente.username} - Total: ${pedido.total}")
    
    return pedidos

def crear_resenas(usuarios, productos):
    """Crear reseñas de productos"""
    clientes = [user for user in usuarios if hasattr(user, 'perfilusuario') and user.perfilusuario.rol == 'cliente']
    
    for producto in productos[:15]:  # Reseñas para 15 productos
        num_resenas = random.randint(3, 8)
        clientes_resena = random.sample(clientes, min(num_resenas, len(clientes)))
        
        for cliente in clientes_resena:
            # 80% de probabilidad de calificación positiva (4-5 estrellas)
            calificacion = random.choices(
                [1, 2, 3, 4, 5],
                weights=[0.05, 0.05, 0.1, 0.3, 0.5]
            )[0]
            
            comentarios_positivos = [
                f"¡Excelente {producto.nombre.lower()}! Muy fresco y delicioso.",
                f"El mejor {producto.nombre.lower()} que he probado. Totalmente recomendado.",
                f"Calidad excepcional. Volveré a pedir sin duda.",
                f"Perfecto para ocasiones especiales. A todos les encantó.",
                f"Muy buen sabor y presentación. Vale cada peso.",
                f"Producto de alta calidad. Superó mis expectativas.",
                f"Entrega puntual y producto en perfecto estado.",
                f"El sabor es increíble. Definitivamente mi favorito.",
            ]
            
            comentarios_neutrales = [
                f"Buen {producto.nombre.lower()}, pero esperaba un poco más.",
                f"Está bien, pero nada extraordinario.",
                f"Producto aceptable por el precio.",
                f"Buena calidad, pero la presentación podría mejorar.",
            ]
            
            comentarios_negativos = [
                f"No cumplió con mis expectativas. Muy seco.",
                f"El sabor no es el que esperaba. No lo recomiendo.",
                f"Producto llegó en mal estado. Muy decepcionado.",
                f"Muy dulce para mi gusto. No volveré a pedir.",
            ]
            
            if calificacion >= 4:
                comentario = random.choice(comentarios_positivos)
            elif calificacion == 3:
                comentario = random.choice(comentarios_neutrales)
            else:
                comentario = random.choice(comentarios_negativos)
            
            fecha_creacion = fake.date_time_between(start_date='-30d', end_date='now')
            
            resena = Resena.objects.create(
                producto=producto,
                usuario=cliente,
                calificacion=calificacion,
                comentario=comentario,
                fecha_creacion=fecha_creacion
            )
    
    print(f"Reseñas creadas para {len(productos[:15])} productos")
    return Resena.objects.count()

def main():
    """Función principal para poblar la base de datos"""
    print("=" * 60)
    print("POBLANDO BASE DE DATOS DE PASTELERÍA CARRASCO")
    print("=" * 60)
    
    try:
        # Limpiar base de datos (opcional - comenta esta línea si quieres mantener datos existentes)
        clear_database()
        
        # Crear datos
        print("\n1. Creando categorías...")
        categorias = crear_categorias()
        
        print("\n2. Creando proveedores...")
        proveedores = crear_proveedores()
        
        print("\n3. Creando productos...")
        productos = crear_productos(categorias, proveedores)
        
        print("\n4. Creando usuarios...")
        usuarios = crear_usuarios()
        
        print("\n5. Creando galería...")
        galeria = crear_galeria()
        
        print("\n6. Creando pedidos...")
        pedidos = crear_pedidos(usuarios, productos)
        
        print("\n7. Creando reseñas...")
        num_resenas = crear_resenas(usuarios, productos)
        
        # Mostrar resumen
        print("\n" + "=" * 60)
        print("RESUMEN DE DATOS CREADOS")
        print("=" * 60)
        print(f"✅ Categorías: {Categoria.objects.count()}")
        print(f"✅ Proveedores: {Proveedor.objects.count()}")
        print(f"✅ Productos: {Producto.objects.count()}")
        print(f"✅ Usuarios: {User.objects.count()}")
        print(f"  - Administradores: {PerfilUsuario.objects.filter(rol='administrador').count()}")
        print(f"  - Reposteros: {PerfilUsuario.objects.filter(rol='repostero').count()}")
        print(f"  - Cajeros: {PerfilUsuario.objects.filter(rol='cajero').count()}")
        print(f"  - Clientes: {PerfilUsuario.objects.filter(rol='cliente').count()}")
        print(f"✅ Galería: {Galeria.objects.count()}")
        print(f"✅ Pedidos: {Pedido.objects.count()}")
        print(f"✅ Detalles de pedidos: {DetallePedido.objects.count()}")
        print(f"✅ Reseñas: {num_resenas}")
        
        # Credenciales de acceso
        print("\n" + "=" * 60)
        print("CREDENCIALES DE ACCESO")
        print("=" * 60)
        print("🔑 Administrador:")
        print("   Usuario: admin@gmail.com")
        print("   Contraseña: 23308051281128")
        print("\n🔑 Repostero:")
        print("   Usuario: repostero1")
        print("   Contraseña: repostero123")
        print("\n🔑 Cajero:")
        print("   Usuario: cajero1")
        print("   Contraseña: cajero123")
        print("\n🔑 Clientes (todos usan):")
        print("   Usuario: cliente1 a cliente10")
        print("   Contraseña: cliente123")
        print("\n" + "=" * 60)
        print("¡Base de datos poblada exitosamente! 🎂")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error al poblar la base de datos: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()