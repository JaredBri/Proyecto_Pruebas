# Registro de correcciones guiadas por pruebas

Este documento relaciona cada problema encontrado durante las pruebas con la corrección
aplicada al código y la prueba automatizada que hoy lo verifica (`libreria/tests.py`).

| # | Problema detectado | Cómo se detectó | Corrección aplicada | Prueba que lo verifica | Norma / control |
|---|---|---|---|---|---|
| 1 | El registro se caía (error 500) con un nombre de usuario de más de 20 caracteres: el código agregaba el error a un campo inexistente (`"Usuario"`). | Prueba funcional del formulario de registro | Validación movida a `clean_usuario()` con mensaje claro | `RF01 · CA9` | ISO 25010 (fiabilidad) |
| 2 | La validación de correo duplicado nunca se ejecutaba: el método se llamaba `clean_email` y el campo es `correo`. | Revisión de código + prueba de duplicados | Renombrado a `clean_correo()` | `RF01 · CA4` | ISO 25010 (corrección funcional) |
| 3 | El formulario de registro no pedía nombre ni apellido y no validaba el RUT. | Prueba funcional del perfil (iniciales vacías) | Se agregaron los campos y la validación de RUT por módulo 11 | `RF01 · CA1`, `RF01 · CA5` | Integridad (ISO 27001) |
| 4 | Los validadores de contraseña estaban configurados pero no se aplicaban: se aceptaba `12345678`. | Prueba de seguridad del registro | `validate_password()` en `RegisterForm.clean()` | `RF01 · CA7` | OWASP A07 |
| 5 | Sin consentimiento para el tratamiento de datos personales. | Revisión normativa | Casilla obligatoria en el registro | `RF01 · CA8` | Ley 19.628 / Ley 21.719 |
| 6 | El login con credenciales incorrectas no mostraba ningún mensaje. | Prueba funcional de login | Error "Usuario o contraseña incorrectos" | `RF02 · CA2` | Usabilidad (ISO 25010) |
| 7 | No se podía iniciar sesión con el correo, aunque el RF-02 lo indica. | Trazabilidad RF-02 ↔ código | Búsqueda del usuario por correo antes de autenticar | `RF02 · CA3` | Trazabilidad |
| 8 | Sin límite de intentos de login (fuerza bruta). | Prueba de seguridad | Bloqueo de 5 minutos tras 5 intentos fallidos | `RF02 · CA4` | OWASP A07 / Ley 21.459 art. 2 |
| 9 | Los intentos de acceso no quedaban registrados. | Revisión de seguridad | Registro en `logs/seguridad.log` | `RF02 · CA5` | OWASP A09 / ISO 27001 |
| 10 | "Cerrar sesión" desde el perfil era un enlace (GET) y Django respondía 405. | Prueba manual en la web | Botón dentro de un formulario POST con CSRF | `RF03 · CA1` | — |
| 11 | `logout.html` redirigía a `/Login/` y `register.html` a `/perfil/`: ambas rutas daban 404. | Prueba manual en la web | Uso de `{% url %}` en vez de rutas escritas a mano | Prueba manual | — |
| 12 | Cualquier persona podía ver el perfil de otro usuario cambiando el id en la URL (IDOR). | Prueba de control de acceso | `@login_required` y verificación de dueño/administrador | `RF08 · CA3`, `RF03 · CA2` | OWASP A01 / ISO 27001 (confidencialidad) |
| 13 | El buscador del menú apuntaba a `#` (RF-05 no implementado). | Trazabilidad RF-05 ↔ código | Vista `buscar` por título, autor o editorial | `RF05 · CA1–CA3` | Trazabilidad |
| 14 | El admin aceptaba precios negativos. | Prueba de integridad de datos | Validación en `LibroAdminForm` | `RF07 · CA4` | ISO 27001 (integridad) |
| 15 | El botón "Editar Perfil" no hacía nada (HU-03 sin implementar). | Prueba manual en la web | Vista y formulario `editar_perfil` | `HU03 · CA1–CA3` | Trazabilidad |
| 16 | Los errores mostraban el detalle técnico de Django. | Revisión de seguridad | Páginas propias `404.html` y `500.html` | `RF04 · CA4` | OWASP A05 / ISO 27001 |
| 17 | `models.py` tenía un comentario con el usuario y la contraseña del superusuario. | Revisión de código | Comentario eliminado | Revisión de código | ISO 27001 (confidencialidad) |
| 18 | Rutas de CSS con mayúsculas (`CSS/`) que fallan en servidores Linux. | Revisión de código | Rutas en minúsculas (`css/`) | Prueba manual | Portabilidad (ISO 25010) |
| 19 | Las páginas Nosotros y Contacto estaban vacías. | Prueba manual en la web | Contenido informativo | Prueba manual | — |

## Métricas

- Pruebas automatizadas: **36** (una por criterio de aceptación).
- Cobertura: se obtiene con
  `coverage run --source=libreria manage.py test` y `coverage report --omit="*/migrations/*"`.
- Pipeline: `.github/workflows/pruebas.yml` ejecuta las pruebas y la cobertura en cada push.
