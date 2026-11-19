import logging

from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import CreateView, FormView

from .forms import RegisterForm, LoginForm, EditarPerfilForm
from .models import Libros, Categoria, Usuario

# Registro de eventos de seguridad (OWASP A09 / ISO 27001). Se guarda en logs/seguridad.log
logger = logging.getLogger('libreria.seguridad')

# Bloqueo por intentos fallidos (OWASP A07 - fuerza bruta)
MAX_INTENTOS_LOGIN = 5
MINUTOS_BLOQUEO = 5


def obtener_ip(request):
    return request.META.get('REMOTE_ADDR', 'desconocida')


# ======================================================================
# Gestión de Usuarios (RF-01, RF-02, RF-03, RF-08)
# ======================================================================
class RegisterView(CreateView):
    """RF-01: registro de nuevos usuarios."""
    form_class = RegisterForm
    template_name = 'register.html'

    def form_valid(self, form):
        usuario = form.save()
        login(self.request, usuario)
        logger.info("Registro de nuevo usuario '%s' desde IP %s", usuario.usuario, obtener_ip(self.request))
        messages.success(self.request, f"¡Bienvenido/a {usuario.usuario}! Tu cuenta fue creada correctamente.")
        return redirect('perfil', id=usuario.id)


class LoginView(FormView):
    """RF-02: inicio de sesión con usuario o correo, con bloqueo tras intentos fallidos."""
    form_class = LoginForm
    template_name = 'login.html'

    def form_valid(self, form):
        request = self.request
        identificador = form.cleaned_data.get("Usuario", '').strip()
        password = form.cleaned_data.get("password")
        ip = obtener_ip(request)
        clave_intentos = f"login_intentos:{identificador.lower()}:{ip}"
        intentos = cache.get(clave_intentos, 0)

        # 1. Si superó el máximo de intentos, no se intenta autenticar
        if intentos >= MAX_INTENTOS_LOGIN:
            logger.warning("Login BLOQUEADO para '%s' desde IP %s", identificador, ip)
            form.add_error(None, f"Demasiados intentos fallidos. Espera {MINUTOS_BLOQUEO} minutos e inténtalo de nuevo.")
            return self.form_invalid(form)

        # 2. Permite iniciar sesión con el correo: se busca el nombre de usuario asociado
        username = identificador
        if '@' in identificador:
            encontrado = Usuario.objects.filter(correo__iexact=identificador).first()
            if encontrado:
                username = encontrado.usuario

        user = authenticate(request, username=username, password=password)

        # 3. Credenciales incorrectas: se suma un intento fallido
        if user is None:
            cache.set(clave_intentos, intentos + 1, MINUTOS_BLOQUEO * 60)
            logger.warning("Login fallido para '%s' desde IP %s (intento %s)", identificador, ip, intentos + 1)
            form.add_error(None, "Usuario o contraseña incorrectos.")
            return self.form_invalid(form)

        # 4. Credenciales correctas
        cache.delete(clave_intentos)
        login(request, user)
        if not form.cleaned_data.get('remember_me'):
            request.session.set_expiry(0)  # la sesión termina al cerrar el navegador
        logger.info("Login exitoso de '%s' desde IP %s", user.usuario, ip)
        messages.success(request, f"Hola {user.usuario}, has iniciado sesión.")
        return redirect('perfil', id=user.id)

@login_required
def perfil(request, id):
    """Un usuario solo ve su propio perfil; el administrador puede ver cualquiera (RF-08)."""
    if request.user.id != id and not request.user.is_staff:
        logger.warning("Usuario '%s' intentó ver el perfil id=%s", request.user.usuario, id)
        return redirect('perfil', id=request.user.id)

    perfil_usuario = get_object_or_404(Usuario, id=id)
    return render(request, 'usuario.html', {'perfil_usuario': perfil_usuario})

@login_required
def editar_perfil(request):
    """HU: el usuario puede editar su información personal."""
    form = EditarPerfilForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        logger.info("Usuario '%s' actualizó su perfil", request.user.usuario)
        messages.success(request, "Tus datos se actualizaron correctamente.")
        return redirect('perfil', id=request.user.id)
    return render(request, 'editar_perfil.html', {'form': form})


# ======================================================================
# Navegación y Catálogo (RF-04, RF-05)
# ======================================================================
def index(request):
    # Trae TODOS los libros para la sección "Te podría gustar"
    libros_destacados = Libros.objects.all()
    # Libros marcados como destacados para el carrusel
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
    categoria = get_object_or_404(Categoria, nombre=nombre_categoria)
    libros = Libros.objects.filter(categoria=categoria)
    return render(request, 'filtrar_categoria.html', {
        'categoria': categoria,
        'libros': libros,
    })


def buscar(request):
    """RF-05: búsqueda de libros por título, autor o editorial."""
    q = request.GET.get('q', '').strip()
    libros = Libros.objects.none()
    if q:
        libros = Libros.objects.filter(
            Q(nombre__icontains=q) | Q(autor__icontains=q) | Q(editorial__icontains=q)
        )
    return render(request, 'buscar.html', {'q': q, 'libros': libros})


# ======================================================================
# Carrito (RF-06, parcial en la versión alfa) e información
# ======================================================================
def carrito(request):
    return render(request, 'carrito.html')


def nosotros(request):
    return render(request, 'nosotros.html')


def contacto(request):
    return render(request, 'contacto.html')
