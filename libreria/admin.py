from django.contrib import admin
from django.utils.html import format_html
from .forms import LibroAdminForm
from .models import Categoria, Libros, Usuario

@admin.register(Libros)
class LibrosAdmin(admin.ModelAdmin):
    form = LibroAdminForm  # valida que el precio no sea negativo
    # Agregamos 'boton_editar' al final de la lista
    list_display = ('nombre', 'autor', 'editorial', 'precio', 'idioma', 'boton_editar')
    search_fields = ('nombre', 'autor', 'editorial')
    list_filter = ('categoria', 'idioma', 'encuadernado')
    filter_horizontal = ('categoria',)

    # Columna personalizada con el botón de editar
    @admin.display(description='Acción')
    def boton_editar(self, obj):
        return format_html('<a class="button" href="{}/">✏️Editar</a>', obj.id)

admin.site.register(Categoria)
admin.site.register(Usuario)
