from django.db import models
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import (BaseUserManager, AbstractBaseUser, PermissionsMixin)

class UserManager(BaseUserManager):
    def create_user(self, correo,usuario, password=None,fecha_nacimiento=None,nombre=None,apellido=None,rut=None, **extra_fields):
        if not correo:
            raise ValueError('deben tener correos')
        if not usuario:
            raise ValueError('Deben tener nombres de usuario')
        user = self.model(
            correo=self.normalize_email(correo),  
            usuario=usuario,
            nombre=nombre,
            apellido=apellido,
            rut=rut,
            fecha_nacimiento=fecha_nacimiento,
            **extra_fields
            
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, correo,usuario, password=None, fecha_nacimiento=None,nombre=None,apellido=None,rut=None, **extra_fields):
        
        extra_fields.setdefault('admin', True)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('El superusuario debe tener is_staff=True')

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('El superusuario debe tener is_superuser=True')
        
        return self.create_user(
            correo=correo,
            usuario=usuario,
            password=password,
            fecha_nacimiento=fecha_nacimiento,
            nombre=nombre,
            apellido=apellido,
            rut=rut,
            **extra_fields
        )
    
class Usuario(AbstractBaseUser, PermissionsMixin):
    nombre = models.CharField(verbose_name='Nombre',max_length=30,)
    apellido = models.CharField(verbose_name='Apellido',max_length=30,)
    rut = models.CharField(verbose_name='RUT',max_length=12,unique=True,)
    correo = models.EmailField(verbose_name='Correo electronico',max_length=70,unique=True,)
    usuario = models.CharField(verbose_name='Nombre de usuario',max_length=50,unique=True,)
    fecha_nacimiento = models.DateField(verbose_name='Fecha de nacimiento',null=True,blank=True,)
    admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True) 

    USERNAME_FIELD = 'usuario'
    REQUIRED_FIELDS = ['correo','rut', 'nombre', 'apellido']

    def get_full_name(self):
        return self.correo

    def get_short_name(self):
        return self.correo

    @property
    def is_admin(self):
        "El usuario es un administrador?"
        return self.admin
    
    objects = UserManager()
    
    def __str__(self):
        return self.usuario
    
class Carrito(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    completado = models.BooleanField(default=False)

    def __str__(self):
        return f"Carrito {self.id} - Usuario: {self.usuario}"

    # total a pagar del carrito (suma de subtotales)
    def total(self):
        return sum(item.subtotal() for item in self.items.select_related('libro'))

    # cantidad de libros (unidades) en el carrito
    def cantidad_items(self):
        return sum(item.cantidad for item in self.items.all())

class Categoria(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

class Libros(models.Model):
    TIPOS_ENCUADERNADO = [
        ('TAPA_DURA', 'Tapa Dura'),
        ('TAPA_BLANDA', 'Tapa Blanda'),
        ('EBOOK', 'Digital / E-book'),
    ]
    IDIOMA = [
        ('ESPAÑOL', 'Español'),
        ('ENGLISH', 'English'),
    ]
    nombre = models.CharField(max_length=50, verbose_name="Titulo del Libro")
    autor = models.CharField(max_length=50)
    editorial = models.CharField(max_length=50)
    encuadernado = models.CharField(max_length=50, choices=TIPOS_ENCUADERNADO, default='TAPA_BLANDA')
    idioma = models.CharField(max_length=50, choices=IDIOMA, default='ESPAÑOL')

    # Gestión Comercial
    precio = models.IntegerField(verbose_name="Precio (CLP)")
    stock = models.PositiveIntegerField(default=0)
    destacado = models.BooleanField(default=False, help_text="Marcar para mostrar en 'te podria gustar' o carrusel")

    # Imagenes
    portada = models.ImageField(upload_to='portadas/', null=True, blank=True)

    # Descripciones
    descripcion_corta = models.CharField(max_length=255, help_text="resumen breve para tarjeta y detalle")
    descripcion_larga = models.TextField(help_text="sinopsis completa para pagina detalle")

    # caterización
    categoria = models.ManyToManyField(Categoria, blank=True)

    # fechas
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.autor}"

class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name='items')
    libro = models.ForeignKey(Libros, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.cantidad} x {self.libro.nombre}"

    # subtotal de libro específico
    def subtotal(self):
        return self.libro.precio * self.cantidad