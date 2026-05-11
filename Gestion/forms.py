from django import forms
from .models import Cliente, Empleado, Mesa, Plato, Orden, Factura


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["nombre", "telefono", "correo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre completo"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Teléfono"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
        }


class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ["nombre", "cargo", "telefono", "correo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre completo"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Teléfono"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
        }


class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ["numero_mesa", "capacidad", "estado_mesa"]
        widgets = {
            "numero_mesa": forms.NumberInput(attrs={"placeholder": "Número de mesa"}),
            "capacidad": forms.NumberInput(attrs={"placeholder": "Capacidad"}),
        }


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


class OrdenForm(forms.ModelForm):
    class Meta:
        model = Orden
        fields = ["cliente", "empleado", "mesa", "estado_orden"]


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
