"""
Pruebas de la Librería Virtual (versión alfa - MVP).

Cada clase corresponde a un Requerimiento Funcional (RF) o Historia de Usuario (HU)
y cada prueba a un Criterio de Aceptación (CA). Así se mantiene la trazabilidad:

    Historia de Usuario -> Caso de Uso -> RF -> Criterio de Aceptación -> Prueba

Ejecutar todas:            python manage.py test
Ejecutar un RF concreto:   python manage.py test libreria.tests.RF01RegistroTests
Medir cobertura:           coverage run --source=libreria manage.py test
                           coverage report --omit="*/migrations/*"
"""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from libreria.forms import rut_es_valido, LibroAdminForm
from libreria.models import Usuario, Categoria, Libros, Carrito, ItemCarrito


class BaseLibreriaTest(TestCase):
    """Datos comunes para todas las pruebas."""

    def setUp(self):
        cache.clear()  # reinicia el contador de intentos de login entre pruebas
        self.password = "Password123*"
        self.usuario = Usuario.objects.create_user(
            correo="test@libreria.com", usuario="testuser", password=self.password,
            nombre="Jared", apellido="Briones", rut="12345678-5",
        )
        self.admin = Usuario.objects.create_superuser(
            correo="admin@libreria.com", usuario="admin", password=self.password,
            nombre="Admin", apellido="Libreria", rut="11111111-1",
        )
        self.categoria = Categoria.objects.create(nombre="Fantasía")
        self.libro = Libros.objects.create(
            nombre="Shadow Slave", autor="Guiltythree", editorial="Webnovel",
            precio=15000, stock=3,
            descripcion_corta="Novela de fantasía", descripcion_larga="Sinopsis completa",
        )
        self.libro.categoria.set([self.categoria])
        self.libro_2 = Libros.objects.create(
            nombre="Nacidos de la Bruma", autor="Brandon Sanderson", editorial="Nova",
            precio=20000, stock=0,
            descripcion_corta="Fantasía épica", descripcion_larga="Sinopsis",
        )

    def iniciar_sesion(self, usuario="testuser"):
        self.client.login(username=usuario, password=self.password)


# ----------------------------------------------------------------------
# RF-01 Registro de usuarios  (CU: Crear Usuario)
# ----------------------------------------------------------------------
class RF01RegistroTests(BaseLibreriaTest):
    url = reverse('register')

    def datos(self, **cambios):
        datos = {
            'usuario': 'nuevo', 'nombre': 'Ana', 'apellido': 'Pérez',
            'correo': 'ana@correo.cl', 'rut': '9.876.543-3',
            'password': 'LibroCafe2026!', 'password_2': 'LibroCafe2026!',
            'acepta_datos': 'on',
        }
        datos.update(cambios)
        return datos

    def test_CA1_registro_valido_crea_usuario_e_inicia_sesion(self):
        r = self.client.post(self.url, self.datos())
        nuevo = Usuario.objects.get(usuario='nuevo')
        self.assertRedirects(r, reverse('perfil', args=[nuevo.id]))
        self.assertEqual(int(self.client.session['_auth_user_id']), nuevo.id)

    def test_CA2_contrasena_menor_a_8_caracteres_es_rechazada(self):
        r = self.client.post(self.url, self.datos(password='123', password_2='123'))
        self.assertContains(r, "al menos 8 caracteres")
        self.assertFalse(Usuario.objects.filter(usuario='nuevo').exists())

    def test_CA3_contrasenas_distintas_son_rechazadas(self):
        r = self.client.post(self.url, self.datos(password_2='OtraClave2026!'))
        self.assertContains(r, "no coinciden")
        self.assertFalse(Usuario.objects.filter(usuario='nuevo').exists())

    def test_CA4_usuario_o_correo_duplicado_es_rechazado(self):
        self.client.post(self.url, self.datos(usuario='testuser'))
        self.client.post(self.url, self.datos(correo='test@libreria.com'))
        self.assertEqual(Usuario.objects.count(), 2)  # solo los creados en setUp

    def test_CA5_rut_invalido_es_rechazado(self):
        r = self.client.post(self.url, self.datos(rut='12.345.678-9'))
        self.assertContains(r, "RUT ingresado no es válido")
        self.assertTrue(rut_es_valido('12.345.678-5'))

    def test_CA6_contrasena_se_guarda_con_hash(self):
        self.client.post(self.url, self.datos())
        nuevo = Usuario.objects.get(usuario='nuevo')
        self.assertNotEqual(nuevo.password, 'LibroCafe2026!')
        self.assertTrue(nuevo.check_password('LibroCafe2026!'))

    def test_CA7_contrasena_comun_o_solo_numerica_es_rechazada(self):
        self.client.post(self.url, self.datos(password='12345678', password_2='12345678'))
        self.assertFalse(Usuario.objects.filter(usuario='nuevo').exists())

    def test_CA8_consentimiento_de_datos_es_obligatorio(self):
        datos = self.datos()
        del datos['acepta_datos']
        r = self.client.post(self.url, datos)
        self.assertContains(r, "Debes aceptar el tratamiento de tus datos")
        self.assertFalse(Usuario.objects.filter(usuario='nuevo').exists())

    def test_CA9_usuario_de_mas_de_20_caracteres_es_rechazado_sin_error(self):
        # Antes esta entrada provocaba un error 500 (add_error sobre un campo inexistente)
        r = self.client.post(self.url, self.datos(usuario='u' * 25))
        self.assertContains(r, "no puede superar los 20 caracteres")


# ----------------------------------------------------------------------
# RF-02 Inicio de sesión  (CU: Iniciar Sesión)
# ----------------------------------------------------------------------
class RF02LoginTests(BaseLibreriaTest):
    url = reverse('login')

    def test_CA1_credenciales_validas_redirigen_al_perfil(self):
        r = self.client.post(self.url, {'Usuario': 'testuser', 'password': self.password})
        self.assertRedirects(r, reverse('perfil', args=[self.usuario.id]))

    def test_CA2_credenciales_invalidas_muestran_error(self):
        r = self.client.post(self.url, {'Usuario': 'testuser', 'password': 'incorrecta'})
        self.assertContains(r, "Usuario o contraseña incorrectos")
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_CA3_iniciar_sesion_con_correo(self):
        r = self.client.post(self.url, {'Usuario': 'test@libreria.com', 'password': self.password})
        self.assertRedirects(r, reverse('perfil', args=[self.usuario.id]))

    def test_CA4_bloqueo_tras_5_intentos_fallidos(self):
        for _ in range(5):
            self.client.post(self.url, {'Usuario': 'testuser', 'password': 'incorrecta'})
        # incluso con la contraseña correcta, queda bloqueado
        r = self.client.post(self.url, {'Usuario': 'testuser', 'password': self.password})
        self.assertContains(r, "Demasiados intentos fallidos")
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_CA5_intento_fallido_queda_registrado_en_el_log(self):
        with self.assertLogs('libreria.seguridad', level='WARNING') as logs:
            self.client.post(self.url, {'Usuario': 'testuser', 'password': 'incorrecta'})
        self.assertIn("Login fallido para 'testuser'", logs.output[0])


# ----------------------------------------------------------------------
# RF-03 Cierre de sesión
# ----------------------------------------------------------------------
class RF03LogoutTests(BaseLibreriaTest):
    def test_CA1_cerrar_sesion_elimina_la_sesion(self):
        self.iniciar_sesion()
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_CA2_tras_cerrar_sesion_el_perfil_exige_login(self):
        self.iniciar_sesion()
        self.client.post(reverse('logout'))
        r = self.client.get(reverse('perfil', args=[self.usuario.id]))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse('login'), r.url)


# ----------------------------------------------------------------------
# RF-04 Navegación y catálogo
# ----------------------------------------------------------------------
class RF04CatalogoTests(BaseLibreriaTest):
    def test_CA1_inicio_muestra_los_libros_del_catalogo(self):
        r = self.client.get(reverse('index'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Shadow Slave")

    def test_CA2_detalle_muestra_precio_y_stock(self):
        r = self.client.get(reverse('detalle_libro', args=[self.libro.id]))
        self.assertContains(r, "15000")
        self.assertContains(r, "3 disponible(s)")

    def test_CA3_libro_inexistente_responde_404(self):
        r = self.client.get(reverse('detalle_libro', args=[9999]))
        self.assertEqual(r.status_code, 404)

    def test_CA4_error_404_muestra_pagina_propia_sin_detalles_tecnicos(self):
        r = self.client.get('/pagina-que-no-existe/')
        self.assertContains(r, "Página no encontrada", status_code=404)


# ----------------------------------------------------------------------
# RF-05 Búsqueda y filtrado  (CU: Buscar Libros)
# ----------------------------------------------------------------------
class RF05BusquedaTests(BaseLibreriaTest):
    def test_CA1_buscar_por_titulo(self):
        r = self.client.get(reverse('buscar'), {'q': 'shadow'})
        self.assertContains(r, "Shadow Slave")
        self.assertNotContains(r, "Nacidos de la Bruma")

    def test_CA2_buscar_por_autor(self):
        r = self.client.get(reverse('buscar'), {'q': 'Sanderson'})
        self.assertContains(r, "Nacidos de la Bruma")

    def test_CA3_sin_coincidencias_muestra_mensaje(self):
        r = self.client.get(reverse('buscar'), {'q': 'zzzz'})
        self.assertContains(r, "No se encontraron libros")

    def test_CA4_filtrar_por_categoria(self):
        r = self.client.get(reverse('filtrar_categoria', args=['Fantasía']))
        self.assertContains(r, "Shadow Slave")
        self.assertNotContains(r, "Nacidos de la Bruma")


# ----------------------------------------------------------------------
# RF-06 Carrito (PARCIAL en la versión alfa: modelos + vista)
# ----------------------------------------------------------------------
class RF06CarritoTests(BaseLibreriaTest):
    def test_CA1_pagina_del_carrito_esta_disponible(self):
        r = self.client.get(reverse('carrito'))
        self.assertContains(r, "Tu Carrito de Compras")

    def test_CA2_modelo_calcula_subtotal_y_total(self):
        carrito = Carrito.objects.create(usuario=self.usuario)
        item_1 = ItemCarrito.objects.create(carrito=carrito, libro=self.libro, cantidad=2)    # 30000
        ItemCarrito.objects.create(carrito=carrito, libro=self.libro_2, cantidad=1)           # 20000
        self.assertEqual(item_1.subtotal(), 30000)
        self.assertEqual(carrito.total(), 50000)
        self.assertEqual(carrito.cantidad_items(), 3)


# ----------------------------------------------------------------------
# RF-07 Panel de administración  (CU: Añadir / Modificar / Eliminar Libro)
# ----------------------------------------------------------------------
class RF07AdministracionTests(BaseLibreriaTest):
    def datos_libro(self, **cambios):
        datos = {
            'nombre': 'Libro nuevo', 'autor': 'Autor', 'editorial': 'Editorial',
            'encuadernado': 'TAPA_BLANDA', 'idioma': 'ESPAÑOL', 'precio': 10000, 'stock': 5,
            'descripcion_corta': 'Corta', 'descripcion_larga': 'Larga',
        }
        datos.update(cambios)
        return datos

    def test_CA1_administrador_accede_a_gestion_de_libros(self):
        self.iniciar_sesion('admin')
        self.assertEqual(self.client.get('/admin/libreria/libros/').status_code, 200)
        self.assertEqual(self.client.get('/admin/libreria/libros/add/').status_code, 200)

    def test_CA2_usuario_comun_no_accede_al_panel(self):
        self.iniciar_sesion()
        r = self.client.get('/admin/libreria/libros/add/')
        self.assertEqual(r.status_code, 302)

    def test_CA3_cambios_del_admin_se_reflejan_en_la_web(self):
        self.libro.precio = 9990
        self.libro.save()
        r = self.client.get(reverse('detalle_libro', args=[self.libro.id]))
        self.assertContains(r, "9990")

    def test_CA4_precio_negativo_es_rechazado(self):
        self.assertTrue(LibroAdminForm(data=self.datos_libro()).is_valid())
        form = LibroAdminForm(data=self.datos_libro(precio=-5000))
        self.assertFalse(form.is_valid())
        self.assertIn('precio', form.errors)


# ----------------------------------------------------------------------
# RF-08 Diferenciación de roles
# ----------------------------------------------------------------------
class RF08RolesTests(BaseLibreriaTest):
    def test_CA1_admin_ve_acceso_a_administracion(self):
        self.iniciar_sesion('admin')
        self.assertContains(self.client.get(reverse('index')), "Ir a Administración")

    def test_CA2_cliente_no_ve_acceso_a_administracion(self):
        self.iniciar_sesion()
        self.assertNotContains(self.client.get(reverse('index')), "Ir a Administración")

    def test_CA3_cliente_no_puede_ver_perfil_ajeno(self):
        self.iniciar_sesion()
        r = self.client.get(reverse('perfil', args=[self.admin.id]))
        self.assertRedirects(r, reverse('perfil', args=[self.usuario.id]))


# ----------------------------------------------------------------------
# HU-03 "Como usuario, quiero ver y editar mi información en la página de usuario"
# ----------------------------------------------------------------------
class HU03EditarPerfilTests(BaseLibreriaTest):
    url = reverse('editar_perfil')

    def test_CA1_usuario_edita_sus_datos(self):
        self.iniciar_sesion()
        r = self.client.post(self.url, {'nombre': 'Jared A.', 'apellido': 'Briones', 'correo': 'nuevo@libreria.com'})
        self.assertRedirects(r, reverse('perfil', args=[self.usuario.id]))
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nombre, 'Jared A.')
        self.assertEqual(self.usuario.correo, 'nuevo@libreria.com')

    def test_CA2_no_puede_usar_el_correo_de_otro_usuario(self):
        self.iniciar_sesion()
        r = self.client.post(self.url, {'nombre': 'Jared', 'apellido': 'Briones', 'correo': 'admin@libreria.com'})
        self.assertContains(r, "ya está en uso")

    def test_CA3_editar_perfil_requiere_sesion(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse('login'), r.url)
