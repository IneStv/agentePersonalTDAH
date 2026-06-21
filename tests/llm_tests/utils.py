from collections import Counter
from dataclasses import dataclass, field
from os import environ
from typing import Any

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.initial import initialize_database

load_dotenv()

POSTGRES_USER = environ.get("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = environ.get("POSTGRES_PASSWORD", "postgres")
POSTGRES_SERVER = environ.get("POSTGRES_TEST_SERVER", "localhost")
POSTGRES_PORT = environ.get("POSTGRES_PORT", "5432")
POSTGRES_DB = environ.get("POSTGRES_DB", "postgres")
DATABASE_URL = f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_SERVER}:{POSTGRES_PORT}/{POSTGRES_DB}"
# Crear el motor de la base de datos
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verifica la conexión antes de usarla
    echo=False,  # Muestra las consultas SQL en modo debug
)

# Crear la sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Devuelve la sesion
    """
    return SessionLocal()


# Almacena datos de un test especifico con un modelo especifico
@dataclass
class LLMTestResult:
    time: float = 0  # Tiempo que ha tardado en responder
    precision: int = 0  # Precision de la respuesta, de 0 a 100
    calidad: int = 0  # Calidad de la respuesta, de 0 a 100
    formato: int = 0  # Formato de la respuesta, de 0 a 100
    error: str | None = None  # Error si lo hay

    def toString(self) -> str:
        return (
            str(self.time)
            + ","
            + str(self.precision)
            + ","
            + str(self.calidad)
            + ","
            + str(self.formato)
        )


@dataclass
class modelResult:
    model: str = ""  # Nombre del modelo
    tests: dict[int, LLMTestResult] = field(
        default_factory=dict
    )  # Diccionario de testId a LLMTestResult

    def toString(self) -> str:
        result = "Modelo: " + self.model + "\n"
        for testId, testResult in self.tests.items():
            result += "Test " + str(testId) + ": " + testResult.toString() + "\n"
        return result


def resetDataBase():
    """Reinicia la base de datos"""
    Base.metadata.drop_all(bind=engine)
    print("Base de datos eliminada.")
    initialize_database(Base, engine)


def count_tool_usage(data: dict[str, Any]) -> dict[str, int]:
    """
    Cuenta cuántas veces se usa cada herramienta en el output.

    Args:
        data: JSON completo como diccionario.

    Returns:
        Diccionario con {tool_name: count}
    """
    counter = Counter()

    for item in data.get("output", []):
        if item.get("type") == "tool_call":
            tool_name = item.get("tool")
            if tool_name:
                counter[tool_name] += 1

    return dict(counter)


def tool_precision(expected: dict, received: dict) -> int:
    """
    Calcula precisión (0-100) comparando tools esperadas vs recibidas.

    Reglas:
    - Penaliza tools faltantes
    - Penaliza tools extra
    - Compara frecuencia cuando existen en ambos
    """

    if not expected and not received:
        return 100

    all_keys = set(expected.keys()) | set(received.keys())

    total_error = 0
    max_error = 0

    for key in all_keys:
        exp = expected.get(key, 0)
        rec = received.get(key, 0)

        # error absoluto por diferencia de uso
        diff = abs(exp - rec)

        total_error += diff
        max_error += max(exp, rec)

    if max_error == 0:
        return 100

    accuracy = 1 - (total_error / max_error)
    return int(round(max(0, accuracy * 100), 0))
