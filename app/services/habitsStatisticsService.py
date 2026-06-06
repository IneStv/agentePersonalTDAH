# app/services/habitsStatisticsService.py - Servicio para calcular estadísticas de hábitos
from datetime import datetime, timedelta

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

"""
La APP debe poder realizar ciertas gráficas y calcular ciertos estadísticos
(devolverá una imagen en caso de que se genere una gráfica)
● Estadísticas de hábitos, que permita agrupar por días, semanas o meses
y mostrar una gráfica de la frecuencia en ese periodo de ciertos hábitos
seleccionados (p.e. ver cuantas veces he ido al gimnasio y a la vez
cuantas veces he comido en un restaurante de comida rápida)
"""


# Otra funcion generara una imagen usando el resultado
def calculateSimpleHabitStatistics(
    request: HabitStatisticsRequest,
    db: Session,
) -> HabitStatisticsSimpleResponse:
    """
    Devuelve un conteo simple de cuántas veces se ha completado cada hábito dado en el rango de fechas dado.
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
    Devuelve una lista de fechas y conteos de completados para cada hábito dado en el rango de fechas dado.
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
        .join(Habit, Habit.id == HabitRecord.habit_id)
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
