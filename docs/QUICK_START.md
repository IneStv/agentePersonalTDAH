# 🚀 Guía Rápida - Comandos Esenciales

## Configuración Inicial (Solo una vez)

```bash
# 1. Copiar archivo de variables de entorno
cp .env.example .env

# 2. Editar .env con tus valores
# Windows: notepad .env
# Linux/Mac: nano .env

# 3. Iniciar servicios
docker-compose up -d
```

## Comandos Docker Compose

```bash
# Iniciar servicios
docker-compose up -d

# Ver logs en tiempo real
docker-compose logs -f

# Logs solo de la aplicación
docker-compose logs -f app

# Logs solo de la base de datos
docker-compose logs -f db

# Detener servicios
docker-compose down

# Reiniciar servicios
docker-compose restart

# Reconstruir y reiniciar
docker-compose up -d --build

# Ver estado de los servicios
docker-compose ps

# Detener y eliminar TODO (incluida la base de datos)
docker-compose down -v
```

## Acceder a la Base de Datos

```bash
# Acceder a PostgreSQL dentro del contenedor
docker-compose exec db psql -U postgres -d agente_personal

# Dentro de psql:
# \dt                    # Listar tablas
# \d nombre_tabla        # Ver estructura de tabla
# SELECT * FROM users;   # Consultar datos
# \q                     # Salir
```

## Migraciones de Base de Datos

```bash
# Dentro del contenedor de la app
docker-compose exec app alembic revision --autogenerate -m "Descripción"
docker-compose exec app alembic upgrade head

# O si estás en desarrollo local:
alembic revision --autogenerate -m "Añadir tabla users"
alembic upgrade head
alembic history
alembic downgrade -1  # Revertir última migración
```

## Desarrollo Local (Sin Docker)

```bash
# Activar entorno virtual
# PowerShell:
.venv\Scripts\Activate.ps1
# CMD:
.venv\Scripts\activate.bat

# Instalar/Actualizar dependencias
pip install -r requeriments.txt

# Ejecutar aplicación
python main.py

# Ejecutar tests
pytest

# Ejecutar tests con cobertura
pytest --cov=app tests/
```

## Endpoints Útiles

```bash
# Health check
curl http://localhost:8000/health

# Documentación interactiva
# Abrir en navegador: http://localhost:8000/docs

# Endpoint principal
curl http://localhost:8000/

# MCP endpoint
curl http://localhost:8000/mcp/
```

## Troubleshooting

```bash
# Ver qué está usando el puerto 8000
# Windows PowerShell:
Get-NetTCPConnection -LocalPort 8000
# Linux/Mac:
lsof -i :8000

# Eliminar todos los contenedores y volúmenes
docker-compose down -v
docker system prune -a

# Reconstruir desde cero
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d

# Ver logs de error
docker-compose logs --tail=100 app

# Entrar al contenedor de la app
docker-compose exec app /bin/bash
```

## Generar SECRET_KEY

```bash
# Método 1: Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Método 2: PowerShell
[System.Convert]::ToBase64String((1..32 | ForEach-Object { Get-Random -Maximum 256 }))

# Copiar el resultado a .env en la línea SECRET_KEY=
```

## Backup de Base de Datos

```bash
# Crear backup
docker-compose exec db pg_dump -U postgres agente_personal > backup.sql

# Restaurar backup
docker-compose exec -T db psql -U postgres agente_personal < backup.sql
```

## Variables de Entorno Importantes

```env
# Desarrollo
DEBUG=True
POSTGRES_SERVER=db           # 'db' para Docker, 'localhost' para local

# Producción
DEBUG=False
SECRET_KEY=<genera-una-clave-segura>
POSTGRES_PASSWORD=<contraseña-segura>
```

## Workflow Típico de Desarrollo

```bash
# 1. Iniciar servicios
docker-compose up -d

# 2. Ver logs
docker-compose logs -f app

# 3. Hacer cambios en el código
# (Los cambios se reflejan automáticamente gracias al volumen montado)

# 4. Si cambias modelos, crear migración
docker-compose exec app alembic revision --autogenerate -m "Cambios"
docker-compose exec app alembic upgrade head

# 5. Tests
docker-compose exec app pytest

# 6. Detener cuando termines
docker-compose down
```
