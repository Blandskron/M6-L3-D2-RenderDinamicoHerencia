from django import forms
from .models import Publicacion, Categoria


class PublicacionForm(forms.ModelForm):
    """
    Formulario basado en el modelo Publicacion (ModelForm) para demostrar
    el manejo de formularios en Django.
    """

    class Meta:
        model = Publicacion
        fields = ["titulo", "resumen", "contenido", "categoria", "publicado"]
        widgets = {
            "titulo": forms.TextInput(
                attrs={
                    "class": "form-control bg-surface-dark text-white border-secondary",
                    "placeholder": "Ingrese el título de la publicación",
                }
            ),
            "resumen": forms.TextInput(
                attrs={
                    "class": "form-control bg-surface-dark text-white border-secondary",
                    "placeholder": "Resumen corto de 1 o 2 líneas",
                }
            ),
            "contenido": forms.Textarea(
                attrs={
                    "class": "form-control bg-surface-dark text-white border-secondary",
                    "rows": 4,
                    "placeholder": "Escriba el contenido completo aquí...",
                }
            ),
            "categoria": forms.Select(
                attrs={
                    "class": "form-select bg-surface-dark text-white border-secondary"
                }
            ),
            "publicado": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),
        }
        labels = {
            "titulo": "Título",
            "resumen": "Resumen Breve",
            "contenido": "Contenido Detallado",
            "categoria": "Categoría",
            "publicado": "Hacer pública (Publicada)",
        }
        help_texts = {
            "categoria": "Seleccione una categoría para organizar el contenido.",
            "publicado": "Si se marca, estará visible en la lista de publicaciones.",
        }
