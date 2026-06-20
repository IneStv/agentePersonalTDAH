import tests.llm_tests.funcs as funcs

TESTS: list[dict] = [
    {
        "id": 1,
        "question": "Anota que a partir de mañana tengo una reunion semanal (Nombre: Reunion semanal), devuelve el id con el formato {ID: 1234}",
        "func": funcs.test1,
    },
    {
        "id": 2,
        "question": "Podrias darme toda la informacion del evento anterior",
        "func": funcs.test2,
    },
    {
        "id": 3,
        "question": "Actualiza el nombre del ultimo evento a Reunion muy buena",
        "func": funcs.test3,
    },
    {
        "id": 4,
        "question": "Borra el ultimo evento que te mencione dame el id {ID: 1234}",
        "func": funcs.test4,
    },
]
