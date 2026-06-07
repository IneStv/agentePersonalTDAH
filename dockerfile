FROM python:3.14-slim
# Instala UV
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
# Evita que UV intente instalar dependencias de desarrollo, actualmente no configurado
ENV UV_NO_DEV=1
ENV PYTHONPATH=/app
WORKDIR /app

# Copia el proyecto al contenedor y instala las dependencias
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-cache

COPY app app
COPY migrations migrations
EXPOSE 8000

# Las variables de entorno se pasan desde docker-compose.yml o -e en docker run # "app/main.py"
CMD ["/app/.venv/bin/fastapi", "run", "--entrypoint", "app.main:true_app", "--port", "8000", "--host", "0.0.0.0"]
