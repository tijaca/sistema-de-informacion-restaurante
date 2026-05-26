import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages

from .models import Cliente, Empleado, Mesa, Plato, Orden, Factura, DetalleOrden
from .forms import (
    ClienteForm,
    EmpleadoForm,
    MesaForm,
    PlatoForm,
    OrdenForm,
    FacturaForm,
    DetalleOrdenForm,
    UserForm,
    UserEditForm,
)
from .decorators import group_required
from django.forms import inlineformset_factory


def login_view(request):
    """Vista para login (sin selección de rol)."""
    if request.user.is_authenticated:
        return redirect("inicio")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f"¡Bienvenido {user.username}!")
                return redirect("inicio")
            messages.error(request, "El usuario no está activo.")
        else:
            messages.error(request, "Usuario o contraseña incorrectos.")

    return render(request, "Gestion/login.html")


def logout_view(request):
    """Vista para logout"""
    logout(request)
    messages.success(request, "Sesión cerrada exitosamente.")
    return redirect("login")


def register_view(request):
    """Vista para registrar nuevo administrador"""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("inicio")

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password_confirm = request.POST.get("password_confirm")

        # Validaciones
        if not username or not email or not password or not password_confirm:
            messages.error(request, "Todos los campos son obligatorios.")
            return render(request, "Gestion/register.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "El usuario ya existe.")
            return render(request, "Gestion/register.html")

        if User.objects.filter(email=email).exists():
            messages.error(request, "El correo ya está registrado.")
            return render(request, "Gestion/register.html")

        if not username.replace(" ", "").isalpha():
            messages.error(request, "El usuario solo debe contener letras.")
            return render(request, "Gestion/register.html")

        if password != password_confirm:
            messages.error(request, "Las contraseñas no coinciden.")
            return render(request, "Gestion/register.html")

        if len(password) < 8:
            messages.error(request, "La contraseña debe tener al menos 8 caracteres.")
            return render(request, "Gestion/register.html")

        if not any(char.isdigit() for char in password):
            messages.error(request, "La contraseña debe contener al menos un número.")
            return render(request, "Gestion/register.html")

        # Crear usuario administrador
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_staff=True,
                is_superuser=False,
            )
            messages.success(
                request,
                f"¡Administrador '{username}' registrado exitosamente! Inicie sesión.",
            )
            return redirect("login")
        except Exception as e:
            messages.error(request, f"Error al registrar: {str(e)}")

    return render(request, "Gestion/register.html")


@login_required(login_url="login")
def inicio(request):
    context = {
        "Total_Clientes": Cliente.objects.count(),
        "Total_Empleados": Empleado.objects.count(),
        "Total_Mesas": Mesa.objects.count(),
        "Total_Platos": Plato.objects.count(),
        "Total_Ordenes": Orden.objects.count(),
        "Total_Facturas": Factura.objects.count(),
    }
    return render(request, "Gestion/inicio.html", context)


@login_required(login_url="login")
def clientes(request):

    clientes = Cliente.objects.all()
    return render(request, "Gestion/clientes.html", {"clientes": clientes})


@login_required(login_url="login")
def empleados(request):

    empleados = Empleado.objects.all()
    return render(request, "Gestion/empleados.html", {"empleados": empleados})


@login_required(login_url="login")
def mesas(request):
    mesas = Mesa.objects.all()
    return render(request, "Gestion/mesas.html", {"mesas": mesas})


@login_required(login_url="login")
def platos(request):
    platos = Plato.objects.all()
    return render(request, "Gestion/platos.html", {"platos": platos})


@login_required(login_url="login")
def ordenes(request):
    ordenes = Orden.objects.all()
    return render(request, "Gestion/ordenes.html", {"ordenes": ordenes})


@login_required(login_url="login")
def facturas(request):

    facturas = Factura.objects.all()
    return render(request, "Gestion/facturas.html", {"facturas": facturas})


@login_required(login_url="login")
def factura_generar_ordenes(request):

    ordenes_elegibles = Orden.objects.exclude(estado_orden="Cancelada").filter(
        factura__isnull=True
    )
    return render(
        request,
        "Gestion/facturas_generar.html",
        {"ordenes": ordenes_elegibles},
    )


@login_required(login_url="login")
def usuarios(request):

    usuarios = User.objects.all()
    return render(request, "Gestion/usuarios.html", {"usuarios": usuarios})


@login_required(login_url="login")
def usuario_crear(request):

    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user = User.objects.create_user(
                username=data["username"],
                email=data.get("email"),
                password=data.get("password"),
                is_active=data.get("is_active", True),
                is_staff=data.get("is_staff", False),
            )
            groups = data.get("groups")
            if groups:
                user.groups.set(groups)
            messages.success(request, "Usuario creado exitosamente.")
            return redirect("usuarios")
    else:
        form = UserForm()
    return render(
        request,
        "Gestion/form.html",
        {
            "title": "Crear Usuario",
            "form": form,
            "submit_text": "Guardar Usuario",
            "cancel_url": "/usuarios/",
        },
    )


@login_required(login_url="login")
def usuario_editar(request, user_id):

    usuario = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        form = UserEditForm(request.POST, instance=usuario)
        if form.is_valid():
            data = form.cleaned_data
            usuario.username = data.get("username")
            usuario.email = data.get("email")
            usuario.is_active = data.get("is_active")
            usuario.is_staff = data.get("is_staff")
            pwd = data.get("password")
            if pwd:
                usuario.set_password(pwd)
            usuario.save()
            groups = data.get("groups")
            if groups is not None:
                usuario.groups.set(groups)
            messages.success(request, "Usuario actualizado exitosamente.")
            return redirect("usuarios")
    else:
        form = UserEditForm(instance=usuario)
    return render(
        request,
        "Gestion/form.html",
        {
            "title": f"Editar Usuario: {usuario.username}",
            "form": form,
            "submit_text": "Actualizar Usuario",
            "cancel_url": "/usuarios/",
        },
    )


@login_required(login_url="login")
def usuario_eliminar(request, user_id):

    usuario = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        usuario.delete()
        messages.success(request, "Usuario eliminado exitosamente.")
        return redirect("usuarios")
    return render(
        request,
        "Gestion/confirm_delete.html",
        {"object_name": usuario.username, "cancel_url": "/usuarios/"},
    )


@login_required(login_url="login")
def factura_generar_por_orden(request, orden_id):

    orden = get_object_or_404(Orden, id=orden_id)
    if orden.estado_orden == "Cancelada":
        messages.error(request, "No se puede generar factura para una orden cancelada.")
        return redirect("factura_generar_ordenes")

    orden.estado_orden = "Facturada"
    orden.save()
    messages.success(request, f"Factura generada para la orden {orden.id}.")
    return redirect("facturas")


@login_required(login_url="login")
def cliente_crear(request):
    form = ClienteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cliente creado exitosamente.")
        return redirect("clientes")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": "Crear Cliente",
            "form": form,
            "submit_text": "Guardar Cliente",
            "cancel_url": "/clientes/",
        },
    )


@login_required(login_url="login")
def cliente_editar(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    form = ClienteForm(request.POST or None, instance=cliente)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cliente actualizado exitosamente.")
        return redirect("clientes")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": f"Editar Cliente: {cliente.nombre}",
            "form": form,
            "submit_text": "Actualizar Cliente",
            "cancel_url": "/clientes/",
        },
    )


@login_required(login_url="login")
def cliente_eliminar(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == "POST":
        cliente.delete()
        messages.success(request, "Cliente eliminado exitosamente.")
        return redirect("clientes")
    return render(
        request,
        "Gestion/confirm_delete.html",
        {
            "object_name": cliente.nombre,
            "cancel_url": "/clientes/",
        },
    )


@login_required(login_url="login")
def empleado_crear(request):
    form = EmpleadoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Empleado creado exitosamente.")
        return redirect("empleados")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": "Crear Empleado",
            "form": form,
            "submit_text": "Guardar Empleado",
            "cancel_url": "/empleados/",
        },
    )


@login_required(login_url="login")
def empleado_editar(request, empleado_id):
    empleado = get_object_or_404(Empleado, id=empleado_id)
    form = EmpleadoForm(request.POST or None, instance=empleado)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Empleado actualizado exitosamente.")
        return redirect("empleados")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": f"Editar Empleado: {empleado.nombre}",
            "form": form,
            "submit_text": "Actualizar Empleado",
            "cancel_url": "/empleados/",
        },
    )


@login_required(login_url="login")
def empleado_eliminar(request, empleado_id):
    empleado = get_object_or_404(Empleado, id=empleado_id)
    if request.method == "POST":
        empleado.delete()
        messages.success(request, "Empleado eliminado exitosamente.")
        return redirect("empleados")
    return render(
        request,
        "Gestion/confirm_delete.html",
        {
            "object_name": empleado.nombre,
            "cancel_url": "/empleados/",
        },
    )


@login_required(login_url="login")
def mesa_crear(request):
    form = MesaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Mesa creada exitosamente.")
        return redirect("mesas")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": "Crear Mesa",
            "form": form,
            "submit_text": "Guardar Mesa",
            "cancel_url": "/mesas/",
        },
    )


@login_required(login_url="login")
def mesa_editar(request, mesa_id):
    mesa = get_object_or_404(Mesa, id=mesa_id)
    form = MesaForm(request.POST or None, instance=mesa)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Mesa actualizada exitosamente.")
        return redirect("mesas")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": f"Editar Mesa: {mesa.numero_mesa}",
            "form": form,
            "submit_text": "Actualizar Mesa",
            "cancel_url": "/mesas/",
        },
    )


@login_required(login_url="login")
def mesa_eliminar(request, mesa_id):
    mesa = get_object_or_404(Mesa, id=mesa_id)
    if request.method == "POST":
        mesa.delete()
        messages.success(request, "Mesa eliminada exitosamente.")
        return redirect("mesas")
    return render(
        request,
        "Gestion/confirm_delete.html",
        {
            "object_name": f"Mesa {mesa.numero_mesa}",
            "cancel_url": "/mesas/",
        },
    )


@login_required(login_url="login")
def plato_crear(request):
    form = PlatoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Plato creado exitosamente.")
        return redirect("platos")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": "Crear Plato",
            "form": form,
            "submit_text": "Guardar Plato",
            "cancel_url": "/platos/",
        },
    )


@login_required(login_url="login")
def plato_editar(request, plato_id):
    plato = get_object_or_404(Plato, id=plato_id)
    form = PlatoForm(request.POST or None, instance=plato)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Plato actualizado exitosamente.")
        return redirect("platos")
    return render(
        request,
        "Gestion/form.html",
        {
            "title": f"Editar Plato: {plato.nombre_plato}",
            "form": form,
            "submit_text": "Actualizar Plato",
            "cancel_url": "/platos/",
        },
    )


@login_required(login_url="login")
def plato_eliminar(request, plato_id):
    plato = get_object_or_404(Plato, id=plato_id)
    if request.method == "POST":
        plato.delete()
        messages.success(request, "Plato eliminado exitosamente.")
        return redirect("platos")
    return render(
        request,
        "Gestion/confirm_delete.html",
        {
            "object_name": plato.nombre_plato,
            "cancel_url": "/platos/",
        },
    )


@login_required(login_url="login")
def orden_crear(request):
    DetalleFormSet = inlineformset_factory(
        Orden,
        DetalleOrden,
        form=DetalleOrdenForm,
        fields=("plato", "cantidad"),
        extra=1,
        can_delete=True,
    )
    if request.method == "POST":
        form = OrdenForm(request.POST)
        formset = DetalleFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            orden = form.save(commit=False)
            orden.save()
            formset.instance = orden
            formset.save()
            orden.update_total()
            messages.success(request, "Orden creada exitosamente.")
            return redirect("ordenes")
    else:
        form = OrdenForm()
        formset = DetalleFormSet()

    platos_data = {
        str(plato.pk): str(plato.precio)
        for plato in Plato.objects.filter(disponible=True)
    }

    return render(
        request,
        "Gestion/orden_form.html",
        {
            "title": "Crear Orden",
            "form": form,
            "formset": formset,
            "submit_text": "Guardar Orden",
            "cancel_url": "/ordenes/",
            "allow_detail_edit": True,
            "platos_data": json.dumps(platos_data),
        },
    )


@login_required(login_url="login")
def orden_editar(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id)
    if orden.estado_orden != "Activa":
        messages.error(
            request,
            "Solo se puede editar una orden cuando está en estado Activa.",
        )
        return redirect("ordenes")

    DetalleFormSet = inlineformset_factory(
        Orden,
        DetalleOrden,
        form=DetalleOrdenForm,
        fields=("plato", "cantidad"),
        extra=0,
        can_delete=True,
    )

    allow_detail_edit = orden.estado_orden == "Activa"

    platos_data = {
        str(plato.pk): str(plato.precio)
        for plato in Plato.objects.filter(disponible=True)
    }
    for detalle in orden.detalles.all():
        platos_data[str(detalle.plato.pk)] = str(detalle.plato.precio)

    if request.method == "POST":
        form = OrdenForm(request.POST, instance=orden)
        if allow_detail_edit:
            formset = DetalleFormSet(request.POST, instance=orden)
        else:
            formset = DetalleFormSet(instance=orden)

        if form.is_valid() and (
            allow_detail_edit and formset.is_valid() or not allow_detail_edit
        ):
            orden = form.save(commit=False)
            orden.save()
            if allow_detail_edit:
                formset.instance = orden
                formset.save()
                orden.update_total()
            messages.success(request, "Orden actualizada exitosamente.")
            return redirect("ordenes")
    else:
        form = OrdenForm(instance=orden)
        formset = DetalleFormSet(instance=orden)

    return render(
        request,
        "Gestion/orden_form.html",
        {
            "title": f"Editar Orden: {orden.id}",
            "form": form,
            "formset": formset,
            "submit_text": "Actualizar Orden",
            "cancel_url": "/ordenes/",
            "allow_detail_edit": allow_detail_edit,
            "detalles": orden.detalles.all(),
            "platos_data": json.dumps(platos_data),
        },
    )


@login_required(login_url="login")
def orden_eliminar(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id)
    if request.method == "POST":
        orden.delete()
        messages.success(request, "Orden eliminada exitosamente.")
        return redirect("ordenes")
    return render(
        request,
        "Gestion/confirm_delete.html",
        {
            "object_name": f"Orden {orden.id}",
            "cancel_url": "/ordenes/",
        },
    )
