from django.test import TestCase
from django.urls import reverse
from django.http import Http404
from .models import Publicacion, Categoria
from .forms import PublicacionForm
from .views import BaseEducativoView


class DjangoEducationalProjectTests(TestCase):
    """
    Casos de prueba para verificar los conceptos educativos del proyecto:
    1. Relaciones de modelos (ForeignKey)
    2. Validación de Formularios (ModelForm)
    3. Herencia de vistas (CBVs)
    4. Redirecciones y manejo de errores (Http404)
    """

    def setUp(self):
        # Configurar categorías y publicaciones de prueba
        self.cat_tec = Categoria.objects.create(
            nombre="Tecnología", descripcion="Artículos de tecnología"
        )
        self.pub_visible = Publicacion.objects.create(
            titulo="Python Avanzado",
            resumen="Guía de python",
            contenido="Aprende generadores y decoradores.",
            publicado=True,
            categoria=self.cat_tec,
        )
        self.pub_oculta = Publicacion.objects.create(
            titulo="Borrador Secreto",
            resumen="Resumen del borrador",
            contenido="Contenido privado.",
            publicado=False,
            categoria=self.cat_tec,
        )

    def test_model_relationship(self):
        """Verifica la relación de claves foráneas entre Categoria y Publicacion."""
        self.assertEqual(self.pub_visible.categoria, self.cat_tec)
        # Verificar la relación inversa (related_name='publicaciones')
        self.assertIn(self.pub_visible, self.cat_tec.publicaciones.all())
        self.assertEqual(self.cat_tec.publicaciones.count(), 2)

    def test_view_inheritance_context(self):
        """Verifica que las vistas basadas en clases heredan contexto de BaseEducativoView."""
        url = reverse("dinamico:arquitectura")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Comprobar variables inyectadas por BaseEducativoView
        self.assertIn("consejos_educativos", response.context)
        self.assertIn("nombre_vista_clase", response.context)
        self.assertEqual(response.context["nombre_vista_clase"], "ArquitecturaView")

    def test_listado_publicaciones_filtrado(self):
        """Verifica que el listado de publicaciones solo muestra las marcadas como publicadas."""
        url = reverse("dinamico:publicaciones")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Debe contener la publicación visible
        self.assertContains(response, self.pub_visible.titulo.upper())
        # No debe contener la publicación oculta
        self.assertNotContains(response, self.pub_oculta.titulo.upper())

    def test_publicacion_detalle_ok_y_404(self):
        """Verifica el detalle de publicación (200 OK) y el comportamiento 404 para ocultas/inexistentes."""
        # 200 OK para publicación visible
        url_ok = reverse("dinamico:publicacion_detalle", kwargs={"pk": self.pub_visible.id})
        response_ok = self.client.get(url_ok)
        self.assertEqual(response_ok.status_code, 200)
        self.assertContains(response_ok, self.pub_visible.titulo)

        # 404 para publicación oculta
        url_oculta = reverse("dinamico:publicacion_detalle", kwargs={"pk": self.pub_oculta.id})
        response_oculta = self.client.get(url_oculta)
        self.assertEqual(response_oculta.status_code, 404)

    def test_forzar_404_view(self):
        """Verifica que la vista forzar_404 efectivamente lanza un error 404."""
        url = reverse("dinamico:forzar_404")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_redireccion_vista(self):
        """Verifica que ir_publicaciones redirige correctamente a publicaciones."""
        url = reverse("dinamico:ir_publicaciones")
        response = self.client.get(url)
        self.assertRedirects(response, reverse("dinamico:publicaciones"))

    def test_form_validation_and_creation(self):
        """Verifica el flujo del formulario ModelForm: validación y creación de registro."""
        # Datos válidos
        data_valida = {
            "titulo": "Prueba de Formulario",
            "resumen": "Esto se creó mediante ModelForm",
            "contenido": "Contenido de prueba completo.",
            "categoria": self.cat_tec.id,
            "publicado": True,
        }
        form = PublicacionForm(data=data_valida)
        self.assertTrue(form.is_valid())

        # Enviar petición POST a la vista de creación
        url_crear = reverse("dinamico:crear_publicacion")
        response_post = self.client.post(url_crear, data=data_valida)
        # Al crearse con éxito, debe redirigir al detalle de la publicación
        nueva_pub = Publicacion.objects.get(titulo="Prueba de Formulario")
        self.assertRedirects(
            response_post,
            reverse("dinamico:publicacion_detalle", kwargs={"pk": nueva_pub.id}),
        )

        # Datos inválidos (Falta el título)
        data_invalida = {
            "titulo": "",
            "resumen": "Prueba inválida",
            "contenido": "Sin título.",
            "categoria": self.cat_tec.id,
            "publicado": True,
        }
        form_invalido = PublicacionForm(data=data_invalida)
        self.assertFalse(form_invalido.is_valid())
