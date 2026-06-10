import random


def generar_consejos_django():
    """
    Función generadora que demuestra el uso de 'yield' en Python.
    Genera consejos y buenas prácticas de Django secuencialmente.
    """
    consejos = [
        "El patrón MTV de Django es análogo a MVC: Model (Model), Template (View), View (Controller).",
        "Siempre usa {% csrf_token %} en formularios POST para proteger a tus usuarios contra ataques de falsificación de peticiones en sitios cruzados.",
        "En Bootstrap 5 el componente Jumbotron se reemplaza usando combinaciones de utilidades como '.p-5 .mb-4 .bg-light .rounded-3'.",
        "Usa el filtro '|truncatewords:N' en plantillas para mostrar resúmenes de contenido extenso sin saturar el diseño.",
        "La etiqueta {% include %} permite reusar páginas parciales (como headers, footers o sidebars) reduciendo la repetición de código.",
        "Django Template Language (DTL) no admite bucles 'while' por diseño para evitar lógica de negocio compleja en la presentación.",
    ]
    for consejo in consejos:
        yield consejo


def obtener_consejos_aleatorios(cantidad=3):
    """
    Función auxiliar que consume el generador para obtener una lista de consejos.
    """
    generador = generar_consejos_django()
    lista = list(generador)
    random.shuffle(lista)
    return lista[:cantidad]
