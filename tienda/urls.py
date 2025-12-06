from django.urls import path
from . import views

urlpatterns = [
    # Páginas públicas
    path('', views.index, name='index'),
    
    # Registration
    path('registro/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Cliente
    path('categoria/<int:categoria_id>/', views.productos_por_categoria, name='categoria'),
    path('buscar/', views.buscar_productos, name='buscar'),
    path('perfil/', views.perfil_view, name='perfil'),
    path('carrito/', views.carrito_view, name='carrito'),
    path('agregar-carrito/<int:producto_id>/', views.agregar_al_carrito, name='agregar_carrito'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('confirmacion/<int:pedido_id>/', views.confirmacion_pedido, name='confirmacion_pedido'),
    path('galeria/', views.galeria_view, name='galeria'  ),
    
    # Administración (TU PANEL PERSONALIZADO)
    path('panel-admin/', views.admin_dashboard, name='admin_dashboard'),  # CAMBIÉ LA RUTA
    path('panel-admin/<str:modelo>/', views.admin_lista, name='admin_lista'),
    path('panel-admin/<str:modelo>/crear/', views.admin_crear, name='admin_crear'),
    path('panel-admin/<str:modelo>/editar/<int:id>/', views.admin_editar, name='admin_editar'),
    path('panel-admin/<str:modelo>/eliminar/<int:id>/', views.admin_eliminar, name='admin_eliminar'),
]

from django.conf import settings
from django.conf.urls.static import static
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)