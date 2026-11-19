from django.urls import path
from . import views
from .views import LoginView, RegisterView
from django.contrib.auth.views import LogoutView

urlpatterns = [
    # Navegación y catálogo (RF-04, RF-05)
    path('', views.index, name='index'),
    path('libro/<int:id>/', views.detalle_libro, name='detalle_libro'),
    path('categoria/<str:nombre_categoria>/', views.filtrar_categoria, name='filtrar_categoria'),
    path('buscar/', views.buscar, name='buscar'),

    # Gestión de usuarios (RF-01, RF-02, RF-03, RF-08)
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(template_name='logout.html'), name='logout'),
    path('perfil/editar/', views.editar_perfil, name='editar_perfil'),
    path('perfil/<int:id>/', views.perfil, name='perfil'),

    # Carrito (RF-06, parcial en versión alfa) e informativas
    path('carrito/', views.carrito, name='carrito'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('contacto/', views.contacto, name='contacto'),
]
