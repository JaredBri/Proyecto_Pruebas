from django.urls import path
from . import views
from .views import LoginView, RegisterView
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.index, name='index'),
    path('libro/<int:id>/', views.detalle_libro, name='detalle_libro'),
    path('categoria/<str:nombre_categoria>/', views.filtrar_categoria, name='filtrar_categoria'),
    path('perfil/<int:id>/', views.perfil, name='perfil'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(template_name='logout.html'), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),

    path('nosotros/', views.nosotros, name='nosotros'),
    path('contacto/', views.contacto, name='contacto'),
    path('carrito/', views.carrito, name='carrito'),
]