#!/usr/bin/env python
"""
Script para crear un usuario administrador
Uso: python crear_admin.py
"""

import os
import django
from django.contrib.auth.models import User

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

def crear_admin():
    """Crea un usuario administrador"""
    print("=" * 50)
    print("CREAR USUARIO ADMINISTRADOR")
    print("=" * 50)
    
    # Verificar si ya existe un admin
    if User.objects.filter(username='admin').exists():
        print("⚠️  El usuario 'admin' ya existe.")
        print("¿Desea cambiar su contraseña? (s/n): ", end="")
        if input().lower() != 's':
            print("Abortado.")
            return
        user = User.objects.get(username='admin')
        nueva_password = input("Ingrese la nueva contraseña: ")
        user.set_password(nueva_password)
        user.save()
        print("✓ Contraseña actualizada exitosamente.")
        return
    
    # Crear nuevo admin
    print("\nIngrese los datos del nuevo administrador:")
    username = input("Usuario (default: admin): ").strip() or 'admin'
    
    if User.objects.filter(username=username).exists():
        print(f"✗ El usuario '{username}' ya existe.")
        return
    
    email = input("Correo electrónico: ").strip()
    password = input("Contraseña: ").strip()
    password_confirm = input("Confirme la contraseña: ").strip()
    
    if password != password_confirm:
        print("✗ Las contraseñas no coinciden.")
        return
    
    if len(password) < 8:
        print("✗ La contraseña debe tener al menos 8 caracteres.")
        return
    
    # Crear el usuario
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        is_staff=True,
        is_superuser=True
    )
    
    print(f"\n✓ Usuario administrador '{username}' creado exitosamente.")
    print(f"✓ Email: {email}")
    print("\nYa puede iniciar sesión en el sistema.")

if __name__ == '__main__':
    crear_admin()
