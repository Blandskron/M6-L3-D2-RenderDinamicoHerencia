from django.db import models


class Categoria(models.Model):
    """
    Modelo Categoria para demostrar relaciones ForeignKey.
    """
    nombre = models.CharField(max_length=60, unique=True)
    descripcion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name_plural = "Categorías"

    def __str__(self) -> str:
        return self.nombre


class Publicacion(models.Model):
    """
    Modelo mínimo para renderización dinámica: listado + detalle.
    """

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

    class Meta:
        ordering = ["-creado_en"]

    def __str__(self) -> str:
        return self.titulo

