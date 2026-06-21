import tests.llm_tests.funcs as funcs

TESTS: list[dict] = [
    {
        "id": 1,
        "question": "Anota que a partir de mañana tengo una reunion semanalmente (titulo: Reunion semanal), devuelve el id con el formato {ID: 1234}",
        "func": funcs.test1,
    },
    {
        "id": 2,
        "question": 'Podrias darme toda la informacion del evento de mañana, en formato json {"evento": {"id":1,...}}',
        "func": funcs.test2,
    },
]
"""
    {
        "id": 3,
        "question": "Actualiza el nombre del evento de mañan a Reunion muy buena",
        "func": funcs.test3,
    },
    {
        "id": 4,
        "question": "Borra el evento de mañan y dame su id {ID: 1234}",
        "func": funcs.test4,
    },
]
"""
