from __future__ import annotations

from django.http import HttpRequest, HttpResponse
from django.http.response import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from .forms import PublicacionForm
from .models import Categoria, Publicacion
from .utils import obtener_consejos_aleatorios


def _seed_minimo() -> None:
    """
    Seed mínimo para que el proyecto funcione sin comandos extra.
    Se ejecuta solo si la tabla está vacía de publicaciones.
    """
    if Publicacion.objects.exists():
        return

    # Crear categorías de ejemplo si no existen
    cat_tec, _ = Categoria.objects.get_or_create(
        nombre="Tecnología",
        defaults={"descripcion": "Artículos tecnológicos y de computación."},
    )
    cat_edu, _ = Categoria.objects.get_or_create(
        nombre="Educación",
        defaults={"descripcion": "Material enfocado en la enseñanza."},
    )
    cat_dj, _ = Categoria.objects.get_or_create(
        nombre="Django",
        defaults={"descripcion": "Tutoriales y guías del framework Django."},
    )
    cat_bs, _ = Categoria.objects.get_or_create(
        nombre="Bootstrap",
        defaults={
            "descripcion": "Diseño responsive y componentes de interfaz."
        },
    )
    cat_arq, _ = Categoria.objects.get_or_create(
        nombre="Arquitectura",
        defaults={"descripcion": "Modelos de software y patrones de diseño."},
    )

    Publicacion.objects.bulk_create(
        [
            Publicacion(
                titulo="Primera publicación",
                resumen="Ejemplo de renderización dinámica con variables y filtros.",
                contenido="Contenido de ejemplo. Aquí se demostrará truncatewords, upper, date, etc.",
                publicado=True,
                categoria=cat_dj,
            ),
            Publicacion(
                titulo="Publicación oculta",
                resumen="No debe aparecer en listados porque publicado=False.",
                contenido="Contenido no visible en listados públicos.",
                publicado=False,
                categoria=cat_edu,
            ),
            Publicacion(
                titulo="Segunda publicación",
                resumen="Incluye condicionales y navegación con url tags.",
                contenido="Contenido de ejemplo para mostrar detalle y links.",
                publicado=True,
                categoria=cat_bs,
            ),
            Publicacion(
                titulo="Entendiendo MVC vs MTV",
                resumen="Un análisis detallado de la arquitectura de Django frente a MVC convencional.",
                contenido=(
                    "En este artículo explicamos detalladamente cómo se"
                    " estructuran las aplicaciones en Django. El Modelo (M)"
                    " representa los datos; el Template (T) es la capa de"
                    " presentación (la Vista de MVC); y la Vista (V) actúa"
                    " como el Controller de MVC, enrutando peticiones y"
                    " preparando los datos."
                ),
                publicado=True,
                categoria=cat_arq,
            ),
        ]
    )


# --- Vistas Basadas en Funciones (FBVs) ---


def inicio(request: HttpRequest) -> HttpResponse:
    _seed_minimo()

    return render(
        request,
        "dinamico/inicio.html",
        {
            "titulo": "Inicio",
            "descripcion": (
                "Contenido estático + dinámico con herencia, includes y"
                " control de templates."
            ),
        },
    )


def publicaciones(request: HttpRequest) -> HttpResponse:
    _seed_minimo()

    # Soporte opcional para filtrar por categoría
    categoria_id = request.GET.get("categoria")
    if categoria_id:
        items = Publicacion.objects.filter(
            publicado=True, categoria_id=categoria_id
        ).select_related("categoria")
    else:
        items = Publicacion.objects.filter(publicado=True).select_related(
            "categoria"
        )

    categorias = Categoria.objects.all()

    return render(
        request,
        "dinamico/publicaciones.html",
        {
            "titulo": "Publicaciones",
            "items": items,
            "categorias": categorias,
            "categoria_seleccionada": (
                int(categoria_id)
                if categoria_id and categoria_id.isdigit()
                else None
            ),
        },
    )


def publicacion_detalle(request: HttpRequest, pk: int) -> HttpResponse:
    _seed_minimo()

    pub = get_object_or_404(
        Publicacion.objects.select_related("categoria"),
        pk=pk,
        publicado=True,
    )

    return render(
        request,
        "dinamico/publicacion_detalle.html",
        {
            "titulo": pub.titulo,
            "pub": pub,
        },
    )


def ir_publicaciones(_: HttpRequest) -> HttpResponse:
    # Redirección desde vista
    return redirect("dinamico:publicaciones")


def forzar_404(_: HttpRequest) -> HttpResponse:
    # Manejo básico de errores (raise)
    raise Http404("Recurso no encontrado (forzado).")


# --- Vistas Basadas en Clases (CBVs) y Demostración de Herencia ---


class BaseEducativoView(View):
    """
    Vista base que demuestra la herencia de vistas.
    Toda vista que herede de esta clase compartirá el método get_context_data
    e inyectará automáticamente consejos educativos dinámicos desde el generador.
    """

    template_name = ""
    titulo = "Proyecto Educativo"

    def get_context_data(self, **kwargs) -> dict:
        context = {
            "titulo": self.titulo,
            # Consumimos el generador Python para mostrar consejos en la interfaz
            "consejos_educativos": obtener_consejos_aleatorios(2),
            "nombre_vista_clase": self.__class__.__name__,
        }
        context.update(kwargs)
        return context

    def get(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if not self.template_name:
            raise NotImplementedError(
                "Debes definir 'template_name' en tu clase de vista."
            )
        return render(request, self.template_name, self.get_context_data())


class ArquitecturaView(BaseEducativoView):
    """
    Muestra la comparación teórica MVC vs MTV y la jerarquía de carga de plantillas.
    Hereda la lógica de inyección de contexto de BaseEducativoView.
    """

    template_name = "dinamico/arquitectura.html"
    titulo = "Arquitectura Django: MVC v/s MTV"


class BootstrapElementosView(BaseEducativoView):
    """
    Demuestra componentes visuales de Bootstrap: Navbar, Jumbotron, Footer, responsive, etc.
    """

    template_name = "dinamico/bootstrap_elementos.html"
    titulo = "Elementos de Bootstrap 5"


class CrearPublicacionView(BaseEducativoView):
    """
    Gestiona la creación de publicaciones mediante un formulario (ModelForm).
    Demuestra la validación de peticiones POST y redirección segura tras guardar.
    """

    template_name = "dinamico/crear_publicacion.html"
    titulo = "Crear Publicación (Generadores y FORM)"

    def get(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        form = PublicacionForm()
        context = self.get_context_data(form=form)
        return render(request, self.template_name, context)

    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        form = PublicacionForm(request.POST)
        if form.is_valid():
            nueva_pub = form.save()
            # Redireccionamiento dinámico utilizando la URL tag name y el ID obtenido
            return redirect("dinamico:publicacion_detalle", pk=nueva_pub.id)

        # Si el formulario tiene errores, lo re-renderizamos
        context = self.get_context_data(form=form)
        return render(request, self.template_name, context)
