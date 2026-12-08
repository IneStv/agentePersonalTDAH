"""
Modelos de eventos/tareas, incluyendo tipos de eventos, estados y repeticiones.
"""

import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

# region Enums


class EffectEnum(enum.Enum):
    none = "none"
    blinking = "blinking"
    underlined = "underlined"
    crossed = "crossed"
    emoji = "emoji"
    smaller = "smaller"
    bigger = "bigger"


class PresentationEnum(enum.Enum):
    arriba_izquierda = "arriba-izquierda"
    arriba_derecha = "arriba-derecha"
    abajo_izquierda = "abajo-izquierda"
    abajo_derecha = "abajo-derecha"
    izquierda = "izquierda"
    derecha = "derecha"
    arriba = "arriba"
    abajo = "abajo"


class FrequencyEnum(enum.Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    yearly = "yearly"


# region Events


class Event(Base):
    """Modelo de evento para registrar eventos"""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", name="fk_events_user_id_users"),
        nullable=True,
        index=True,
    )
    user: Mapped["User | None"] = relationship("User", back_populates="events")
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    end_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    type_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("event_types.id"), nullable=True
    )
    type: Mapped["EventType"] = relationship("EventType", back_populates="events")

    public: Mapped[bool] = mapped_column(Boolean, default=True)
    show_in_tasks: Mapped[bool] = mapped_column(Boolean, default=False)
    color: Mapped[str | None] = mapped_column(
        String(7), nullable=True, default="#ffffff"
    )
    important: Mapped[bool] = mapped_column(Boolean, default=False)

    status_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("event_statuses.id"), nullable=True
    )
    status: Mapped["EventStatus"] = relationship("EventStatus", back_populates="events")

    notification: Mapped[bool] = mapped_column(Boolean, default=False)

    repetition_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("repetitions.id"), nullable=True
    )
    repetition: Mapped["Repetition"] = relationship(
        "Repetition", back_populates="events"
    )

    extraRepeticion: Mapped[str | None] = mapped_column(
        String(6), nullable=True
    )  # Campo extra para información adicional oculta de la repeticion
    # Si es semanal guarda el dia de la semana 0-6, si es mensual el día del mes 1-31, si es anual el día y mes ej. 15/06 o 01/01.

    task_list_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("task_lists.id"), nullable=True
    )
    task_list: Mapped["TaskList"] = relationship(
        "TaskList", back_populates="events"
    )  # Solo si type_id = 0 (tarea)

    def __repr__(self):
        if self.isTask():
            return f"<Task(id={self.id}, title='{self.title}', start_time='{self.start_time}', end_time='{self.end_time}', type_id={self.type_id}, public={self.public}, show_in_tasks={self.show_in_tasks}, color='{self.color}', important={self.important}, status_id={self.status_id}, notification={self.notification}, repetition_id={self.repetition_id}, extraRepeticion='{self.extraRepeticion}', task_list_id={self.task_list_id})>"
        return f"<Event(id={self.id}, title='{self.title}', start_time='{self.start_time}', end_time='{self.end_time}', type_id={self.type_id}, public={self.public}, show_in_tasks={self.show_in_tasks}, color='{self.color}', important={self.important}, status_id={self.status_id}, notification={self.notification}, repetition_id={self.repetition_id}, extraRepeticion='{self.extraRepeticion}', task_list_id={self.task_list_id})>"

    def isTask(self):
        return self.type_id == 0


class EventType(Base):
    """Modelo de tipo de evento para categorizar eventos"""

    __tablename__ = "event_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color: Mapped[str | None] = mapped_column(
        String(7), nullable=True, default="#ffffff"
    )
    effect: Mapped[EffectEnum | None] = mapped_column(
        SqlEnum(EffectEnum), nullable=True, default=EffectEnum.none
    )
    events: Mapped[list["Event"]] = relationship("Event", back_populates="type")

    def __repr__(self):
        return f"<EventType(id={self.id}, name='{self.name}', color='{self.color}', effect='{self.effect}')>"


class EventStatus(Base):
    """Modelo de estado de evento para indicar el estado de un evento"""

    __tablename__ = "event_statuses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    events: Mapped[list["Event"]] = relationship("Event", back_populates="status")

    def __repr__(self):
        return (
            f"<EventStatus(id={self.id}, name='{self.name}', position={self.position})>"
        )


# region Repetition


class Repetition(Base):  # TODO: Ver de cambiarlo a enum a la proxima
    """Modelo de repetición para definir la frecuencia de repetición"""

    __tablename__ = "repetitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    events: Mapped[list["Event"]] = relationship("Event", back_populates="repetition")

    def __repr__(self):
        return f"<Repetition(id={self.id}, name='{self.name}')>"


# region TaskList


class TaskList(Base):
    """Modelo de lista de tareas para organizar tareas en listas"""

    __tablename__ = "task_lists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    special: Mapped[int] = mapped_column(
        Integer, nullable=True, unique=True
    )  # Campo para identificar listas especiales (0 = sin especificar, 1 = hoy, 2 = esta semana, 3 = este mes)
    events: Mapped[list["Event"]] = relationship(
        "Event", back_populates="task_list"
    )  # Las especiales no se pueden eliminar y solo existen las 4 mencionadas, se crean al iniciar la aplicación si no existen
    position: Mapped[int] = mapped_column(
        Integer, nullable=False, unique=True
    )  # Campo para ordenar las listas de tareas

    def __repr__(self):
        return f"<TaskList(id={self.id}, name='{self.name}', special={self.special})>"


# region Metricas


class Metrics(Base):
    """Modelo de métricas para almacenar datos de uso y rendimiento"""

    __tablename__ = "metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", name="fk_metrics_user_id_users"),
        nullable=True,
        index=True,
    )
    user: Mapped["User | None"] = relationship("User", back_populates="metrics")
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    frequency: Mapped["FrequencyEnum"] = mapped_column(
        SqlEnum(FrequencyEnum), nullable=False, default=FrequencyEnum.daily
    )
    presentation: Mapped[PresentationEnum | None] = mapped_column(
        SqlEnum(PresentationEnum), nullable=True, default=PresentationEnum.abajo_derecha
    )
    ask: Mapped[bool] = mapped_column(
        Boolean, default=False
    )  # Si es true se le preguntará al usuario si durante el periodo anterior no establecio un valor a la metrica
    values: Mapped[list["MetricsValue"]] = relationship(
        "MetricsValue",
        back_populates="metric",
        cascade="all, delete-orphan",
        order_by="MetricsValue.timestamp.desc()",
    )  # Relación con los valores de la métrica, se eliminan en cascada al eliminar la métrica
    possible_values: Mapped[list["PossibleMetricValue"]] = relationship(
        "PossibleMetricValue",
        back_populates="metric",
        cascade="all, delete-orphan",
        order_by="PossibleMetricValue.value",
    )  # Relación con los valores posibles de la métrica, se eliminan en cascada al eliminar la métrica

    # Debe tener valores posibles para poder almacenarlo
    def __repr__(self):
        return f"<Metrics(id={self.id}, name='{self.name}')>"


class MetricsValue(Base):
    """Modelo de valor de métrica para almacenar los valores de las métricas en diferentes momentos"""

    __tablename__ = "metrics_values"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    metric_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("metrics.id"), nullable=False
    )
    metric: Mapped["Metrics"] = relationship("Metrics", back_populates="values")
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(timezone.utc)
    )
    value_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("possible_metric_values.id"), nullable=False
    )
    value: Mapped["PossibleMetricValue"] = relationship(
        "PossibleMetricValue", back_populates="metric_values"
    )

    def __repr__(self):
        return f"<MetricsValue(id={self.id}, metric_id={self.metric_id}, value={self.value}, timestamp='{self.timestamp}')>"


class PossibleMetricValue(Base):
    """Modelo de valor posible de métrica para definir los valores posibles de una métrica"""

    __tablename__ = "possible_metric_values"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    metric_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("metrics.id"), nullable=False
    )
    metric: Mapped["Metrics"] = relationship(
        "Metrics", back_populates="possible_values"
    )
    value: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # Nombre descriptivo del valor posible, ej. 1 = bajo, 2 = medio, 3 = alto
    emoji: Mapped[str | None] = mapped_column(
        String(10), nullable=True
    )  # Emoji o cadena asociada al valor posible para su presentación visual
    color: Mapped[str | None] = mapped_column(
        String(7), nullable=True, default="#ffffff"
    )  # Color asociado al valor posible para su presentación visual
    metric_values: Mapped[list["MetricsValue"]] = relationship(
        "MetricsValue", back_populates="value"
    )  # Relación inversa para acceder a los valores de métrica que tienen este valor posible

    def __repr__(self):
        return f"<PossibleMetricValue(id={self.id}, metric_id={self.metric_id}, value={self.value}, name='{self.name}')>"


class Habit(Base):
    """Modelo de hábito para definir hábitos a seguir"""

    __tablename__ = "habits"
    __table_args__ = (
        UniqueConstraint("user_id", "order", name="uq_habits_user_order"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", name="fk_habits_user_id_users"),
        nullable=True,
        index=True,
    )
    user: Mapped["User | None"] = relationship("User", back_populates="habits")
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    frequencyQuantity: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1
    )  # Cantidad de veces que se debe cumplir el hábito en el periodo definido por la frecuencia, ej. 3 veces por semana, 2 veces al día, etc.
    frequency: Mapped[FrequencyEnum] = mapped_column(
        SqlEnum(FrequencyEnum), nullable=False, default=FrequencyEnum.daily
    )
    presentation: Mapped[PresentationEnum | None] = mapped_column(
        SqlEnum(PresentationEnum), nullable=True, default=PresentationEnum.abajo_derecha
    )
    emoji: Mapped[str | None] = mapped_column(
        String(10), nullable=True
    )  # Emoji o cadena asociada al hábito para su presentación visual

    order: Mapped[int] = mapped_column(
        Integer, nullable=False
    )  # Campo para ordenar los hábitos en la presentación

    booleanMetric: Mapped[bool] = mapped_column(
        Boolean, default=False
    )  # Si es true se considerará que el hábito se vera como una metrica booleana, es decir, se registrará si se ha cumplido o no cada día

    habit_records: Mapped[list["HabitRecord"]] = relationship(
        "HabitRecord",
        back_populates="habit",
        cascade="all, delete-orphan",
        order_by="HabitRecord.date.desc()",
    )  # Relación con los registros de hábito

    def __repr__(self):
        return (
            f"<Habit(id={self.id}, name='{self.name}', frequency='{self.frequency}')>"
        )


class HabitRecord(Base):
    """Modelo de registro de hábito para almacenar los registros diarios de cumplimiento de hábitos"""

    __tablename__ = "habit_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    habit_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("habits.id"), nullable=False
    )
    habit: Mapped["Habit"] = relationship("Habit")
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(timezone.utc)
    )
    completion: Mapped[int] = mapped_column(Integer, default=0)
    # Cuanto se ha cumplido del hábito en el día
    # Si es booleaMetric sera 0 o 1

    def __repr__(self):
        return f"<HabitRecord(id={self.id}, habit_id={self.habit_id}, date='{self.date}', completion={self.completion})>"
