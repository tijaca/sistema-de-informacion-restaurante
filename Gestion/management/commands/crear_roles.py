from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from Gestion.models import Cliente, Empleado, Mesa, Plato, Orden, Factura
from django.contrib.auth.models import User


MODEL_MAP = {
    "cliente": Cliente,
    "empleado": Empleado,
    "mesa": Mesa,
    "plato": Plato,
    "orden": Orden,
    "factura": Factura,
    "user": User,
}


def perms_for(model, actions=("add", "change", "delete", "view")):
    ct = ContentType.objects.get_for_model(model)
    perms = []
    for a in actions:
        codename = f"{a}_{model._meta.model_name}"
        try:
            perm = Permission.objects.get(content_type=ct, codename=codename)
            perms.append(perm)
        except Permission.DoesNotExist:
            # Skip missing perms (shouldn't happen in normal Django models)
            continue
    return perms


class Command(BaseCommand):
    help = "Crear grupos/roles básicos: Administrador, Mesero, Cajero con permisos apropiados"

    def handle(self, *args, **options):
        # Administrador: todos los permisos sobre los modelos principales + user/group
        admin_group, _ = Group.objects.get_or_create(name="Administrador")
        admin_perms = []
        for model in MODEL_MAP.values():
            admin_perms += perms_for(model, ("add", "change", "delete", "view"))
        admin_group.permissions.set(admin_perms)

        # Mesero: gestionar órdenes y ver menú/mesas/clientes (no borrar usuarios, facturas)
        mesero_group, _ = Group.objects.get_or_create(name="Mesero")
        mesero_perms = []
        mesero_perms += perms_for(Orden, ("add", "change", "view"))
        mesero_perms += perms_for(Plato, ("view",))
        mesero_perms += perms_for(Mesa, ("view",))
        mesero_perms += perms_for(Cliente, ("view",))
        mesero_group.permissions.set(mesero_perms)

        # Cajero: ver órdenes, crear/visualizar facturas y ver usuarios básicos
        cajero_group, _ = Group.objects.get_or_create(name="Cajero")
        cajero_perms = []
        cajero_perms += perms_for(Orden, ("view",))
        cajero_perms += perms_for(Factura, ("add", "change", "view"))
        cajero_perms += perms_for(Cliente, ("view",))
        cajero_group.permissions.set(cajero_perms)

        self.stdout.write(self.style.SUCCESS("Grupos creados/actualizados correctamente:"))
        self.stdout.write(f" - Administrador: {admin_group.pk}")
        self.stdout.write(f" - Mesero: {mesero_group.pk}")
        self.stdout.write(f" - Cajero: {cajero_group.pk}")
