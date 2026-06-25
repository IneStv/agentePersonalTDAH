import tests.llm_tests.funcs as funcs

TESTS = sorted(
    (
        {
            "id": int(name.removeprefix("test")),
            "func": func,
        }
        for name, func in vars(funcs).items()
        if callable(func) and name.startswith("test") and name[4:].isdigit()
    ),
    key=lambda x: x["id"],
)
