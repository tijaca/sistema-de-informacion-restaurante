from django.db.models.signals import post_save
from django.dispatch import receiver
from decimal import Decimal
from .models import Orden, Factura

# Por defecto asumimos impuesto 19% (ajustable)
TAX_RATE = Decimal("0.19")


@receiver(post_save, sender=Orden)
def crear_factura_si_facturada(sender, instance: Orden, created, **kwargs):
    # Solo crear factura cuando la orden se marque como 'Facturada'
    try:
        if instance.estado_orden == "Facturada":
            # Si ya existe factura asociada, no hacer nada
            if hasattr(instance, "factura"):
                return

            # Usar el subtotal real de la orden (sin IVA) para calcular impuesto
            subtotal = instance.subtotal or Decimal("0.00")
            impuesto = (subtotal * TAX_RATE).quantize(Decimal("0.01"))
            total_factura = (subtotal + impuesto).quantize(Decimal("0.01"))

            # Usar el método de pago indicado en la orden si existe
            metodo = getattr(instance, "metodo_pago", None) or "Efectivo"
            Factura.objects.create(
                orden=instance,
                subtotal=subtotal,
                impuesto=impuesto,
                total_factura=total_factura,
                metodo_pago=metodo,
            )
    except Exception:
        # Evitar que errores en la creación de factura impidan la operación sobre la orden
        pass
