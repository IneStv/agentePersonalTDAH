"""
Modelos de eventos/tareas, incluyendo tipos de eventos, estados y repeticiones.
"""

from datetime import datetime
from sqlalchemy import ForeignKey, Integer, String, DateTime, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import enum
from sqlalchemy import Enum as SqlEnum

class Event(Base):
    """Modelo de evento para registrar eventos"""
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    type_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("event_types.id"), nullable=True)
    type: Mapped["EventType"] = relationship("EventType", back_populates="events")

    public: Mapped[bool] = mapped_column(Boolean, default=True)
    show_in_tasks: Mapped[bool] = mapped_column(Boolean, default=False)
    color: Mapped[str | None] = mapped_column(String(7), nullable=True, default="#ffffff")
    important: Mapped[bool] = mapped_column(Boolean, default=False)

    status_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("event_statuses.id"), nullable=True)
    status: Mapped["EventStatus"] = relationship("EventStatus", back_populates="events")

    notification: Mapped[bool] = mapped_column(Boolean, default=False)

    repetition_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("repetitions.id"), nullable=True)
    repetition: Mapped["Repetition"] = relationship("Repetition", back_populates="events")

    extraRepeticion: Mapped[str | None] = mapped_column(String(6), nullable=True)  # Campo extra para información adicional oculta de la repeticion
    # Si es semanal guarda el dia de la semana 0-6, si es mensual el día del mes 1-31, si es anual el día y mes ej. 15/06 o 01/01.

    task_list_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("task_lists.id"), nullable=True)
    task_list: Mapped["TaskList"] = relationship("TaskList", back_populates="events")# Solo si type_id = 0 (tarea)
    
    def __repr__(self):
        if self.isTask():
            return  f"<Task(id={self.id}, title='{self.title}', start_time='{self.start_time}', end_time='{self.end_time}', type_id={self.type_id}, public={self.public}, show_in_tasks={self.show_in_tasks}, color='{self.color}', important={self.important}, status_id={self.status_id}, notification={self.notification}, repetition_id={self.repetition_id}, extraRepeticion='{self.extraRepeticion}', task_list_id={self.task_list_id})>"
        return  f"<Event(id={self.id}, title='{self.title}', start_time='{self.start_time}', end_time='{self.end_time}', type_id={self.type_id}, public={self.public}, show_in_tasks={self.show_in_tasks}, color='{self.color}', important={self.important}, status_id={self.status_id}, notification={self.notification}, repetition_id={self.repetition_id}, extraRepeticion='{self.extraRepeticion}', task_list_id={self.task_list_id})>"
    
    def isTask(self):
        return self.type_id == 0 
    
class EffectEnum(enum.Enum):
    none = "none"
    blinking = "blinking"
    underlined = "underlined"
    crossed = "crossed"
    emoji = "emoji"
    smaller = "smaller"
    bigger = "bigger"

class EventType(Base):
    """Modelo de tipo de evento para categorizar eventos"""
    __tablename__ = "event_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color: Mapped[str | None] = mapped_column(String(7), nullable=True, default="#ffffff")
    effect: Mapped[EffectEnum | None] = mapped_column(SqlEnum(EffectEnum), nullable=True, default=EffectEnum.none)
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
        return f"<EventStatus(id={self.id}, name='{self.name}', position={self.position})>"
    
class Repetition(Base):
    """Modelo de repetición para definir la frecuencia de repetición"""
    __tablename__ = "repetitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    events: Mapped[list["Event"]] = relationship("Event", back_populates="repetition")

    def __repr__(self):
        return f"<Repetition(id={self.id}, name='{self.name}')>"
    
class TaskList(Base):
    """Modelo de lista de tareas para organizar tareas en listas"""
    __tablename__ = "task_lists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    special: Mapped[int] = mapped_column(Integer, nullable=True, unique=True)  # Campo para identificar listas especiales (0 = sin especificar, 1 = hoy, 2 = esta semana, 3 = este mes)
    events: Mapped[list["Event"]] = relationship("Event", back_populates="task_list") # Las especiales no se pueden eliminar y solo existen las 4 mencionadas, se crean al iniciar la aplicación si no existen
    position: Mapped[int] = mapped_column(Integer, nullable=False,unique=True)  # Campo para ordenar las listas de tareas

    def __repr__(self):
        return f"<TaskList(id={self.id}, name='{self.name}', special={self.special})>"