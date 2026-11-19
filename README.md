Librería Virtual — Proyecto_Pruebas

DESCRIPCIÓN

Proyecto de desarrollo web de una librería virtual, construido utilizando Python y Django. Su objetivo es ofrecer una plataforma donde los usuarios puedan consultar un catálogo de libros, visualizar sus características, explorar diferentes categorías y gestionar sus cuentas.
El sistema cuenta con una aplicación principal denominada libreria, encargada de gestionar los usuarios, libros, categorías y la estructura del carrito de compras.

FUNCIONALIDADES

Gestión de usuarios
Registro de nuevos usuarios (validación de RUT, contraseña segura y consentimiento de datos).
Inicio de sesión con nombre de usuario o correo, y cierre de sesión.
Bloqueo temporal tras 5 intentos fallidos de inicio de sesión.
Edición de datos personales desde el perfil.
Autenticación mediante Django.
Almacenamiento seguro de contraseñas mediante hash.
Visualización de perfiles de usuario.
Gestión de usuarios mediante Django Admin.

CATÁLOGO DE LIBROS

Visualización de libros disponibles en el catálogo.
Consulta de información detallada de cada libro.
Clasificación mediante categorías.
Visualización de libros destacados.
Información sobre autores y editoriales.
Gestión de precios y stock.
Soporte para portadas de libros.
Información sobre idioma y tipo de encuadernación.
ISBN único y validado (ISBN-10 o ISBN-13).

BÚSQUEDA

Buscador en la barra de navegación por título, autor o editorial (/buscar/?q=).
Mensaje "No se encontraron libros" cuando no hay coincidencias.

CARRITO DE COMPRAS (parcial en la versión alfa)

Modelos Carrito e ItemCarrito con cálculo de subtotal por libro y total del carrito.
Vista del carrito.
Nota: las operaciones de compra (agregar, quitar, pagar) se implementarán en la siguiente iteración.

ADMINISTRACIÓN

Panel administrativo de Django.
Registro y gestión de libros (con validación de precio no negativo).
Registro y gestión de categorías.
Búsqueda de libros por nombre, autor y editorial.
Filtros por categoría, idioma y encuadernación.

TECNOLOGIAS UTILIZADAS

Python como lenguaje de programación principal.
Django 6.1 como framework para el desarrollo web.
MySQL como sistema gestor de base de datos configurado.
HTML5 como estructura de las páginas web.
CSS3 para diseño y estilos de la interfaz.
JavaScript para interactividad del sitio web.
Django ORM para gestión y consultas a la base de datos.
Django Authentication para autenticación y gestión de usuarios.
Pillow como soporte para imágenes y portadas de libros.
Coverage para medir la cobertura de las pruebas.
GitHub Actions para ejecutar las pruebas automáticamente en cada push.

ESTRUCTURA DEL PROYECTO

Proyecto_Pruebas/
│
├── Proyecto_Pruebas/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── libreria/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── media/
│   └── portadas/
│
├── static/
│   ├── css/
│   ├── images/
│   └── JS/
│
├── templates/
│   ├── base.html
│   ├── 404.html
│   ├── 500.html
│   ├── buscar.html
│   ├── editar_perfil.html
│   ├── index.html
│   ├── detalle_libro.html
│   ├── filtrar_categoria.html
│   ├── login.html
│   ├── register.html
│   ├── usuario.html
│   ├── carrito.html
│   ├── contacto.html
│   ├── nosotros.html
│   └── logout.html
│
├── .github/workflows/pruebas.yml   (pipeline de pruebas)
├── logs/                          (se crea solo: seguridad.log)
├── CORRECCIONES.md                (problemas encontrados y su corrección)
├── manage.py
├── requirements.txt
└── README.md

INSTALACIÓN Y EJECUCIÓN

1. Requisitos previos

Antes de ejecutar el proyecto, debes contar con:

Python 3.12 o superior.
MySQL Server.
MySQL Workbench (opcional, para administrar la base de datos).
Visual Studio Code (recomendado).
Git (opcional).

2. Clonar el repositorio

git clone URL_DEL_REPOSITORIO
Ingresar a la carpeta:
cd Proyecto_Pruebas

3. Crear un entorno virtual

python -m venv venv

Activarlo en Windows: venv\Scripts\activate
En Linux o macOS: source venv/bin/activate

4. Instalar las dependencias

pip install -r requirements.txt

5. Configurar MySQL

Crear una base de datos en MySQL:

CREATE DATABASE libreria
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

Después, configurar las credenciales de conexión en:

Proyecto_Pruebas/settings.py

En la sección DATABASES, establecer el motor, nombre de la base de datos, usuario y contraseña correspondientes a tu instalación de MySQL.

6. Ejecutar las migraciones

python manage.py makemigrations
python manage.py migrate

7. Crear un administrador

python manage.py createsuperuser
Completar los datos solicitados por Django.

8. Ejecutar el servidor

python manage.py runserver
Abrir el navegador en: http://127.0.0.1:8000/
Para acceder al panel administrativo: http://127.0.0.1:8000/admin/

PRUEBAS

El proyecto contiene pruebas automatizadas en: libreria/tests.py
Para ejecutarlas: python manage.py test

Las pruebas están organizadas por requerimiento funcional (una clase por RF) y cada
prueba corresponde a un criterio de aceptación (CA). Total: 36 pruebas.

RF01RegistroTests        9 CA
RF02LoginTests           5 CA
RF03LogoutTests          2 CA
RF04CatalogoTests        4 CA
RF05BusquedaTests        4 CA
RF06CarritoTests         2 CA  (parcial: vista y cálculo de totales del modelo)
RF07AdministracionTests  4 CA
RF08RolesTests           3 CA
HU03EditarPerfilTests    3 CA

Ejecutar un solo RF: python manage.py test libreria.tests.RF02LoginTests

Cobertura:
coverage run --source=libreria manage.py test
coverage report --omit="*/migrations/*"

Integración continua: el archivo .github/workflows/pruebas.yml ejecuta las pruebas en GitHub
cada vez que se hace push (usa SQLite para no depender de MySQL).

El archivo CORRECCIONES.md detalla los problemas detectados por las pruebas y cómo se corrigieron.

RESPALDO DE LA BASE DE DATOS

Crear respaldo:   python manage.py dumpdata --exclude contenttypes --exclude auth.permission --indent 2 > respaldo.json
Restaurar:        python manage.py loaddata respaldo.json

MODELOS PRINCIPALES

Usuario
Almacena los datos y credenciales de los usuarios.

Libros
Contiene la información comercial y descriptiva de los libros.

Categoria
Permite clasificar los libros.

Carrito
Representa el carrito asociado a un usuario.

ItemCarrito
Representa los libros y cantidades dentro de un carrito.

SEGURIDAD (OWASP Top 10 / ISO 27001 / Ley 21.459)

A01 Control de acceso: un usuario solo puede ver y editar su propio perfil; el panel admin es solo para staff.
A02 Criptografía: contraseñas con hash PBKDF2 de Django, nunca en texto plano.
A03 Inyección: consultas mediante el ORM de Django (parametrizadas) y escape automático de HTML en las plantillas.
A05 Configuración: páginas de error propias sin detalles técnicos, cookies HttpOnly, protección CSRF y anti-clickjacking.
A07 Autenticación: validadores de contraseña de Django y bloqueo de 5 minutos tras 5 intentos fallidos.
A09 Registro y monitoreo: logins exitosos/fallidos, bloqueos y cambios de perfil en logs/seguridad.log.
Datos personales: consentimiento obligatorio al registrarse; RUT y usuario no editables.

Antes de desplegar en producción: DEBUG = False, claves fuera del repositorio y activar
SESSION_COOKIE_SECURE, CSRF_COOKIE_SECURE y SECURE_SSL_REDIRECT con HTTPS.

ESTADO DEL PROYECTO

Versión alfa (producto mínimo viable). Actualmente cuenta con la estructura principal de una librería virtual, catálogo de libros, gestión de usuarios, categorías y modelos relacionados con el carrito de compras.
Las funcionalidades pueden ampliarse progresivamente para incorporar un proceso completo de compra y otras herramientas de gestión comercial.

AUTOR

Proyecto desarrollado como iniciativa de aprendizaje y desarrollo de software utilizando Python y Django. 
Creado por Jared Briones Arellano.