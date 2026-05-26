from decimal import Decimal
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils.translation import gettext_lazy as _


class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    correo = models.EmailField(unique=True, blank=True, null=True)

    class Meta:
        db_table = "Cliente"

    def __str__(self):
        return self.nombre


class Empleado(models.Model):
    CARGOS = [
        ("Mesero", "Mesero"),
        ("Mesera", "Mesera"),
        ("Cajero", "Cajero"),
        ("Cajera", "Cajera"),
        ("Administrador", "Administrador"),
    ]

    nombre = models.CharField(max_length=100)
    cargo = models.CharField(max_length=50, choices=CARGOS)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    correo = models.EmailField(unique=True, blank=True, null=True)

    class Meta:
        db_table = "Empleado"

    def __str__(self):
        return f"{self.nombre} - {self.cargo}"


class Mesa(models.Model):
    ESTADOS_MESA = [
        ("Disponible", "Disponible"),
        ("Ocupada", "Ocupada"),
        ("Reservada", "Reservada"),
    ]

    numero_mesa = models.PositiveIntegerField(
        unique=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    capacidad = models.PositiveIntegerField()
    estado_mesa = models.CharField(
        max_length=20, choices=ESTADOS_MESA, default="Disponible"
    )

    class Meta:
        db_table = "Mesa"

    def __str__(self):
        return f"Mesa {self.numero_mesa}"


class Plato(models.Model):
    nombre_plato = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    categoria = models.CharField(max_length=50, blank=True, null=True)
    disponible = models.BooleanField(default=True)

    class Meta:
        db_table = "Plato"

    def __str__(self):
        return self.nombre_plato


class Orden(models.Model):
    ESTADOS_ORDEN = [
        ("Activa", "Activa"),
        ("En preparación", "En preparación"),
        ("Entregada", "Entregada"),
        ("Facturada", "Facturada"),
        ("Cancelada", "Cancelada"),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE)
    mesa = models.ForeignKey(Mesa, on_delete=models.CASCADE)
    METODOS_PAGO = [
        ("Efectivo", "Efectivo"),
        ("Tarjeta", "Tarjeta"),
        ("Transferencia", "Transferencia"),
        ("Nequi", "Nequi"),
        ("Daviplata", "Daviplata"),
    ]
    metodo_pago = models.CharField(
        max_length=30,
        choices=METODOS_PAGO,
        blank=True,
        null=True,
        verbose_name=_("Método de pago"),
    )
    fecha_hora = models.DateTimeField(auto_now_add=True)
    estado_orden = models.CharField(
        max_length=20, choices=ESTADOS_ORDEN, default="Activa"
    )
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = "OrdenRestaurante"

    def __str__(self):
        return f"Orden {self.id} - {self.cliente.nombre}"

    @property
    def subtotal(self):
        return sum(
            (detalle.subtotal or Decimal("0.00")) for detalle in self.detalles.all()
        )

    @property
    def impuesto(self):
        return (self.subtotal * Decimal("0.19")).quantize(Decimal("0.01"))

    @property
    def total_con_iva(self):
        return (self.subtotal + self.impuesto).quantize(Decimal("0.01"))

    def update_total(self):
        # Guardar el total de la orden SIN IVA (solo subtotal). El IVA se aplica
        # únicamente al generar la factura.
        self.total = (self.subtotal).quantize(Decimal("0.01"))
        self.save(update_fields=["total"])

    def save(self, *args, **kwargs):
        previous_mesa = None
        previous_estado = None
        if self.pk:
            existing = Orden.objects.filter(pk=self.pk).first()
            if existing:
                previous_mesa = existing.mesa
                previous_estado = existing.estado_orden

        super().save(*args, **kwargs)

        if self.mesa:
            if self.estado_orden in ["Activa", "En preparación", "Entregada"]:
                if self.mesa.estado_mesa != "Ocupada":
                    self.mesa.estado_mesa = "Ocupada"
                    self.mesa.save(update_fields=["estado_mesa"])
            elif self.estado_orden in ["Facturada", "Cancelada"]:
                if self.mesa.estado_mesa != "Disponible":
                    self.mesa.estado_mesa = "Disponible"
                    self.mesa.save(update_fields=["estado_mesa"])

        if previous_mesa and previous_mesa != self.mesa:
            if previous_mesa.estado_mesa != "Disponible":
                previous_mesa.estado_mesa = "Disponible"
                previous_mesa.save(update_fields=["estado_mesa"])

    def delete(self, *args, **kwargs):
        if self.mesa and self.mesa.estado_mesa != "Disponible":
            self.mesa.estado_mesa = "Disponible"
            self.mesa.save(update_fields=["estado_mesa"])
        super().delete(*args, **kwargs)


class DetalleOrden(models.Model):
    orden = models.ForeignKey(Orden, on_delete=models.CASCADE, related_name="detalles")
    plato = models.ForeignKey(Plato, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )
    subtotal = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )

    class Meta:
        db_table = "Detalle_Orden"

    def save(self, *args, **kwargs):
        self.precio_unitario = self.plato.precio
        self.subtotal = Decimal(self.cantidad) * self.precio_unitario
        super().save(*args, **kwargs)
        # Update order total after save
        self.orden.update_total()

    def __str__(self):
        return f"Detalle {self.id} - Orden {self.orden.id}"


class Factura(models.Model):
    METODOS_PAGO = [
        ("Efectivo", "Efectivo"),
        ("Tarjeta", "Tarjeta"),
        ("Transferencia", "Transferencia"),
        ("Nequi", "Nequi"),
        ("Daviplata", "Daviplata"),
    ]

    orden = models.OneToOneField(Orden, on_delete=models.CASCADE)
    fecha_factura = models.DateTimeField(auto_now_add=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    impuesto = models.DecimalField(max_digits=10, decimal_places=2)
    total_factura = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=30, choices=METODOS_PAGO)

    class Meta:
        db_table = "Factura"

    def __str__(self):
        return f"Factura {self.id} - Orden {self.orden.id}"

    def save(self, *args, **kwargs):
        # Permitir solo la creación inicial; prohibir modificaciones posteriores
        if self.pk is not None:
            # intentar actualizar una factura existente no está permitido
            raise Exception("No se puede modificar una factura una vez creada.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise Exception("No se puede eliminar una factura.")
