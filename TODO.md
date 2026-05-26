# TODO - Roles y login

- [x] Revisar estado actual de login y roles.
- [ ] Re-agregar selector de rol en `Gestion/templates/Gestion/login.html`.
- [ ] Modificar `Gestion/views.py@login_view` para validar el rol elegido y asignar acceso según `Group`.
- [ ] Asegurar que las vistas protegidas vuelvan a usar `@group_required` (Administrador/Mesero/Cajero) para que el sistema funcione por rol.
- [ ] Crear usuarios/roles: ejecutar `python manage.py crear_roles` (o equivalente) para poblar `Group`.
- [ ] Probar login con cada rol.

