from django.test import TestCase
from libreria.models import Usuario, Categoria, Libros, Carrito, ItemCarrito

class LibreriaVirtualTestCase(TestCase):
    def setUp(self):
        # 1. Crear usuario de prueba
        self.usuario = Usuario.objects.create_user(
            correo="test@libreria.com",
            usuario="testuser",
            password="Password123*",
            nombre="Jared",
            apellido="Briones",
            rut="12345678-9"
        )
        
        # 2. Crea categoría y libro de prueba
        self.categoria = Categoria.objects.create(nombre="Fantasía")
        
        self.libro = Libros.objects.create(
            nombre="Shadow Slave",
            autor="Guiltythree",
            precio=15000,
            stock=10
        )
        self.libro.categoria.set([self.categoria])

    def test_01_usuario_creacion_y_hashing(self):
        """Verifica la creación del usuario y que la contraseña esté cifrada"""
        self.assertEqual(self.usuario.correo, "test@libreria.com")
        self.assertTrue(self.usuario.check_password("Password123*"))
        self.assertFalse(self.usuario.admin)

    def test_02_catalogo_libro_y_categoria(self):
        """Verifica la correcta creación e integridad del catálogo de libros"""
        self.assertEqual(self.libro.nombre, "Shadow Slave")
        self.assertTrue(self.libro.categoria.filter(nombre="Fantasía").exists())
        self.assertEqual(self.libro.precio, 15000)

    def test_03_transaccion_carrito_compras(self):
        """Verifica la adición de items al carrito y cálculo de subtotales"""
        carrito = Carrito.objects.create(usuario=self.usuario)
        item = ItemCarrito.objects.create(
            carrito=carrito,
            libro=self.libro,
            cantidad=2
        )
        # Verificación directa mediante consulta a ItemCarrito
        total_items = ItemCarrito.objects.filter(carrito=carrito).count()
        self.assertEqual(total_items, 1)
        self.assertEqual(item.cantidad, 2)
        self.assertEqual(item.libro.precio * item.cantidad, 30000)