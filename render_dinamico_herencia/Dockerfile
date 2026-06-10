# Usa una imagen oficial de Python ligera
FROM python:3.13-slim

# Evita que Python escriba archivos .pyc y amortigüe salida
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Directorio de trabajo
WORKDIR /app

# Instala dependencias del sistema y dos2unix
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc-dev \
    dos2unix \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala requerimientos de Python
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código de la aplicación
COPY . /app/

# Limpia los saltos de línea de Windows (CRLF a LF) y da permisos
RUN dos2unix /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Puerto expuesto
EXPOSE 8000

# Script de ejecución inicial
ENTRYPOINT ["/app/entrypoint.sh"]
