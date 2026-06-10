# Aplicación 2: Renderización dinámica y herencia de plantillas

**Proyecto:** `render_dinamico_herencia`  
**App:** `dinamico`

Este documento explica **en detalle** cómo funciona el código del proyecto: configuración, enrutamiento, modelo, vistas, templates (herencia/includes/bloques), control de flujo en plantillas, filtros, redirecciones, manejo de errores y estáticos (CSS/imágenes).

---

## 1) Estructura (qué existe y por qué)

Estructura relevante (desde la carpeta donde está `manage.py`):

```

render_dinamico_herencia/
├─ manage.py
├─ render_dinamico_herencia/
│  ├─ settings.py
│  ├─ urls.py
│  └─ ...
├─ dinamico/
│  ├─ models.py
│  ├─ views.py
│  ├─ urls.py
│  ├─ forms.py
│  ├─ utils.py
│  ├─ templatetags/
│  │  ├─ __init__.py
│  │  └─ dinamico_extras.py
│  └─ ...
├─ templates/
│  ├─ base.html
│  ├─ 404.html
│  ├─ partials/
│  │  ├─ navbar.html
│  │  └─ footer.html
│  └─ dinamico/
│     ├─ inicio.html
│     ├─ publicaciones.html
│     ├─ publicacion_detalle.html
│     ├─ arquitectura.html
│     ├─ bootstrap_elementos.html
│     └─ crear_publicacion.html
└─ static/
   ├─ css/
   │  └─ site.css
   └─ img/
      ├─ hero.png
      └─ logo.png

````

- `render_dinamico_herencia/` (paquete interno): configuración del proyecto.
- `dinamico/`: aplicación (módulo funcional) con modelo, vistas y urls.
- `templates/`: templates globales.
- `static/`: recursos estáticos (CSS e imágenes).

---

## 2) Configuración del proyecto (`settings.py`)

### 2.1 `INSTALLED_APPS`

Código agregado:

```python
INSTALLED_APPS += ["dinamico"]
````

Qué hace internamente:

* Django carga la app `dinamico` al arrancar.
* Se habilita:

  * descubrimiento de migraciones `dinamico/migrations/*`
  * carga del modelo `Publicacion`
  * (si existiera) integración de admin, señales, etc.

Efecto visible:

* `makemigrations dinamico` crea migraciones para el modelo.
* `migrate` crea la tabla real en SQLite.

---

### 2.2 Templates: `TEMPLATES[0]["DIRS"]`

Código:

```python
TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]
```

Qué significa:

* `BASE_DIR` apunta a la carpeta base (donde está `manage.py`).
* `DIRS` define carpetas donde el motor de templates busca archivos `.html`.

Por qué esto evita errores:

* Cuando haces `render(request, "dinamico/inicio.html", ctx)`, Django intenta resolver esa ruta en:

  1. filesystem loader (carpetas de `DIRS`)
  2. app_directories loader (templates dentro de apps si aplica)
* Aquí el template existe en `templates/dinamico/inicio.html`, por lo que debe estar en `DIRS`.

---

### 2.3 Static: `STATIC_URL` y `STATICFILES_DIRS`

Código:

```python
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
```

Qué hace:

* `STATIC_URL` define el prefijo en la URL:

  * `/static/...`
* `STATICFILES_DIRS` define carpetas donde Django busca recursos estáticos en desarrollo.

En este proyecto:

* `static/css/site.css` se publica como `/static/css/site.css`
* `static/img/hero.jpg` se publica como `/static/img/hero.jpg`

En templates se referencia con:

```django
{% load static %}
<link rel="stylesheet" href="{% static 'css/site.css' %}">
<img src="{% static 'img/hero.jpg' %}">
```

---

## 3) Enrutamiento (URLs) — cómo llega una URL a una vista

### 3.1 URLs del proyecto (`render_dinamico_herencia/urls.py`)

Código:

```python
urlpatterns += [
    path("", include(("dinamico.urls", "dinamico"), namespace="dinamico")),
]
```

Explicación:

* Django evalúa `urlpatterns` del proyecto primero.
* Con `include(...)` delega el enrutamiento a `dinamico/urls.py`.
* `namespace="dinamico"` agrega prefijo lógico para nombres de URL:

  * `dinamico:inicio`
  * `dinamico:publicaciones`
  * etc.

Ventaja del namespace:

* Permite generar URLs por nombre en templates sin “hardcodear” rutas.
* Evita colisiones si existe otra app con `name="inicio"`.

---

### 3.2 URLs de la app (`dinamico/urls.py`)

Listado:

```python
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

Qué hace cada ruta:

* `/` → `inicio` (FBV)
* `/publicaciones/` → listado dinámico filtrable (FBV)
* `/publicaciones/<pk>/` → detalle dinámico (FBV)
* `/publicaciones/crear/` → creación de publicaciones con ModelForm (CBV)
* `/arquitectura/` → comparación teórica MVC vs MTV (CBV)
* `/elementos-bootstrap/` → demostración de componentes Bootstrap 5 (CBV)
* `/ir-publicaciones/` → redirección con `redirect()` (FBV)
* `/forzar-404/` → lanza `Http404` (FBV)

---

## 4) Modelos (`dinamico/models.py`) — datos y relaciones de base de datos

Modelos: `Categoria` y `Publicacion`

```python
class Categoria(models.Model):
    nombre = models.CharField(max_length=60, unique=True)
    descripcion = models.CharField(max_length=200, blank=True)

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

Qué significa cada campo:

* `Categoria`:
  * `nombre (CharField)`: Nombre único de la categoría (ej: "Django", "Bootstrap").
  * `descripcion (CharField)`: Explicación breve de la categoría.

* `Publicacion`:
  * `titulo (CharField)`: Texto corto de 120 caracteres.
  * `resumen (CharField)`: Texto breve de 220 caracteres para los listados.
  * `contenido (TextField)`: Texto libre largo sin límite obligatorio.
  * `publicado (BooleanField)`: Controla si la publicación es visible al público.
  * `creado_en (DateTimeField)`: Asignado automáticamente al crear.
  * `categoria (ForeignKey)`: Relación uno-a-muchos. Una publicación pertenece a una categoría. Si se elimina la categoría, el campo se establece en NULL (`on_delete=models.SET_NULL`).

Meta:
```python
class Meta:
    ordering = ["-creado_en"]
```
* Define el orden por defecto en consultas (más reciente primero).

`__str__`:
* Representación legible del objeto para la consola o el panel de administración.

---

## 5) Migraciones — cómo se crea la tabla real

Comandos:

```bash
python manage.py makemigrations dinamico
python manage.py migrate
```

Qué ocurre:

* `makemigrations` genera archivos en `dinamico/migrations/` describiendo cambios del modelo.
* `migrate` aplica esas migraciones y crea la tabla SQLite.

---

## 6) Vistas (`dinamico/views.py`) — lógica y flujo de la app

Las vistas realizan la lógica de control del servidor, conectando los modelos y las plantillas.

---

### 6.1 Seed mínimo (`_seed_minimo`)
* Se ejecuta automáticamente al ingresar a las vistas si la base de datos está vacía.
* Crea las categorías básicas ("Django", "Bootstrap", "Tecnología", etc.).
* Inserta publicaciones de prueba vinculándolas a sus categorías.

---

### 6.2 Vista `inicio` (FBV)
* Renderiza `dinamico/inicio.html`.
* Pasa el título y descripción básicos del proyecto.

---

### 6.3 Vista `publicaciones` (FBV)
* Carga las publicaciones marcadas como `publicado=True`.
* Soporta filtrado mediante el parámetro de consulta `?categoria=id`.
* Emplea `.select_related('categoria')` para optimizar consultas (evita N+1 SELECTs).

---

### 6.4 Vista `publicacion_detalle` (FBV)
* Carga la publicación solicitada por su ID (`pk`).
* Si no existe o no está publicada, lanza un error 404 seguro usando `get_object_or_404`.

---

### 6.5 Vista `ir_publicaciones` (FBV)
* Demuestra redirección del lado del servidor usando la función `redirect("dinamico:publicaciones")`.

---

### 6.6 Vista `forzar_404` (FBV)
* Demuestra cómo disparar un error de página no encontrada lanzando `raise Http404()`.

---

### 6.7 Clase `BaseEducativoView` (CBV)
* Hereda de `django.views.View` y provee el método `get_context_data` compartido.
* Inyecta de forma automática tips educativos dinámicos generados usando `yield` en Python.

---

### 6.8 Clase `ArquitecturaView` (CBV)
* Hereda de `BaseEducativoView` y renderiza la página que explica el modelo MVC vs MTV.

---

### 6.9 Clase `BootstrapElementosView` (CBV)
* Hereda de `BaseEducativoView` y renderiza la explicación de grillas y el Jumbotron.

---

### 6.10 Clase `CrearPublicacionView` (CBV)
* Gestiona el formulario `PublicacionForm` (`ModelForm`).
* Procesa peticiones GET (formulario vacío) y POST (validación, guardado y redirección segura).

---

## 7) Templates — herencia, includes, bloques y jerarquía

### 7.1 `base.html` — layout principal

Características:

* `{% load static %}` habilita uso de `{% static %}`.
* Carga Bootstrap por CDN.
* Carga CSS propio: `static/css/site.css`.
* Usa `include` para navbar/footer.
* Define bloques reutilizables.

Bloques clave:

```django
{% block title %}...{% endblock %}
{% block h1 %}...{% endblock %}
{% block subtitle %}...{% endblock %}
{% block header_cta %}{% endblock %}
{% block content %}{% endblock %}
```

Cómo funciona la herencia:

* Un template hijo puede “llenar” cualquier bloque.
* Si un bloque no se sobrescribe, se usa el contenido del padre.

Además `base.html` incluye dos imágenes estáticas:

* `static/img/hero.jpg` (en el header)
* `static/img/logo.png` (en el footer, via include)

---

### 7.2 Includes: `partials/navbar.html` y `partials/footer.html`

Navbar:

* usa `{% url %}` para enlaces.
* define navegación a rutas reales por nombre.

Footer:

* requiere `{% load static %}` (si usa `{% static %}` dentro de ese archivo).
* muestra logo y metadatos.

Nota importante (error común ya visto):

* `load static` siempre se escribe:

  * `{% load static %}`
* no se usa `{{ }}` con `load`.

---

### 7.3 Template `inicio.html`

Hereda:

```django
{% extends "base.html" %}
```

Llena bloques:

* `title`, `h1`, `subtitle`, `header_cta`, `content`.

Muestra “ejemplos” de tags usando `templatetag`:

```django
{% templatetag openvariable %} variable {% templatetag closevariable %}
```

Esto imprime literalmente `{{ variable }}` sin que Django lo interprete.

---

### 7.4 Template `publicaciones.html` — control + filtros + for

Estructura principal:

* Condicional:

```django
{% if items %}
  ...
{% else %}
  ...
{% endif %}
```

* Iteración:

```django
{% for p in items %}
  ...
{% endfor %}
```

* Filtros aplicados:

  * `{{ p.creado_en|date:"d M Y H:i" }}` formatea fecha.
  * `{{ p.titulo|upper }}` pasa a mayúsculas.
  * `{{ p.resumen|truncatewords:18 }}` recorta resumen a 18 palabras.

* Link a detalle con `{% url %}`:

```django
{% url 'dinamico:publicacion_detalle' p.id %}
```

Se usa `p.id` como argumento del patrón `<int:pk>`.

---

### 7.5 Template `publicacion_detalle.html` — condicional e impresión de texto largo

* Condicional:

```django
{% if pub.publicado %}
  <span class="badge text-bg-success">Visible</span>
{% else %}
  <span class="badge text-bg-secondary">Oculto</span>
{% endif %}
```

* Render de texto con saltos de línea:

```django
{{ pub.contenido|linebreaks }}
```

`linebreaks`:

* convierte saltos de línea en `<p>` y `<br>`
* hace que contenido largo se vea bien en HTML

---

### 7.6 `404.html` — template para error 404

* Hereda `base.html`.
* Muestra CTA para volver al inicio o a publicaciones.
* Se usa cuando ocurre `Http404`.

---

## 8) CSS (`static/css/site.css`) — qué controla

El CSS define:

* fondo degradado (`.bg-surface`)
* navbar con gradiente (`.nav-gradient`)
* header hero con overlay (`.hero-header`)
* tarjetas con sombra y bordes suaves (`.hero-card`, `.shadow-soft`)
* caja de contenido (`.content-box`)
* footer y logo (`.footer`, `.footer-logo`)

Se utiliza para:

* reforzar separación visual de secciones
* dar un look moderno sin depender solo de Bootstrap

---

## 9) Imágenes estáticas (`static/img/*`)

Archivos:

* `static/img/hero.jpg`
* `static/img/logo.png`

Se referencian con:

```django
{% static 'img/hero.jpg' %}
{% static 'img/logo.png' %}
```

Django las sirve en desarrollo por la configuración de `STATICFILES_DIRS`.

---

## 10) Flujo real completo (de URL a HTML)

### 10.1 `/` (inicio)

1. `project urls.py` incluye `dinamico.urls`.
2. `dinamico.urls` mapea `""` a `views.inicio`.
3. `views.inicio` ejecuta `_seed_minimo()` y construye contexto.
4. `render()` carga `templates/dinamico/inicio.html`.
5. `inicio.html` extiende `base.html`.
6. `base.html` incluye navbar y footer.
7. `base.html` carga CSS e imágenes estáticas.

Resultado: HTML final con layout + contenido del bloque.

---

### 10.2 `/publicaciones/` (lista)

1. URL llega a `views.publicaciones`.
2. Se obtienen registros con `filter(publicado=True)`.
3. Se renderiza `publicaciones.html`.
4. Template:

   * valida `if items`
   * itera con `for`
   * aplica filtros
   * genera links con `{% url %}`

---

### 10.3 `/publicaciones/<pk>/` (detalle)

1. URL llega a `views.publicacion_detalle`.
2. `get_object_or_404` busca por pk y publicado.
3. Si existe:

   * renderiza `publicacion_detalle.html`
4. Si no existe:

   * lanza 404

---

### 10.4 `/ir-publicaciones/` (redirección)

1. Llega a `views.ir_publicaciones`.
2. `redirect("dinamico:publicaciones")` responde 302.
3. El navegador re-pide `/publicaciones/`.

---

### 10.5 `/forzar-404/` (error)

1. Llega a `views.forzar_404`.
2. `raise Http404(...)`.
3. Django responde con template `404.html`.

---

## 11) Errores típicos y por qué ocurren (según el código)

### A) `TemplateSyntaxError` con `{{% load static %}}`

Causa:

* mezcla inválida de sintaxis de variables y tags.
  Solución:
* usar exactamente `{% load static %}`.

### B) `TemplateSyntaxError` al intentar imprimir `{{ variable }}`

Causa:

* intentar imprimir tags/variables como string con `{{ }}` anidados.
  Solución:
* usar `{% templatetag openvariable %} ... {% templatetag closevariable %}`.

### C) `no such table`

Causa:

* modelo creado pero migraciones no aplicadas.
  Solución:
* `makemigrations` + `migrate`.

---

## 12) Qué cubre este proyecto (por piezas de código)

* **render() + contexto**: `views.inicio`, `views.publicaciones`, `views.publicacion_detalle`
* **variables**: `{{ titulo }}`, `{{ pub.resumen }}`, etc.
* **for**: listado de publicaciones
* **if/else**: listados vacíos y estado publicado
* **filtros**: `date`, `upper`, `truncatewords`, `linebreaks`
* **herencia**: `base.html` + `{% extends %}`
* **bloques**: `content`, `title`, `h1`, `subtitle`, `header_cta`
* **includes**: `partials/navbar.html`, `partials/footer.html`
* **urls + namespaces**: `dinamico:*` en templates y redirect
* **redirect()**: `ir_publicaciones`
* **Http404 + 404.html**: `forzar_404` + `templates/404.html`
* **Modelos y QuerySets**: `Publicacion`, `Categoria` y relaciones `ForeignKey` (`models.py`)
* **Vistas basadas en clases y herencia de vistas**: `BaseEducativoView` (`views.py`)
* **Generadores en Python**: `generar_consejos_django` usando `yield` (`utils.py`)
* **Formularios y validación POST**: `PublicacionForm` (`forms.py`) y `CrearPublicacionView` (`views.py`)
* **Filtros personalizados en templates**: `colorear_categoria` y `resaltar` (`templatetags/dinamico_extras.py`)
* **static (CSS + imágenes)**: `STATICFILES_DIRS` + `{% static %}`

---

## 13) Automatización y Despliegue con Docker

El proyecto incluye soporte nativo para **Docker** y **Docker Compose** con el fin de simplificar el despliegue a los alumnos:

### 13.1 `Dockerfile`
* Basado en `python:3.13-slim` para optimizar el peso de la imagen.
* Instala dependencias del sistema y la herramienta `dos2unix` para sanitizar posibles saltos de línea de Windows (`\r\n`) en el script de arranque de Linux.
* Instala los paquetes de `requirements.txt` e inyecta la aplicación al contenedor.

### 13.2 `entrypoint.sh` (Automatización)
1. **Migraciones automáticas**: Ejecuta `python manage.py migrate --noinput` para asegurar la existencia del esquema de datos en SQLite.
2. **Creación silenciosa del Administrador**: Evalúa en Python si existe el superusuario `admin`. Si no, lo crea automáticamente (`admin` / `adminpass`).
3. **Colección de estáticos**: Ejecuta `python manage.py collectstatic --noinput` haciendo uso de la ruta configurada en `STATIC_ROOT`.
4. **Inicio**: Arranca el servidor de Django listo para recibir peticiones en el puerto 8000 expuesto.

### 13.3 `docker-compose.yml`
* Levanta el contenedor de la aplicación.
* Realiza un montaje de volumen (`.:/app`) para habilitar la edición de código en vivo (hot-reload) durante la clase.


