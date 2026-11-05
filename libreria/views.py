from django.shortcuts import render, get_object_or_404, redirect
from .models import Libros, Categoria, Usuario
from django.contrib.auth import login, authenticate
from django.views.generic import CreateView, FormView
from .forms import RegisterForm,LoginForm

# Vistas relacionadas con Gestion de Usuario
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'register.html'
    success_url = ''
    succes_message = "%(name)s Se ha creado exitosamente!"

    def form_valid(self, form):
        print(len(self.request.POST['rut']))
        request = self.request
        login(request, form.save())

        if request.user.admin:
            return redirect('perfil')
        
        return redirect('index')
    
class LoginView(FormView):
    form_class = LoginForm
    template_name = 'login.html'
    success_url = ''
    succes_message = "%(name)s Se ha creado exitosamente!"

    def form_valid(self, form):
        request = self.request
        Usuario = form.cleaned_data.get("Usuario")
        password = form.cleaned_data.get("password")
        remember_me = form.cleaned_data['remember_me']
        user = authenticate(request, username=Usuario, password=password)
        if user is not None:
            login(request, user)
            if not remember_me:
                request.session.set_expiry(0)
            if user.admin:
                return redirect('perfil', id=user.id)
            return redirect('perfil', id=user.id)
        return super(LoginView, self).form_invalid(form)

def perfil(request, id):
    perfil_usuario = get_object_or_404(Usuario, id=id)
    
    return render(request, 'usuario.html', {
        'perfil_usuario': perfil_usuario
    })

# Vistas relacionadas con la navegación
def index(request):
    # Trae TODOS los libros para la sección "Te podría gustar"
    libros_destacados = Libros.objects.all()
    
    # Obtiene los libros con la opción destacado seleccionada
    libros_carrusel = Libros.objects.filter(destacado=True).order_by('-id')
    
    return render(request, 'index.html', {
        'libros_destacados': libros_destacados,
        'libros_carrusel': libros_carrusel,
    })

def detalle_libro(request, id):
    libro = get_object_or_404(Libros, pk=id)
    return render(request, 'detalle_libro.html', {'libro': libro})

def categorias_processor(request):
    return {'categorias': Categoria.objects.all()}

def filtrar_categoria(request, nombre_categoria):
    # Busca la categoría o lanza 404 si no existe
    categoria = get_object_or_404(Categoria, nombre=nombre_categoria)
    
    # Filtra los libros vinculados a esa categoría
    libros = Libros.objects.filter(categoria=categoria)
    
    return render(request, 'filtrar_categoria.html', {
        'categoria': categoria,
        'libros': libros
    })

# Vistas relacionadas con carrito e información
def carrito(request):   
    return render(request, 'carrito.html')

def nosotros(request):
    return render(request, 'nosotros.html')

def contacto(request):
    return render(request, 'contacto.html')


