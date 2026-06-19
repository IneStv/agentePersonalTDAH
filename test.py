from os import environ

from dotenv import load_dotenv

from airunner.airunner import AirunnerFactory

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

lmstudio = AirunnerFactory(
    api_type="lmstudio", url=URL, api_key=TOKEN
)  # Apuntamos al proxy
models = ["qwen/qwen3.5-9b", "google/gemma-4-e4b"]
lmstudio.addMCPServer("mcp/agente-personal")
lmstudio.setMaxTokens(32000)
lmstudio.setInitialPrompt(INITIAL_PROMPT)

QUESTIONS = [  # Esto deberia ser un diccionario {str, func(result)} y en la funcion se comprueba
    "Anota que a partir de mañana tengo una reunion semanal (Nombre: Reunion semanal), devuelve el id con el formato {ID: 1234}",
    "Podrias darme toda la informacion del evento anterior",
    "Actualiza el nombre del ultimo evento a Reunion muy buena",
    "Borra el ultimo evento",
]

for modelName in models:
    print("Intentando cargar el modelo " + modelName)
    if lmstudio.load_model(modelName):
        print("Se ha cargado el modelo " + modelName)
        for question in QUESTIONS:
            try:
                print("Preguntando: " + question)
                result = lmstudio.respond(question)
                print(modelName + " ha respondido:")
                print(result)
            except Exception as e:
                print("Error al preguntar: " + str(e))
    else:
        print("No se ha podido cargar el modelo " + modelName)
