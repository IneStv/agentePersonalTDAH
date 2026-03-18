# 🗄️ Configuración de Base de Datos y Variables de Entorno

## 📋 Configuración Inicial

### 1. Crear archivo de variables de entorno

Copia el archivo de ejemplo y configúralo:

```bash
cp .env.example .env
```

Edita `.env` con tus valores:

```env
# Configuración de la aplicación
APP_NAME=Personal Agent API
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=False

# PostgreSQL
POSTGRES_USER=postgres
POSTGRES_PASSWORD=tu_password_seguro_aqui
POSTGRES_SERVER=db
POSTGRES_PORT=5432
POSTGRES_DB=agente_personal

# Seguridad
SECRET_KEY=genera_una_clave_secreta_aleatoria
```

⚠️ **IMPORTANTE**: El archivo `.env` está en `.gitignore` y **NUNCA** debe ser commiteado al repositorio.

## 🐳 Uso con Docker

### Iniciar servicios (App + PostgreSQL)

```bash
docker-compose up -d
```

Esto iniciará:
- PostgreSQL en puerto 5432
- Tu aplicación en puerto 8000

### Ver logs

```bash
# Todos los servicios
docker-compose logs -f

# Solo la aplicación
docker-compose logs -f app

# Solo la base de datos
docker-compose logs -f db
```

### Detener servicios

```bash
docker-compose down
```

### Detener y eliminar volúmenes (⚠️ BORRA LA BASE DE DATOS)

```bash
docker-compose down -v
```

## 🔧 Desarrollo Local (sin Docker)

### 1. Instalar PostgreSQL localmente

```bash
# Windows: Descargar desde https://www.postgresql.org/download/windows/
# macOS: brew install postgresql
# Linux: sudo apt-get install postgresql
```

### 2. Configurar .env para desarrollo local

```env
POSTGRES_SERVER=localhost  # Cambiar de 'db' a 'localhost'
POSTGRES_USER=postgres
POSTGRES_PASSWORD=tu_password
POSTGRES_PORT=5432
POSTGRES_DB=agente_personal
```

### 3. Instalar dependencias

```bash
pip install -r requeriments.txt
```

### 4. Ejecutar la aplicación

```bash
python main.py
```

## 🗃️ Migraciones de Base de Datos con Alembic

### Configurar Alembic

1. Edita `alembic.ini` y configura la URL de la base de datos:

```ini
# Comentar la línea sqlalchemy.url
# sqlalchemy.url = driver://user:pass@localhost/dbname
```

2. En `migrations/env.py`, asegúrate de importar:

```python
from app.core.database import Base
from app.core.config import settings
from app.models import *  # Importa todos los modelos

config.set_main_option('sqlalchemy.url', settings.DATABASE_URL)
target_metadata = Base.metadata
```

### Crear una migración

```bash
alembic revision --autogenerate -m "Descripción del cambio"
```

### Aplicar migraciones

```bash
alembic upgrade head
```

### Ver historial de migraciones

```bash
alembic history
```

## 🏗️ Crear Modelos de Base de Datos

Ejemplo en `app/models/example.py`:

```python
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class MiModelo(Base):
    __tablename__ = "mi_tabla"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

Luego importa en `app/models/__init__.py`:

```python
from app.models.example import MiModelo
__all__ = ["MiModelo"]
```

## 🔍 Usar la Base de Datos en Endpoints

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import User

router = APIRouter()

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users

@router.post("/users")
def create_user(user_data: dict, db: Session = Depends(get_db)):
    user = User(**user_data)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
```

## ✅ Verificar Conexión

Accede a: `http://localhost:8000/health`

Deberías ver algo como:

```json
{
  "status": "ok",
  "database": "connected",
  "config": {
    "app_name": "Personal Agent API",
    "db_server": "db",
    "db_name": "agente_personal"
  }
}
```

## 🔐 Seguridad

### Generar SECRET_KEY

```python
import secrets
print(secrets.token_urlsafe(32))
```

Copia el resultado a tu archivo `.env`.

### Acceder a la base de datos en Docker

```bash
docker-compose exec db psql -U postgres -d agente_personal
```

Comandos útiles en psql:
- `\dt` - Listar tablas
- `\d nombre_tabla` - Ver estructura de una tabla
- `\q` - Salir

## 🌍 Variables de Entorno Disponibles

| Variable | Descripción | Valor por defecto |
|----------|-------------|-------------------|
| `APP_NAME` | Nombre de la aplicación | Personal Agent API |
| `APP_HOST` | Host del servidor | 0.0.0.0 |
| `APP_PORT` | Puerto del servidor | 8000 |
| `DEBUG` | Modo debug | False |
| `POSTGRES_USER` | Usuario PostgreSQL | postgres |
| `POSTGRES_PASSWORD` | Contraseña PostgreSQL | postgres |
| `POSTGRES_SERVER` | Servidor PostgreSQL | db |
| `POSTGRES_PORT` | Puerto PostgreSQL | 5432 |
| `POSTGRES_DB` | Nombre de la base de datos | agente_personal |
| `SECRET_KEY` | Clave secreta para JWT | (debe cambiar) |
| `ALGORITHM` | Algoritmo de encriptación | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Expiración de tokens | 30 |

## 🚀 Pasos Rápidos

1. `cp .env.example .env` y editarlo
2. `docker-compose up -d`
3. Visitar `http://localhost:8000/health`
4. ¡Listo! 🎉
