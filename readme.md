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
   docker-compose up -d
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
   docker run --rm agentepersonal-app pytest
   ```
### Con Docker (Manual - No recomendado)

```bash
# Construir imagen
docker build -t agente-personal .

# Ejecutar (necesitas PostgreSQL aparte)
docker run --name miAgente -p 8000:8000 --env-file .env agente-personal
```

## 📚 Documentación

- **[DATABASE_SETUP.md](DATABASE_SETUP.md)** - Guía completa de configuración de base de datos y variables de entorno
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

### Configurar entorno local

```bash
# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat
# Linux/Mac:
source .venv/bin/activate

# Instalar dependencias
pip install -r requeriments.txt

# Configurar .env para desarrollo local
cp .env.example .env
# Editar .env y cambiar POSTGRES_SERVER=localhost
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

## 🧪 Tests

```bash
pytest
```

## 🌐 Endpoints Principales

- `GET /api/` - Información de la API
- `GET /api/health` - Estado de la aplicación y base de datos
- `GET /api/docs` - Documentación interactiva (Swagger)
- `GET /mcp/` - Endpoint MCP para LLMs

## 📝 Variables de Entorno

Ver [.env.example](.env.example) para la lista completa de variables disponibles.

**Variables principales:**
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` - Configuración de PostgreSQL
- `APP_PORT` - Puerto de la aplicación (default: 8000)
- `SECRET_KEY` - Clave secreta para JWT (¡cámbiala en producción!)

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

## 🤝 Contribuir

1. Crea una rama: `git checkout -b feature/nueva-funcionalidad`
2. Haz commit: `git commit -am 'Añadir nueva funcionalidad'`
3. Push: `git push origin feature/nueva-funcionalidad`
4. Crea un Pull Request

## 📄 Licencia

[Añadir licencia]