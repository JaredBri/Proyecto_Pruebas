from django import forms
from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError

from .models import Usuario, Libros


def rut_es_valido(rut):
    """Valida un RUT chileno con el algoritmo de módulo 11. Acepta '12.345.678-5' o '12345678-5'."""
    rut = rut.replace('.', '').replace('-', '').upper()
    if len(rut) < 2 or not rut[:-1].isdigit():
        return False
    cuerpo, dv = rut[:-1], rut[-1]
    suma, factor = 0, 2
    for digito in reversed(cuerpo):
        suma += int(digito) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - (suma % 11)
    dv_esperado = '0' if resto == 11 else 'K' if resto == 10 else str(resto)
    return dv == dv_esperado


# ----------------------------------------------------------------------
# RF-01 Registro
# ----------------------------------------------------------------------
class RegisterForm(forms.ModelForm):
    password = forms.CharField(label='', widget=forms.PasswordInput(attrs={'placeholder': 'Contraseña (mínimo 8 caracteres)'}))
    password_2 = forms.CharField(label='', widget=forms.PasswordInput(attrs={'placeholder': 'Confirmar contraseña'}))
    # Consentimiento para el tratamiento de datos personales (Ley 19.628 / Ley 21.719)
    acepta_datos = forms.BooleanField(
        required=True,
        label='Acepto el tratamiento de mis datos personales para gestionar mi cuenta',
        error_messages={'required': 'Debes aceptar el tratamiento de tus datos para registrarte.'},
    )

    class Meta:
        model = Usuario
        fields = ['usuario', 'nombre', 'apellido', 'correo', 'rut']
        labels = {'usuario': '', 'nombre': '', 'apellido': '', 'correo': '', 'rut': ''}
        widgets = {
            'usuario': forms.TextInput(attrs={'placeholder': 'Nombre de usuario'}),
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre'}),
            'apellido': forms.TextInput(attrs={'placeholder': 'Apellido'}),
            'correo': forms.EmailInput(attrs={'placeholder': 'Correo electrónico'}),
            'rut': forms.TextInput(attrs={'placeholder': 'RUT (ej: 12.345.678-5)'}),
        }

    def clean_usuario(self):
        usuario = self.cleaned_data.get('usuario', '')
        if len(usuario) > 20:
            raise ValidationError("El nombre de usuario no puede superar los 20 caracteres.")
        return usuario

    def clean_correo(self):
        correo = self.cleaned_data.get('correo', '').lower()
        if Usuario.objects.filter(correo__iexact=correo).exists():
            raise ValidationError("El correo ya está en uso.")
        return correo

    def clean_rut(self):
        rut = self.cleaned_data.get('rut', '').replace('.', '').upper()
        if not rut_es_valido(rut):
            raise ValidationError("El RUT ingresado no es válido.")
        return rut  # se guarda normalizado: 12345678-5

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password") or ''
        password_2 = cleaned_data.get("password_2") or ''

        if len(password) < 8:
            self.add_error("password", "La contraseña debe tener al menos 8 caracteres.")
        elif password != password_2:
            self.add_error("password_2", "Las contraseñas no coinciden.")
        else:
            # OWASP A07: aplica los validadores de AUTH_PASSWORD_VALIDATORS
            # (contraseñas comunes, solo numéricas o parecidas a los datos del usuario)
            usuario_temporal = Usuario(
                usuario=cleaned_data.get('usuario', ''), correo=cleaned_data.get('correo', ''),
                nombre=cleaned_data.get('nombre', ''), apellido=cleaned_data.get('apellido', ''),
            )
            try:
                password_validation.validate_password(password, user=usuario_temporal)
            except ValidationError as error:
                self.add_error("password", error)
        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.set_password(self.cleaned_data["password"])  # se guarda con hash, nunca en texto plano
        if commit:
            usuario.save()
        return usuario


# ----------------------------------------------------------------------
# RF-02 Inicio de sesión
# ----------------------------------------------------------------------
class LoginForm(forms.Form):
    Usuario = forms.CharField(label='', max_length=70, widget=forms.TextInput(attrs={'placeholder': 'Usuario o correo'}))
    password = forms.CharField(label='', max_length=63, widget=forms.PasswordInput(attrs={'placeholder': 'Ingrese su contraseña'}))
    remember_me = forms.BooleanField(label='Recordar sesión', required=False)


# ----------------------------------------------------------------------
# HU: "Como usuario, quiero ver y editar mi información en la página de usuario"
# ----------------------------------------------------------------------
class EditarPerfilForm(forms.ModelForm):
    """El usuario y el RUT no se editan porque identifican a la persona."""

    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'correo', 'fecha_nacimiento']
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def clean_correo(self):
        correo = self.cleaned_data.get('correo', '').lower()
        if Usuario.objects.filter(correo__iexact=correo).exclude(pk=self.instance.pk).exists():
            raise ValidationError("El correo ya está en uso.")
        return correo


# ----------------------------------------------------------------------
# RF-07 Panel de administración: validación de integridad del catálogo
# ----------------------------------------------------------------------
class LibroAdminForm(forms.ModelForm):
    class Meta:
        model = Libros
        fields = '__all__'

    def clean_precio(self):
        precio = self.cleaned_data.get('precio')
        if precio is not None and precio < 0:
            raise ValidationError("El precio no puede ser negativo.")
        return precio
