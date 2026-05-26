import re

from django import forms
from django.core.exceptions import ValidationError
from .models import Cliente, Empleado, Mesa, Plato, Orden, Factura, DetalleOrden
from django.contrib.auth.models import User, Group
from django.contrib.auth.password_validation import validate_password
from django import forms as django_forms

NAME_REGEX = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$")


def validar_texto(texto):
    return bool(texto and NAME_REGEX.match(texto.strip()))


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["nombre", "telefono", "correo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre completo"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Teléfono"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get("nombre")
        if not validar_texto(nombre):
            raise forms.ValidationError(
                "El nombre solo debe contener letras y espacios."
            )
        return nombre

    def clean_telefono(self):
        telefono = self.cleaned_data.get("telefono")
        if telefono:
            # permitir solo dígitos
            if not telefono.isdigit():
                raise forms.ValidationError("El teléfono solo debe contener números.")
        return telefono


class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ["nombre", "cargo", "telefono", "correo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre completo"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Teléfono"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get("nombre")
        if not validar_texto(nombre):
            raise forms.ValidationError(
                "El nombre solo debe contener letras y espacios."
            )
        return nombre

    def clean_telefono(self):
        telefono = self.cleaned_data.get("telefono")
        if telefono:
            if not telefono.isdigit():
                raise forms.ValidationError("El teléfono solo debe contener números.")
        return telefono


class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ["numero_mesa", "capacidad", "estado_mesa"]
        widgets = {
            "numero_mesa": forms.NumberInput(
                attrs={"placeholder": "Número de mesa", "min": 1, "max": 10}
            ),
            "capacidad": forms.NumberInput(attrs={"placeholder": "Capacidad"}),
        }

    def clean_numero_mesa(self):
        numero_mesa = self.cleaned_data.get("numero_mesa")
        if numero_mesa is not None and (numero_mesa < 1 or numero_mesa > 10):
            raise forms.ValidationError("El número de mesa debe estar entre 1 y 10.")
        return numero_mesa

    def clean(self):
        cleaned_data = super().clean()
        if not self.instance.pk and Mesa.objects.count() >= 10:
            raise forms.ValidationError(
                "No se pueden crear más de 10 mesas. El límite de mesas es 10."
            )
        return cleaned_data


class PlatoForm(forms.ModelForm):
    class Meta:
        model = Plato
        fields = ["nombre_plato", "descripcion", "precio", "categoria", "disponible"]
        widgets = {
            "nombre_plato": forms.TextInput(attrs={"placeholder": "Nombre del plato"}),
            "descripcion": forms.Textarea(
                attrs={"placeholder": "Descripción", "rows": 3}
            ),
            "precio": forms.NumberInput(
                attrs={"step": "0.01", "placeholder": "Precio"}
            ),
            "categoria": forms.TextInput(attrs={"placeholder": "Categoría"}),
        }

    def clean_nombre_plato(self):
        nombre_plato = self.cleaned_data.get("nombre_plato")
        if not validar_texto(nombre_plato):
            raise forms.ValidationError(
                "El nombre del plato solo debe contener letras y espacios."
            )
        return nombre_plato


class OrdenForm(forms.ModelForm):
    class Meta:
        model = Orden
        fields = ["cliente", "empleado", "mesa", "estado_orden", "metodo_pago"]
        widgets = {
            "metodo_pago": forms.Select(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        disponible = Mesa.objects.filter(estado_mesa="Disponible")
        if self.instance and self.instance.pk and self.instance.mesa:
            disponible = disponible | Mesa.objects.filter(pk=self.instance.mesa.pk)
        self.fields["mesa"].queryset = disponible


class DetalleOrdenForm(forms.ModelForm):
    class Meta:
        model = DetalleOrden
        fields = ["plato", "cantidad"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        platos = Plato.objects.filter(disponible=True)
        if self.instance and self.instance.pk and self.instance.plato:
            platos = platos | Plato.objects.filter(pk=self.instance.plato.pk)
        self.fields["plato"].queryset = platos

    def clean_plato(self):
        plato = self.cleaned_data.get("plato")
        if plato and not plato.disponible:
            raise ValidationError(
                "Este plato no está disponible y no puede ser seleccionado."
            )
        return plato


class FacturaForm(forms.ModelForm):
    class Meta:
        model = Factura
        fields = ["orden", "subtotal", "impuesto", "total_factura", "metodo_pago"]

    def clean_orden(self):
        orden = self.cleaned_data.get("orden")
        if orden:
            factura_actual = getattr(self.instance, "pk", None)
            factura_existente = Factura.objects.filter(orden=orden)
            if factura_actual:
                factura_existente = factura_existente.exclude(pk=factura_actual)
            if factura_existente.exists():
                raise forms.ValidationError(
                    "Esta orden ya tiene una factura registrada."
                )
        return orden


class UserForm(django_forms.ModelForm):
    password = django_forms.CharField(
        widget=django_forms.PasswordInput, required=True, label="Contraseña"
    )
    password_confirm = django_forms.CharField(
        widget=django_forms.PasswordInput, required=True, label="Confirmar contraseña"
    )
    groups = django_forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(), required=False
    )

    class Meta:
        model = User
        fields = ["username", "email", "password", "password_confirm", "is_active", "is_staff", "groups"]

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username=username).exists():
            raise ValidationError("El nombre de usuario ya existe.")
        return username

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password")
        p2 = cleaned.get("password_confirm")
        if p1 and p2 and p1 != p2:
            raise ValidationError("Las contraseñas no coinciden.")
        if p1:
            try:
                validate_password(p1)
            except Exception as e:
                raise ValidationError(e)
        return cleaned


class UserEditForm(django_forms.ModelForm):
    password = django_forms.CharField(
        widget=django_forms.PasswordInput, required=False, label="Contraseña (dejar en blanco para mantener)"
    )
    groups = django_forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(), required=False
    )

    class Meta:
        model = User
        fields = ["username", "email", "password", "is_active", "is_staff", "groups"]

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username=username).exclude(pk=self.instance.pk).exists():
            raise ValidationError("El nombre de usuario ya existe.")
        return username

