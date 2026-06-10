from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(name="colorear_categoria")
def colorear_categoria(categoria_nombre):
    """
    Asigna una clase de color de Bootstrap (badge text-bg-*) según la categoría.
    Demuestra la aplicación de filtros personalizados en plantillas.
    """
    if not categoria_nombre:
        return "text-bg-secondary"

    colores = {
        "Tecnología": "text-bg-info text-dark",
        "Educación": "text-bg-primary",
        "Django": "text-bg-success",
        "Bootstrap": "text-bg-purple text-white",
        "Arquitectura": "text-bg-danger",
    }
    return colores.get(categoria_nombre, "text-bg-secondary")


@register.filter(name="resaltar")
def resaltar(texto, palabra):
    """
    Resalta todas las ocurrencias de una palabra específica dentro de un texto
    envolviéndola en etiquetas HTML <mark>.
    """
    if not texto:
        return ""
    if not palabra:
        return texto

    # Reemplaza de forma segura las ocurrencias
    texto_str = str(texto)
    palabra_str = str(palabra)

    if palabra_str.lower() in texto_str.lower():
        # Reemplazo insensitivo simple (opcional) o sensitivo exacto
        resaltado = texto_str.replace(
            palabra_str,
            f"<mark class='bg-warning text-dark px-1 rounded fw-semibold'>{palabra_str}</mark>",
        )
        return mark_safe(resaltado)

    return texto
