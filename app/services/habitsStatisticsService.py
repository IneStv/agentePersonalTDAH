# app/services/habitsStatisticsService.py - Servicio para calcular estadísticas de hábitos
from collections import defaultdict
from datetime import date, datetime, timedelta
from io import BytesIO

import numpy as np
from matplotlib.figure import Figure
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func, select
from sqlalchemy.sql.operators import and_, or_

from app.models import FrequencyEnum, Habit, HabitRecord
from app.schemas.habitsStatistics import (
    BasicHabitStatistics,
    HabitStatisticsRequest,
    HabitStatisticsResponse,
    HabitStatisticsSimpleResponse,
)
from app.services.habitsService import HabitsException


# Lunes
def to_week(dt: date) -> date:
    return dt - timedelta(days=dt.weekday())


def to_month(dt: date) -> date:
    return dt.replace(day=1)


def to_year(dt: date) -> date:
    return dt.replace(month=1, day=1)


# Para agrupar
def normalize_date(dt: datetime, group_by: FrequencyEnum) -> datetime:
    if group_by == FrequencyEnum.weekly:
        return dt - timedelta(days=dt.weekday())
    elif group_by == FrequencyEnum.monthly:
        return dt.replace(day=1)
    elif group_by == FrequencyEnum.yearly:
        return dt.replace(month=1, day=1)
    else:
        return dt


# Otra funcion generara una imagen usando el resultado
def calculateSimpleHabitStatistics(
    request: HabitStatisticsRequest,
    db: Session,
) -> HabitStatisticsSimpleResponse:
    """
    Devuelve un conteo simple de cuántas veces se ha completado cada hábito en el rango de fechas dado.
    """
    # Comprobamos que start_date < a end_date
    if request.start_date > request.end_date:
        raise HabitsException("start_date debe ser menor a end_date")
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
    Devuelve un conteo detallado de cuántas veces se ha completado cada hábito
    Permite agrupar por día, semana, mes o año según el parámetro group_by en HabitStatisticsRequest
    """
    # Comprobamos que start_date < a end_date
    if request.start_date > request.end_date:
        raise HabitsException("start_date debe ser menor a end_date")
    query = (
        select(
            HabitRecord.habit_id,
            HabitRecord.date,
            HabitRecord.completion,
        )
        .join(Habit, Habit.id == HabitRecord.habit_id)
        .where(
            HabitRecord.habit_id.in_(request.habit_ids),
            HabitRecord.date >= request.start_date,
            HabitRecord.date <= request.end_date,
        )
        .order_by(HabitRecord.habit_id, HabitRecord.date)
    )

    result = db.execute(query).fetchall()

    grouped: dict[int, dict] = defaultdict(lambda: defaultdict(int))
    # estructura: {habit_id: {date: count}}

    for row in result:
        grouped_date = normalize_date(row.date, request.group_by)

        grouped[row.habit_id][grouped_date] += row.completion

    # convertir a DTO
    result_dict: dict[int, list[BasicHabitStatistics]] = {}

    for habit_id, date_map in grouped.items():
        result_dict[habit_id] = [
            BasicHabitStatistics(date=date, count=count)
            for date, count in sorted(date_map.items())
        ]

    return HabitStatisticsResponse(
        start_date=request.start_date,
        end_date=request.end_date,
        statistics=result_dict,
    )


def generateImageFromStatistics(
    Statistics: HabitStatisticsResponse, db_session: Session
) -> BytesIO:
    """
    Genera una imagen a partir de las estadísticas de hábitos. Usando matplotlib
    """
    fig = Figure(figsize=(10, 6))
    ax = fig.subplots()
    dates = None
    try:
        for habit_id, stats in Statistics.statistics.items():
            dates = np.array(
                [stat.date for stat in stats], dtype="datetime64"
            )  # Convertir a formato datetime para matplotlib
            counts = np.array([stat.count for stat in stats])
            # Obtenemos el habito
            habit = db_session.query(Habit).filter(Habit.id == habit_id).first()
            if habit is None:
                continue  # Si no encontramos el habito, saltamos
            ax.plot(
                dates, counts, marker=None, label=f"Habit {habit.name} (ID: {habit_id})"
            )
        ax.set_xlabel("Date")
        if dates is not None:  # Si no hay fechas, no intentamos configurar los ticks
            step = max(1, len(dates) // 10)
            ax.set_xticks(dates[::step])
            ax.tick_params(axis="x", labelrotation=15)
        ax.set_ylabel("Value")
        ax.set_title("Habit Completion Over Time")
        ax.legend()
        ax.grid()
        buf = BytesIO()
        fig.savefig(buf, format="png")
    except Exception as e:
        raise HabitsException(f"Error al generar la imagen: {str(e)}")
    finally:
        fig.clear()
    buf.seek(0)
    return buf


def generateImageFromSimpleStatistics(
    Statistics: HabitStatisticsSimpleResponse, db_session: Session
) -> BytesIO:
    """
    Genera una imagen a partir de las estadísticas simples de hábitos. Usando matplotlib
    """
    fig = Figure(figsize=(10, 6))
    ax = fig.subplots()
    habit_names = []
    habit_ids = list(Statistics.statistics.keys())
    try:
        for habit_id in habit_ids:
            habit = db_session.query(Habit).filter(Habit.id == habit_id).first()
            if habit is not None:
                habit_names.append(f"{habit.name} (ID: {habit_id})")
            else:
                habit_names.append(f"ID {habit_id}")

        counts = list(Statistics.statistics.values())
        ax.bar(habit_names, counts, color="skyblue")
        ax.set_xlabel("Habits")
        ax.set_ylabel("Completion Count")
        ax.set_title("Total Habit Completions")
        # plt.xticks(habit_ids)  # Aseguramos que los IDs sean visibles en el eje x
        ax.grid(axis="y")
        # Guardar la imagen en un buffer
        buf = BytesIO()
        fig.savefig(buf, format="png")
    except Exception as e:
        raise HabitsException(f"Error al generar la imagen: {str(e)}")
    finally:
        fig.clear()  # Cerramos la figura para liberar memoria
    buf.seek(0)
    return buf
