from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.inicio, name="inicio"),
    path("clientes/", views.clientes, name="clientes"),
    path("clientes/crear/", views.cliente_crear, name="cliente_crear"),
    path(
        "clientes/<int:cliente_id>/editar/", views.cliente_editar, name="cliente_editar"
    ),
    path(
        "clientes/<int:cliente_id>/eliminar/",
        views.cliente_eliminar,
        name="cliente_eliminar",
    ),
    path("empleados/", views.empleados, name="empleados"),
    path("empleados/crear/", views.empleado_crear, name="empleado_crear"),
    path(
        "empleados/<int:empleado_id>/editar/",
        views.empleado_editar,
        name="empleado_editar",
    ),
    path(
        "empleados/<int:empleado_id>/eliminar/",
        views.empleado_eliminar,
        name="empleado_eliminar",
    ),
    path("mesas/", views.mesas, name="mesas"),
    path("mesas/crear/", views.mesa_crear, name="mesa_crear"),
    path("mesas/<int:mesa_id>/editar/", views.mesa_editar, name="mesa_editar"),
    path("mesas/<int:mesa_id>/eliminar/", views.mesa_eliminar, name="mesa_eliminar"),
    path("platos/", views.platos, name="platos"),
    path("platos/crear/", views.plato_crear, name="plato_crear"),
    path("platos/<int:plato_id>/editar/", views.plato_editar, name="plato_editar"),
    path(
        "platos/<int:plato_id>/eliminar/", views.plato_eliminar, name="plato_eliminar"
    ),
    path("ordenes/", views.ordenes, name="ordenes"),
    path("ordenes/crear/", views.orden_crear, name="orden_crear"),
    path("ordenes/<int:orden_id>/editar/", views.orden_editar, name="orden_editar"),
    path(
        "ordenes/<int:orden_id>/eliminar/", views.orden_eliminar, name="orden_eliminar"
    ),
    path("facturas/", views.facturas, name="facturas"),
    path("facturas/crear/", views.factura_crear, name="factura_crear"),
    path(
        "facturas/<int:factura_id>/editar/", views.factura_editar, name="factura_editar"
    ),
    path(
        "facturas/<int:factura_id>/eliminar/",
        views.factura_eliminar,
        name="factura_eliminar",
    ),
]
