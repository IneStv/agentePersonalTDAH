# app/services/habitsStatisticsService.py - Servicio para calcular estadísticas de hábitos
import io

import matplotlib.pyplot as plt
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func, select
from sqlalchemy.sql.operators import and_, or_

from app.models import Habit, HabitRecord
from app.schemas.habitsStatisticsService import (
    BasicHabitStatistics,
    HabitStatisticsRequest,
    HabitStatisticsResponse,
    HabitStatisticsSimpleResponse,
)


# Otra funcion generara una imagen usando el resultado
def calculateSimpleHabitStatistics(
    request: HabitStatisticsRequest,
    db: Session,
) -> HabitStatisticsSimpleResponse:
    """
    Devuelve un conteo simple de cuántas veces se ha completado cada hábito en el rango de fechas dado.
    """
    # Pasamos a sql
    query = (
        select(
            HabitRecord.habit_id,
            func.count().label("completed_count"),  # Cuantos completados por habito
        )
        .join(
            Habit, Habit.id == HabitRecord.habit_id
        )  # Obtenemos el habito y sus datos
        .where(
            HabitRecord.habit_id.in_(request.habit_ids),  # Debe ser de los solicitados
            HabitRecord.date >= request.start_date,  # Dentro del rango
            HabitRecord.date <= request.end_date,
            or_(
                and_(
                    Habit.booleanMetric.is_(True),  # Si es boolean basta con que sea 1
                    HabitRecord.completion >= 1,
                ),
                and_(
                    Habit.booleanMetric.is_(False),  # Si no debe ser mayor o igual
                    HabitRecord.completion >= Habit.frequencyQuantity,
                ),
            ),
        )
        .group_by(HabitRecord.habit_id)
    )
    result = db.execute(query).fetchall()  # Ejecutamos la sentencia
    result = {
        row.habit_id: row.completed_count for row in result
    }  # Convertir a diccionario
    return HabitStatisticsSimpleResponse(
        start_date=request.start_date, end_date=request.end_date, statistics=result
    )


def calculateHabitStatistics(
    request: HabitStatisticsRequest,
    db: Session,
) -> HabitStatisticsResponse:
    """
    Devuelve una lista de fechas y conteos de completados para cada hábito en el rango de fechas dado.
    """
    # OBtenemos dentro de la fecha cuales cumplen
    query = (
        select(
            HabitRecord.habit_id,
            HabitRecord.date,
            HabitRecord.completion,
            Habit.booleanMetric,
        )
        .join(
            Habit, Habit.id == HabitRecord.habit_id
        )  # Obtenemos el habito y sus datos
        .where(
            HabitRecord.habit_id.in_(request.habit_ids),  # Debe ser de los solicitados
            HabitRecord.date >= request.start_date,  # Dentro del rango
            HabitRecord.date <= request.end_date,
        )
        .order_by(
            HabitRecord.habit_id,
            HabitRecord.date,
        )
    )
    result = db.execute(query).fetchall()  # Ejecutamos la sentencia
    result_dict = {}
    for row in result:
        if row.habit_id not in result_dict:
            result_dict[row.habit_id] = []
        value = bool(row.completion) if row.booleanMetric else row.completion
        result_dict[row.habit_id].append(
            BasicHabitStatistics(date=row.date, count=value)
        )
    return HabitStatisticsResponse(
        start_date=request.start_date, end_date=request.end_date, statistics=result_dict
    )


def generateImageFromStatistics(
    Statistics: HabitStatisticsResponse, db_session: Session
) -> bytes:
    """
    Genera una imagen a partir de las estadísticas de hábitos. Usando matplotlib
    """
    plt.figure(figsize=(10, 6))
    for habit_id, stats in Statistics.statistics.items():
        dates = np.array(
            [stat.date for stat in stats], dtype="datetime64"
        )  # Convertir a formato datetime para matplotlib
        counts = np.array([stat.count for stat in stats])
        # Obtenemos el habito
        habit = db_session.query(Habit).filter(Habit.id == habit_id).first()
        if habit is None:
            continue  # Si no encontramos el habito, saltamos
        plt.plot(
            dates, counts, marker=None, label=f"Habit {habit.name} (ID: {habit_id})"
        )
    plt.xlabel("Date")
    plt.ylabel("Completion Count")
    plt.title("Habit Completion Over Time")
    plt.legend()
    plt.grid()
    # Guardar la imagen en un buffer
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close()  # Cerramos la figura para liberar memoria
    buf.seek(0)
    binary_image = buf.read()
    buf.close()
    return binary_image


def generateImageFromSimpleStatistics(
    Statistics: HabitStatisticsSimpleResponse, db_session: Session
) -> bytes:
    """
    Genera una imagen a partir de las estadísticas simples de hábitos. Usando matplotlib
    """
    plt.figure(figsize=(10, 6))
    habit_names = []
    habit_ids = list(Statistics.statistics.keys())
    for habit_id in habit_ids:
        habit = db_session.query(Habit).filter(Habit.id == habit_id).first()
        if habit is not None:
            habit_names.append(f"{habit.name} (ID: {habit_id})")
        else:
            habit_names.append(f"ID {habit_id}")

    counts = list(Statistics.statistics.values())
    plt.bar(habit_names, counts, color="skyblue")
    plt.xlabel("Habits")
    plt.ylabel("Completion Count")
    plt.title("Total Habit Completions")
    # plt.xticks(habit_ids)  # Aseguramos que los IDs sean visibles en el eje x
    plt.grid(axis="y")
    # Guardar la imagen en un buffer
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close()  # Cerramos la figura para liberar memoria
    buf.seek(0)
    binary_image = buf.read()
    buf.close()
    return binary_image
