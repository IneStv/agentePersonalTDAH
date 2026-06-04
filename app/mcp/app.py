from datetime import timezone

from fastmcp import FastMCP


def registerExtras(mcp: FastMCP) -> FastMCP:

    # La IA no lo usa, pero lo dejo por si acaso
    # @mcp.prompt("Que es un evento?")
    @mcp.tool(
        name="whatIsAnEvent", description="Explica qué es un evento de calendario."
    )
    def whatIsAnEvent():
        return (
            "Un evento es una actividad que tiene lugar en un momento específico y puede ser programada en un calendario. "
            "Puede ser algo como una reunión, una cita, una fiesta, un concierto, etc. "
            "Los eventos pueden tener diferentes características como título, fecha de inicio, fecha de fin, tipo de evento, subtipo de evento, "
            "público o privado, descripción, mostrar en tareas, importante, color, estado y notificaciones. "
            "Además, los eventos pueden tener opciones de repetición para eventos recurrentes."
        )

    # @mcp.prompt("Que es un estado de evento?")
    @mcp.tool(
        name="whatIsAEventState", description="Explica qué es un estado de evento."
    )
    def whatIsAEventState():
        return (
            "Un estado de evento es una categoría que describe la situación actual de un evento. "
            "Los estados de evento pueden incluir opciones como 'Pendiente', 'En progreso', 'Completado', 'Cancelado', etc. "
            "Estos estados ayudan a organizar y gestionar los eventos de manera eficiente, permitiendo a los usuarios saber rápidamente el estado de cada evento en su calendario."
        )

    @mcp.tool(
        name="getTodayDate",
        description="Obtiene la fecha actual en formato YYYY-MM-DD.",
    )
    def getTodayDate():
        from datetime import datetime

        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    @mcp.tool(
        name="getWeekday",
        description="Obtiene el día de la semana para una fecha dada en formato YYYY-MM-DD.",
    )
    def getWeekday(date: str):
        from datetime import datetime

        try:
            date_obj = datetime.strptime(date, "%Y-%m-%d")
            return date_obj.strftime("%A")  # Devuelve el día de la semana en inglés
        except ValueError:
            return (
                "Fecha no válida. Por favor, ingresa una fecha en formato YYYY-MM-DD."
            )

    return mcp
