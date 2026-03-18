FROM python:3.13-slim

WORKDIR /app

# Instalar dependencias del sistema necesarias para PostgreSQL
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requeriments.txt .
RUN pip install --no-cache-dir -r requeriments.txt

COPY . .

EXPOSE 8000

# Las variables de entorno se pasan desde docker-compose.yml o -e en docker run
CMD ["python", "main.py"]