from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
from decimal import Decimal
from .models import *
from .forms import *

def es_administrador(user):
    try:
        perfil = user.perfilusuario
        return perfil.rol == 'administrador'
    except:
        return user.is_superuser

def index(request):
    productos = Producto.objects.filter(disponible=True)[:12]
    categorias = Categoria.objects.all()
    
    return render(request, 'cliente/productos/index.html', {
        'productos': productos,
        'categorias': categorias,
    })

def productos_por_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    productos = Producto.objects.filter(categoria=categoria, disponible=True)
    
    return render(request, 'cliente/productos/categoria.html', {
        'categoria': categoria,
        'productos': productos,
    })

def buscar_productos(request):
    query = request.GET.get('q', '')
    if query:
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) | 
            Q(descripcion__icontains=query),
            disponible=True
        )
    else:
        productos = Producto.objects.filter(disponible=True)
    
    return render(request, 'cliente/productos/buscar.html', {
        'productos': productos,
        'query': query,
    })

def register_view(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, '¡Registro exitoso! Ahora puedes iniciar sesión.')
            return redirect('login')
        else:
            # Mostrar errores específicos
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = RegistroForm()
    
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'¡Bienvenido {user.username}!')
            
            # Redirigir a TU panel admin personalizado, no al de Django
            try:
                perfil = user.perfilusuario
                if perfil.rol == 'administrador':
                    return redirect('admin_dashboard')  # A TU PANEL PERSONALIZADO
            except:
                pass
                
            return redirect('index')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    
    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión correctamente.')
    return redirect('index')

@login_required
def perfil_view(request):
    try:
        perfil = request.user.perfilusuario
    except PerfilUsuario.DoesNotExist:
        perfil = PerfilUsuario.objects.create(usuario=request.user)
    
    if request.method == 'POST':
        print("DEBUG: Formulario POST recibido")
        print(f"DEBUG: POST data: {request.POST}")
        print(f"DEBUG: FILES: {request.FILES}")
        
        form = PerfilForm(request.POST, request.FILES, instance=perfil)
        
        # Si el usuario NO es administrador, quitar 'administrador' de las opciones
        if not es_administrador(request.user):
            # Filtrar las opciones para quitar 'administrador'
            form.fields['rol'].choices = [
                choice for choice in form.fields['rol'].choices 
                if choice[0] != 'administrador'
            ]
        
        print(f"DEBUG: Form is_valid: {form.is_valid()}")
        print(f"DEBUG: Form errors: {form.errors}")
        
        if form.is_valid():
            perfil_guardado = form.save()
            print(f"DEBUG: Perfil guardado - Teléfono: {perfil_guardado.telefono}")
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('perfil')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = PerfilForm(instance=perfil)
        
        # Si el usuario NO es administrador, quitar 'administrador' de las opciones
        if not es_administrador(request.user):
            # Filtrar las opciones para quitar 'administrador'
            form.fields['rol'].choices = [
                choice for choice in form.fields['rol'].choices 
                if choice[0] != 'administrador'
            ]
    
    pedidos = Pedido.objects.filter(usuario=request.user).order_by('-fecha_pedido')[:10]
    
    return render(request, 'cliente/perfil/perfil.html', {
        'perfil': perfil,
        'form': form,
        'pedidos': pedidos,
        'es_admin': es_administrador(request.user),
    })
    
@login_required
def carrito_view(request):
    
    if request.user.is_staff or es_administrador(request.user):
        messages.warning(request, 'Los administradores no pueden realizar compras. Por favor, usa una cuenta de cliente.')
        return redirect('index')
    
    carrito = request.session.get('carrito', {})
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update':
            producto_id = request.POST.get('producto_id')
            cantidad = int(request.POST.get('cantidad', 1))
            
            if producto_id in carrito:
                if cantidad > 0:
                    carrito[producto_id]['cantidad'] = cantidad
                else:
                    del carrito[producto_id]
        
        elif action == 'remove':
            producto_id = request.POST.get('producto_id')
            carrito.pop(producto_id, None)
        
        elif action == 'clear':
            carrito = {}
        
        request.session['carrito'] = carrito
        messages.success(request, 'Carrito actualizado.')
        return redirect('carrito')
    
    # Calcular totales
    productos = []
    subtotal = Decimal('0.00')
    
    for producto_id, item in carrito.items():
        try:
            producto = Producto.objects.get(id=producto_id)
            item_total = producto.precio * item['cantidad']
            subtotal += item_total
            
            productos.append({
                'producto': producto,
                'cantidad': item['cantidad'],
                'total': item_total,
            })
        except Producto.DoesNotExist:
            continue
    
    iva = subtotal * Decimal('0.16')
    total = subtotal + iva
    
    return render(request, 'cliente/carrito/carrito.html', {
        'productos': productos,
        'subtotal': subtotal,
        'iva': iva,
        'total': total,
    })

@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id, disponible=True)
    
    carrito = request.session.get('carrito', {})
    
    if str(producto_id) in carrito:
        carrito[str(producto_id)]['cantidad'] += 1
    else:
        carrito[str(producto_id)] = {
            'cantidad': 1,
            'nombre': producto.nombre,
            'precio': str(producto.precio),
        }
    
    request.session['carrito'] = carrito
    messages.success(request, f'{producto.nombre} agregado al carrito.')
    
    return redirect('index')

@login_required
def checkout_view(request):
    
    if request.user.is_staff or es_administrador(request.user):
        messages.warning(request, 'Los administradores no pueden realizar compras. Por favor, usa una cuenta de cliente.')
        return redirect('index')
    
    carrito = request.session.get('carrito', {})
    
    if not carrito:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('index')
    
    # Calcular totales
    subtotal = Decimal('0.00')
    productos_list = []
    
    for producto_id, item in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)
        productos_list.append({
            'producto': producto,
            'cantidad': item['cantidad'],
            'subtotal': producto.precio * item['cantidad']
        })
        subtotal += producto.precio * item['cantidad']
    
    iva = subtotal * Decimal('0.16')
    total = subtotal + iva
    
    if request.method == 'POST':
        metodo_pago = request.POST.get('metodo_pago')
        direccion = request.POST.get('direccion')
        telefono = request.POST.get('telefono')
        
        # Crear pedido
        pedido = Pedido.objects.create(
            usuario=request.user,
            total=total,
            metodo_pago=metodo_pago,
            direccion_envio=direccion,
            telefono_contacto=telefono,
        )
        
        # Crear detalles del pedido
        for producto_id, item in carrito.items():
            producto = Producto.objects.get(id=producto_id)
            DetallePedido.objects.create(
                pedido=pedido,
                producto=producto,
                cantidad=item['cantidad'],
                precio_unitario=producto.precio,
            )
            
            # Actualizar stock
            producto.stock -= item['cantidad']
            if producto.stock <= 0:
                producto.disponible = False
            producto.save()
        
        # Limpiar carrito
        request.session['carrito'] = {}
        
        messages.success(request, f'¡Pedido #{pedido.id} realizado con éxito!')
        return redirect('confirmacion_pedido', pedido_id=pedido.id)
    
    return render(request, 'cliente/checkout/checkout.html', {
        'productos': productos_list,
        'subtotal': subtotal,
        'iva': iva,
        'total': total,
    })

# views.py - Actualiza la vista confirmacion_pedido
@login_required
def confirmacion_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id, usuario=request.user)
    detalles = pedido.detalles.all()
    
    # Verificar si ya se valoraron todos los productos
    todos_valorados = all(detalle.valoracion is not None for detalle in detalles)
    
    # Manejar valoraciones POST
    if request.method == 'POST' and 'valorar' in request.POST:
        for detalle in detalles:
            valoracion_key = f'valoracion_{detalle.id}'
            comentario_key = f'comentario_{detalle.id}'
            
            if valoracion_key in request.POST:
                puntuacion = int(request.POST[valoracion_key])
                comentario = request.POST.get(comentario_key, '')
                
                try:
                    detalle.valorar_producto(puntuacion, comentario)
                    messages.success(request, f'¡Gracias por valorar {detalle.producto.nombre}!')
                except ValueError as e:
                    messages.error(request, str(e))
        
        return redirect('confirmacion_pedido', pedido_id=pedido_id)
    
    return render(request, 'cliente/checkout/confirmacion.html', {
        'pedido': pedido,
        'detalles': detalles,
        'todos_valorados': todos_valorados,
    })
    
# views.py - Añade esta función
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

def galeria_view(request):
    # Obtener todas las imágenes de la galería
    galeria_items = Galeria.objects.all().order_by('-fecha_subida')
    
    # Ordenar opcionalmente
    orden = request.GET.get('orden', '')
    if orden == 'antiguo':
        galeria_items = galeria_items.order_by('fecha_subida')
    elif orden == 'reciente':
        galeria_items = galeria_items.order_by('-fecha_subida')
    
    # Paginación
    paginator = Paginator(galeria_items, 9)  # 9 imágenes por página
    page = request.GET.get('page')
    
    try:
        galeria_paginated = paginator.page(page)
    except PageNotAnInteger:
        galeria_paginated = paginator.page(1)
    except EmptyPage:
        galeria_paginated = paginator.page(paginator.num_pages)
    
    return render(request, 'cliente/galeria/galeria.html', {
        'galeria_items': galeria_paginated,
        'page_obj': galeria_paginated,
        'is_paginated': paginator.num_pages > 1,
    })

# ==================== VISTAS DE ADMINISTRACIÓN ====================

@login_required
@user_passes_test(es_administrador)
def admin_dashboard(request):
    # Estadísticas
    total_productos = Producto.objects.count()
    productos_disponibles = Producto.objects.filter(disponible=True).count()
    total_pedidos = Pedido.objects.count()
    pedidos_pendientes = Pedido.objects.filter(estado='pendiente').count()
    total_clientes = User.objects.count()
    total_ventas = sum(p.total for p in Pedido.objects.filter(estado='completado'))
    
    # Datos recientes
    pedidos_recientes = Pedido.objects.all().order_by('-fecha_pedido')[:5]
    productos_bajo_stock = Producto.objects.filter(stock__lt=10)[:5]
    ultimos_clientes = User.objects.order_by('-date_joined')[:5]
    productos_baja_puntuacion = Producto.objects.filter(
        puntuacion_promedio__lt=3.0, 
        total_valoraciones__gt=0
    ).order_by('puntuacion_promedio')[:5]
    ultimos_clientes = User.objects.order_by('-date_joined')[:5]
    
    return render(request, 'admin/panel/dashboard.html', {
        'total_productos': total_productos,
        'productos_baja_puntuacion': productos_baja_puntuacion,
        'productos_disponibles': productos_disponibles,
        'total_pedidos': total_pedidos,
        'pedidos_pendientes': pedidos_pendientes,
        'total_clientes': total_clientes,
        'total_ventas': total_ventas,
        'pedidos_recientes': pedidos_recientes,
        'productos_bajo_stock': productos_bajo_stock,
        'ultimos_clientes': ultimos_clientes,
    })

@login_required
@user_passes_test(es_administrador)
def admin_lista(request, modelo):
    modelos_permitidos = {
        'productos': Producto,
        'proveedores': Proveedor,
        'pedidos': Pedido,
        'resenas': Resena,
        'galeria': Galeria,
        'usuarios': User,
        'categorias': Categoria,
    }
    
    if modelo not in modelos_permitidos:
        return redirect('admin_dashboard')
    
    ModelClass = modelos_permitidos[modelo]
    objetos = ModelClass.objects.all()
    
    return render(request, 'admin/crud/lista.html', {
        'modelo': modelo,
        'objetos': objetos,
        'titulo': modelo.capitalize(),
    })

@login_required
@user_passes_test(es_administrador)
def admin_crear(request, modelo):
    modelos_forms = {
        'productos': ProductoForm,
        'proveedores': ProveedorForm,
        'galeria': GaleriaForm,
        'categorias': CategoriaForm,
    }
    
    if modelo not in modelos_forms:
        messages.error(request, 'No se puede crear este elemento desde aquí.')
        return redirect('admin_lista', modelo=modelo)
    
    if request.method == 'POST':
        form = modelos_forms[modelo](request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, f'{modelo[:-1].capitalize()} creado exitosamente.')
            return redirect('admin_lista', modelo=modelo)
    else:
        form = modelos_forms[modelo]()
    
    return render(request, 'admin/crud/crear.html', {
        'modelo': modelo,
        'form': form,
        'titulo': f'Crear {modelo[:-1]}',
    })

@login_required
@user_passes_test(es_administrador)
def admin_editar(request, modelo, id):
    modelos_forms = {
        'productos': (Producto, ProductoForm),
        'proveedores': (Proveedor, ProveedorForm),
        'galeria': (Galeria, GaleriaForm),
        'pedidos': (Pedido, PedidoForm),
        'categorias': (Categoria, CategoriaForm),
    }
    
    if modelo not in modelos_forms:
        messages.error(request, 'No se puede editar este elemento desde aquí.')
        return redirect('admin_lista', modelo=modelo)
    
    ModelClass, FormClass = modelos_forms[modelo]
    objeto = get_object_or_404(ModelClass, id=id)
    
    if request.method == 'POST':
        print(f"DEBUG admin_editar: Modelo: {modelo}, ID: {id}")
        print(f"DEBUG admin_editar: POST data: {request.POST}")
        
        form = FormClass(request.POST, request.FILES, instance=objeto)
        
        print(f"DEBUG admin_editar: Form is_valid: {form.is_valid()}")
        if form.errors:
            print(f"DEBUG admin_editar: Form errors: {form.errors}")
        
        if form.is_valid():
            form.save()
            messages.success(request, f'{modelo[:-1].capitalize()} actualizado exitosamente.')
            return redirect('admin_lista', modelo=modelo)
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = FormClass(instance=objeto)
    
    return render(request, 'admin/crud/editar.html', {
        'modelo': modelo,
        'form': form,
        'objeto': objeto,
        'titulo': f'Editar {modelo[:-1]}',
    })

@login_required
@user_passes_test(es_administrador)
def admin_eliminar(request, modelo, id):
    modelos_permitidos = {
        'productos': Producto,
        'proveedores': Proveedor,
        'galeria': Galeria,
        'categorias': Categoria,
    }
    
    if modelo not in modelos_permitidos:
        messages.error(request, 'No se puede eliminar este elemento desde aquí.')
        return redirect('admin_lista', modelo=modelo)
    
    objeto = get_object_or_404(modelos_permitidos[modelo], id=id)
    
    if request.method == 'POST':
        objeto.delete()
        messages.success(request, f'{modelo[:-1].capitalize()} eliminado exitosamente.')
        return redirect('admin_lista', modelo=modelo)
    
    return render(request, 'admin/crud/eliminar.html', {
        'modelo': modelo,
        'objeto': objeto,
        'titulo': f'Eliminar {modelo[:-1]}',
    })
    
