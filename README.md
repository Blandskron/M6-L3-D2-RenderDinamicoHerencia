# Aplicación 2: Renderización dinámica y herencia de plantillas

**Proyecto:** `render_dinamico_herencia`  
**Aplicación:** `dinamico`

Este tutorial muestra paso a paso cómo construir una aplicación Django que combine **contenido estático y dinámico**, utilizando **templates**, **herencia**, **bloques**, **includes**, **control de flujo en plantillas**, **URLs con namespace**, **redirecciones**, **manejo básico de errores** y **modelos simples**.

---

## 1. Preparación del entorno

### 1.1 Crear carpeta del proyecto

```bash
mkdir render_dinamico_herencia
cd render_dinamico_herencia
````

---

### 1.2 Crear y activar entorno virtual

```bash
python -m venv venv
venv\Scripts\activate
```

---

### 1.3 Instalar Django

```bash
python -m pip install --upgrade pip
pip install django
```

---

## 2. Creación del proyecto y aplicación

### 2.1 Crear proyecto Django (estructura con doble carpeta)

```bash
django-admin startproject render_dinamico_herencia
cd render_dinamico_herencia
```

---

### 2.2 Crear aplicación

```bash
python manage.py startapp dinamico
```

---

### 2.3 Migraciones iniciales

```bash
python manage.py migrate
```

---

## 3. Configuración del proyecto

### 3.1 Registrar la aplicación

En `settings.py`:

```python
INSTALLED_APPS += ["dinamico"]
```

---

### 3.2 Configurar templates globales

```python
TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]
```

---

### 3.3 Configurar archivos estáticos

```python
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
```

---

## 4. Enrutamiento (URLs)

### 4.1 URLs del proyecto

En `render_dinamico_herencia/urls.py`:

```python
from django.urls import include, path

urlpatterns += [
    path("", include(("dinamico.urls", "dinamico"), namespace="dinamico")),
]
```

---

### 4.2 URLs de la aplicación

Crear `dinamico/urls.py`:

```python
from django.urls import path
from . import views

app_name = "dinamico"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("publicaciones/", views.publicaciones, name="publicaciones"),
    path("publicaciones/<int:pk>/", views.publicacion_detalle, name="publicacion_detalle"),
    path("publicaciones/crear/", views.CrearPublicacionView.as_view(), name="crear_publicacion"),
    path("arquitectura/", views.ArquitecturaView.as_view(), name="arquitectura"),
    path("elementos-bootstrap/", views.BootstrapElementosView.as_view(), name="elementos_bootstrap"),
    path("ir-publicaciones/", views.ir_publicaciones, name="ir_publicaciones"),
    path("forzar-404/", views.forzar_404, name="forzar_404"),
]
```

---

## 5. Modelos y Relaciones

En `dinamico/models.py`:

```python
from django.db import models

class Categoria(models.Model):
    nombre = models.CharField(max_length=60, unique=True)
    descripcion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name_plural = "Categorías"

    def __str__(self) -> str:
        return self.nombre

class Publicacion(models.Model):
    titulo = models.CharField(max_length=120)
    resumen = models.CharField(max_length=220)
    contenido = models.TextField()
    publicado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="publicaciones"
    )
```

---

### 5.1 Crear migraciones de los modelos

```bash
python manage.py makemigrations dinamico
python manage.py migrate
```

---

## 6. Vistas y Herencia de Vistas (FBVs y CBVs)

En `dinamico/views.py`:

* **Vistas Basadas en Funciones (FBVs):**
  * `inicio`: renderiza contenido mixto (estático + dinámico).
  * `publicaciones`: obtiene datos filtrados y categorizados desde la base de datos.
  * `publicacion_detalle`: muestra detalle de una publicación específica.
  * `ir_publicaciones`: redirección con `redirect()`.
  * `forzar_404`: simula error 404 lanzando `raise Http404()`.

* **Vistas Basadas en Clases (CBVs) y Herencia:**
  * `BaseEducativoView`: Vista base que inyecta consejos dinámicos generados por un generador de Python (`yield`).
  * `ArquitecturaView`: Hereda de `BaseEducativoView` y muestra conceptos de MVC vs MTV.
  * `BootstrapElementosView`: Hereda de `BaseEducativoView` y muestra elementos de Bootstrap 5.
  * `CrearPublicacionView`: Gestiona la creación de publicaciones mediante un `ModelForm` con validación POST y redirección segura.

---

## 7. Templates y herencia

### 7.1 Estructura de templates

```text
templates/
├── base.html
├── 404.html
├── partials/
│   ├── navbar.html
│   └── footer.html
└── dinamico/
    ├── inicio.html
    ├── publicaciones.html
    └── publicacion_detalle.html
```

---

### 7.2 `base.html`

* Define la estructura general del sitio.
* Contiene:

  * carga de Bootstrap
  * carga de CSS estático
  * bloques `{% block %}`
  * includes de navbar y footer

---

### 7.3 Herencia en templates

Los templates hijos usan:

```django
{% extends "base.html" %}
```

Y sobrescriben bloques como:

```django
{% block content %}...{% endblock %}
```

---

### 7.4 Inclusión de templates parciales

```django
{% include "partials/navbar.html" %}
{% include "partials/footer.html" %}
```

Esto evita duplicación de código y aplica DRY.

---

## 8. Control de flujo en plantillas

### 8.1 Variables

```django
{{ variable }}
```

---

### 8.2 Iteradores

```django
{% for item in items %}
  {{ item.titulo }}
{% endfor %}
```

---

### 8.3 Condicionales

```django
{% if items %}
  ...
{% else %}
  ...
{% endif %}
```

---

### 8.4 Filtros (Nativos y Personalizados)

Filtros nativos:
```django
{{ texto|upper }}
{{ texto|truncatewords:10 }}
{{ fecha|date:"d/m/Y" }}
```

Filtros personalizados en `dinamico/templatetags/dinamico_extras.py`:
- `colorear_categoria`: Asocia dinámicamente un color de badge de Bootstrap al nombre de una categoría.
- `resaltar`: Resalta una palabra dentro de un texto envolviéndola en etiquetas `<mark>` de HTML.

---

## 9. Archivos estáticos

### 9.1 Estructura

```text
static/
├── css/
│   └── site.css
└── img/
    ├── hero.jpg
    └── logo.png
```

---

### 9.2 Uso en templates

```django
{% load static %}
<img src="{% static 'img/hero.jpg' %}">
<link rel="stylesheet" href="{% static 'css/site.css' %}">
```

---

## 10. Manejo de errores

### 10.1 Lanzar error desde vista

```python
raise Http404("Recurso no encontrado")
```

---

### 10.2 Template personalizado

Django renderiza `templates/404.html` cuando ocurre un 404.

---

## 11. Redirecciones

```python
from django.shortcuts import redirect

return redirect("dinamico:publicaciones")
```

---

## 12. Ejecutar el servidor (Local)

```bash
python manage.py runserver
```

---

## 12.1 Ejecutar el servidor con Docker (Recomendado)

El proyecto incluye soporte completo de Docker para automatizar la construcción de la base de datos, aplicar migraciones, crear el superusuario administrador por defecto (`admin` / `adminpass`), recopilar los archivos estáticos e iniciar el servidor.

**Requisitos:** Tener Docker y Docker Compose instalados.

1. **Compilar e iniciar el contenedor:**
   ```bash
   docker compose up --build
   ```
2. **Acceder a la aplicación:** Navega a `http://localhost:8000`.
3. **Acceso administrativo:** Entra a `http://localhost:8000/admin` usando las credenciales preconfiguradas:
   - **Usuario:** `admin`
   - **Contraseña:** `adminpass`
4. **Detener el servicio:**
   ```bash
   docker compose down
   ```

---

## 13. Rutas disponibles

* `/` → Inicio
* `/publicaciones/` → Listado dinámico (soporta parámetro de consulta `?categoria=id`)
* `/publicaciones/crear/` → Formulario de creación (ModelForm)
* `/publicaciones/<id>/` → Detalle de publicación (resalta la palabra "Django")
* `/arquitectura/` → Explicación interactiva MVC vs MTV
* `/elementos-bootstrap/` → Jumbotron de Bootstrap 5 y sistema responsive
* `/ir-publicaciones/` → Redirección de demostración
* `/forzar-404/` → Error 404 controlado

---

## 14. Resultado

Este proyecto demuestra:

* Renderización dinámica con Django
* Herencia e inclusión de templates
* Control de flujo en plantillas
* Uso de filtros nativos y personalizados
* Manejo de archivos estáticos
* Redirecciones
* Manejo básico de errores y Http404
* Modelos de datos y relaciones de Claves Foráneas (ForeignKey)
* Formularios y validaciones (`ModelForm`)
* Generadores iterativos en Python (`yield`)
* Contenedores y automatización de despliegue mediante Docker y Docker Compose

