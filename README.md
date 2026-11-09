Librería Virtual — Proyecto_Pruebas

DESCRIPCIÓN

Proyecto de desarrollo web de una librería virtual, construido utilizando Python y Django. Su objetivo es ofrecer una plataforma donde los usuarios puedan consultar un catálogo de libros, visualizar sus características, explorar diferentes categorías y gestionar sus cuentas.
El sistema cuenta con una aplicación principal denominada libreria, encargada de gestionar los usuarios, libros, categorías y la estructura del carrito de compras.

FUNCIONALIDADES

Gestión de usuarios
Registro de nuevos usuarios.
Inicio y cierre de sesión.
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

CARRITO DE COMPRAS

Modelos para representar los carritos de los usuarios.
Registro de artículos asociados a cada carrito.
Almacenamiento de cantidades.
Cálculo de subtotales por artículo(En desarrollo).
Nota: la estructura de datos del carrito está implementada, pero las operaciones completas de compra todavía requieren desarrollo.

ADMINISTRACIÓN

Panel administrativo de Django.
Registro y gestión de libros.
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

Las pruebas contemplan: 
Creación de usuarios y verificación del hash de contraseñas.
Creación de libros y categorías.
Asociación de libros con categorías.
Creación de carritos y artículos. (En desarrollo)
Verificación de cantidades y subtotales.(En desarrollo)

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

SEGURIDAD

Las contraseñas se almacenan mediante los mecanismos de hash de Django.
La autenticación se gestiona mediante el sistema de usuarios de Django.
El proyecto debe configurarse con DEBUG = False antes de desplegarse en producción.
Las credenciales de base de datos y la clave secreta deben mantenerse fuera del repositorio público.

ESTADO DEL PROYECTO

Proyecto en desarrollo. Actualmente cuenta con la estructura principal de una librería virtual, catálogo de libros, gestión de usuarios, categorías y modelos relacionados con el carrito de compras.
Las funcionalidades pueden ampliarse progresivamente para incorporar un proceso completo de compra y otras herramientas de gestión comercial.

AUTOR

Proyecto desarrollado como iniciativa de aprendizaje y desarrollo de software utilizando Python y Django. 
Creado por Jared Briones Arellano.