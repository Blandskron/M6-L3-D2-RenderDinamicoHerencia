#!/bin/sh

# Salir inmediatamente ante cualquier fallo
set -e

echo "=== Aplicando migraciones ==="
python manage.py migrate --noinput

echo "=== Creando superusuario de administración ==="
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')
    print('Superusuario creado con éxito. Usuario: admin | Pass: adminpass')
else:
    print('El superusuario admin ya existe en el sistema.')
"

echo "=== Recolectando archivos estáticos ==="
python manage.py collectstatic --noinput

echo "=== Iniciando servidor Django en 0.0.0.0:8000 ==="
exec python manage.py runserver 0.0.0.0:8000
