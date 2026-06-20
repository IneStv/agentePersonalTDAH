import sys
from dataclasses import dataclass, field
from os import environ, path
from time import time

from dotenv import load_dotenv

from app.core.database import Base, engine, get_db
from app.initial import initialize_database

# Ensure project root is on sys.path so `app` package is importable in tests
sys.path.insert(0, path.abspath(path.join(path.dirname(__file__), "../..")))

from airunner.airunner import AirunnerFactory
from tests.llm_tests.questions import TESTS

# Cargamos el .env
load_dotenv()
TOKEN = environ["LM_API_TOKEN"]
URL = environ["LM_API_URL"]
INITIAL_PROMPT = """
    <IMPORTANTE>Usa getTodayDate para obtener la fecha actual
    Eres el secretario profesional del usuario mantienes sus eventos contesta en español
    y usa siempre herramientas para obtener datos o información. Si algo no existe entonces di que no existe.
    Si no conoces una id buscala usando el nombre<IMPORTANTE>
    """
MCP = "mcp/agente-personal"
MAX_TOKENS = 32000
API_TYPE = "lmstudio"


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


def restDataBase():
    """Reinicia la base de datos"""
    Base.metadata.drop_all(bind=engine)
    initialize_database()


lmstudio = AirunnerFactory(
    api_type=API_TYPE, url=URL, api_key=TOKEN
)  # Apuntamos al proxy
models = ["qwen/qwen3.5-9b", "google/gemma-4-e4b"]
lmstudio.addMCPServer(MCP)
lmstudio.setMaxTokens(MAX_TOKENS)
lmstudio.setInitialPrompt(INITIAL_PROMPT)

allResults: dict[str, modelResult] = {}

print("Iniciando tests de LLM")
print("Configuracion:")
print("URL: " + URL)
print("MCP: " + MCP)
print("Max tokens:" + str(MAX_TOKENS))
print("Initial prompt: " + INITIAL_PROMPT)
print("___________________________________")
print("Modelos a testear: ")
for modelName in models:
    print(modelName)

for modelName in models:
    print("Reiniciando Base de datos...")
    try:
        restDataBase()
    except Exception as e:
        print("Error al reiniciar la base de datos: " + str(e))
        continue
    print("Base de datos reiniciada.")
    print("Intentando cargar el modelo " + modelName)
    modelResultVar: modelResult = modelResult(model=modelName, tests={})
    if lmstudio.load_model(modelName):
        print("Se ha cargado el modelo " + modelName)
        for test in TESTS:
            print("Preguntando test " + str(test["id"]))
            # Medimos el tiempo
            try:
                start = time()
                result = lmstudio.respond(test["question"])
                end = time()
            except Exception as e:
                print("Error al preguntar: " + str(e))
                break
            print(modelName + " ha respondido:")
            print(result)
            try:
                (precision, calidad, formato) = test["func"](result.strip(), get_db)
                testResult = LLMTestResult(
                    time=end - start,
                    precision=precision,
                    calidad=calidad,
                    formato=formato,
                )
                modelResultVar.tests[test["id"]] = testResult
            except Exception as e:
                print("Error al evaluar la respuesta: " + str(e))
        allResults[modelName] = modelResultVar
    else:
        print("No se ha podido cargar el modelo " + modelName)

# Imprimimos todos los resultados
print("Resultados finales:")
for modelName, modelResultVar in allResults.items():
    print(modelResultVar.toString())
