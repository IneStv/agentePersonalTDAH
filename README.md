# 🤖 Agente Personal - API con MCP

API personal con integración de MCP (Model Context Protocol) y base de datos PostgreSQL.

## 🚀 Inicio Rápido

### Con Docker Compose (Recomendado)

1. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   ```
   Edita `.env` con tus valores (especialmente `POSTGRES_PASSWORD` y `SECRET_KEY`)

2. **Iniciar servicios:**
   ```bash
   docker-compose up --build -d
   ```

3. **Verificar que funciona:**
   ```bash
   curl http://localhost:8000/health
   ```

4. **Ver logs:**
   ```bash
   docker-compose logs -f
   ```

5. **Detener servicios:**
   ```bash
   docker-compose down
   ```

6. **Ejectura tests:**
   ```bash
   docker run --rm agentepersonal-app uv run pytest -v;
   ```
7. **Ejecutar Tests de cobertura:**
  ```bash
  uv run pytest -v --cov=$(pwd) --cov-report html; xdg-open htmlcov/index.html
  ```

8. **Despliegue en produccion**
  NO realizar sin cambios mayores, ya que no hay seguridad alguna implementada.

# Lm studio
Descargar LmStudio de la web oficial [aquí](https://lmstudio.ai/download)  
Descargar uno de los LLMs recomendados por ejemplo `qwen/qwen3.5-9b`,  
se debe configurar con mas de 8000 tokens de contexto.  
Configurar el mcp.json de la siguiente manera:
```json
{
  "mcpServers": {
    "agentePersonal": {
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```
esto permitira al llm acceder al mcp
  
### Con Docker (Manual - No recomendado)

```bash
# Construir imagen
docker build -t agente-personal .

# Ejecutar (necesitas PostgreSQL aparte)
docker run --name miAgente -p 8000:8000 --env-file .env agente-personal
```

## 📚 Documentación

- API Docs: `http://localhost:8000/docs` (cuando la app esté corriendo)
- MCP Endpoint: `http://localhost:8000/mcp/`

## 🏗️ Estructura del Proyecto

```
agentePersonal/
├── app/
│   ├── api/          # Endpoints de FastAPI
│   ├── core/         # Configuración y base de datos
│   ├── models/       # Modelos de SQLAlchemy
│   ├── services/     # Lógica de negocio
│   └── utils/        # Utilidades
├── migrations/       # Migraciones de Alembic
├── tests/            # Tests
├── main.py           # Punto de entrada
├── dockerfile        # Configuración de Docker
├── docker-compose.yml # Orquestación de servicios
└── .env.example      # Plantilla de variables de entorno
```

## 🔧 Desarrollo

### Configurar entorno local usando uv

```bash
# Descargar dependencias
uv sync --frozen --no-cache
# Ejecutar, para esto hay que configurar el acceso a la base de datos
fastapi dev --entrypoint app.main:true_app --port 8000 --host localhost
```

### Ejecutar en desarrollo

```bash
python main.py
```

### Migraciones de Base de Datos

```bash
# Crear una nueva migración
alembic revision --autogenerate -m "Descripción del cambio"

# Aplicar migraciones
alembic upgrade head

# Ver historial
alembic history
```

## 🌐 Endpoints Principales

- `POST /api/auth/register` - Registra una cuenta con email y contraseña; el nombre de usuario es opcional
- `POST /api/auth/login` - Inicia sesión y devuelve un token Bearer
- `GET /api/` - Información de la API
- `GET /api/health` - Estado de la aplicación y base de datos
- `GET /api/docs` - Documentación interactiva (Swagger)
- `GET /mcp/` - Endpoint MCP para LLMs

Las contraseñas se guardan como hashes y las sesiones guardan el hash del token.

## 📝 Variables de Entorno

Ver [.env.example](.env.example) para la lista completa de variables disponibles.

**Variables principales:**
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` - Configuración de PostgreSQL
- `APP_PORT` - Puerto de la aplicación (default: 8000)
- `SECRET_KEY` - Clave secreta para JWT (Preparacion a futuro)

## 🔐 Seguridad

⚠️ **IMPORTANTE:**
- Nunca commitees el archivo `.env`
- Cambia `SECRET_KEY` en producción
- Usa contraseñas seguras para PostgreSQL

## 📦 Tecnologías

- **FastAPI** - Framework web moderno y rápido
- **FastMCP** - Integración del Model Context Protocol
- **PostgreSQL** - Base de datos relacional
- **SQLAlchemy** - ORM para Python
- **Alembic** - Migraciones de base de datos
- **Docker** - Containerización
- **Uvicorn** - Servidor ASGI
