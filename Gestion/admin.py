from django.contrib import admin

# Register your models here.
from .models import Cliente, Empleado, Mesa, Plato, Orden, DetalleOrden, Factura
from django.contrib import admin


admin.site.register(Cliente)
admin.site.register(Empleado)
admin.site.register(Mesa)
admin.site.register(Plato)
admin.site.register(Orden)
admin.site.register(DetalleOrden)


class FacturaAdmin(admin.ModelAdmin):
    readonly_fields = [f.name for f in Factura._meta.fields]
    list_display = ("id", "orden", "fecha_factura", "total_factura")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(Factura, FacturaAdmin)
