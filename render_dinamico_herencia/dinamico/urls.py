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
