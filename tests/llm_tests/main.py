import sys
from os import environ, path
from time import time

# Ensure project root is on sys.path so `app` package is importable in tests
sys.path.insert(0, path.abspath(path.join(path.dirname(__file__), "../..")))

from airunner.airunner import AirunnerFactory
from tests.llm_tests.questions import TESTS
from tests.llm_tests.utils import (
    POSTGRES_DB,
    POSTGRES_PORT,
    POSTGRES_SERVER,
    LLMTestResult,
    count_tool_usage,
    get_db,
    modelResult,
    resetDataBase,
)

# Cargamos el .env

TOKEN = environ["LM_API_TOKEN"]
URL = environ["LM_API_URL"]
INITIAL_PROMPT = """
    <IMPORTANTE>Usa getTodayDate para obtener la fecha actual
    Eres el secretario profesional del usuario mantienes sus eventos contesta en español
    y usa siempre herramientas para obtener datos o información. Si algo no existe entonces di que no existe.
    Si no conoces una id buscala usando el nombre. Debes realizar las acciones al momento, sin pedir datos adicionales (genera datos por defecto en base al contexto)<IMPORTANTE>
    """  # Ya que es un test, intentamos forzar a que no pregunte nada y simplemente responda
MCP = "mcp/agente-personal"
MAX_TOKENS = 32000
API_TYPE = "lmstudio"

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
print(f"BBDD: postgresql+psycopg://{POSTGRES_SERVER}:{POSTGRES_PORT}/{POSTGRES_DB}")
print("___________________________________")
print("Modelos a testear: ")
for modelName in models:
    print(modelName)
for modelName in models:
    print("___________________________________")
    print("Test del modelo " + modelName)
    print("Reiniciando Base de datos...")
    try:
        resetDataBase()
    except Exception as e:
        print("Error al reiniciar la base de datos: " + str(e))
        continue
    print("Base de datos reiniciada.")
    print("Intentando cargar el modelo " + modelName)
    modelResultVar: modelResult = modelResult(model=modelName, tests={})
    if lmstudio.load_model(modelName):
        print("Se ha cargado el modelo " + modelName)
        db = get_db()
        for test in TESTS:
            print("Preguntando test " + str(test["id"]))
            print("Pregunta: " + test["func"].__doc__)
            # Medimos el tiempo
            try:
                start = time()
                result = lmstudio.respond(test["func"].__doc__)
                end = time()
            except Exception as e:
                print("Error al preguntar: " + str(e))
                break
            print(modelName + " ha respondido:")
            message = result["output"][-1]["content"]
            tool_usage: dict[str, int] = count_tool_usage(result)
            stats = result[
                "stats"
            ]  # input_tokens, total_output_tokens, reasoning_output_tokens, tokens_per_second
            print(message)
            print("Tool usage: " + str(tool_usage))
            try:
                precision, calidad, formato = test["func"](
                    message.strip(), tool_usage, db
                )
                testResult = LLMTestResult(
                    time=end - start,
                    precision=precision,
                    calidad=calidad,
                    formato=formato,
                )
                modelResultVar.tests[test["id"]] = testResult
            except Exception as e:
                print("Error al evaluar la respuesta: " + str(e))
        db.close()
        allResults[modelName] = modelResultVar
        lmstudio.unload_model(modelName)
    else:
        print("No se ha podido cargar el modelo " + modelName)

# Imprimimos todos los resultados
print("Resultados finales:")
for modelName, modelResultVar in allResults.items():
    print(modelResultVar.toString())
