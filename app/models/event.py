"""
Modelos de eventos/tareas, incluyendo tipos de eventos, estados y repeticiones.
"""

from sqlalchemy import Column, ForeignKey, Integer, String, DateTime, Boolean, Text
from app.core.database import Base
import enum
from sqlalchemy import Enum as SqlEnum

class Event(Base):
    """Modelo de evento para registrar eventos"""
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    event_type = Column(Integer, ForeignKey("event_types.id"), nullable=True)
    public = Column(Boolean, default=True)
    show_in_tasks = Column(Boolean, default=False)
    color = Column(String(7), nullable=True, default="#ffffff")
    important = Column(Boolean, default=False)
    status = Column(Integer,ForeignKey("event_statuses.id") , nullable=True)
    notification = Column(Boolean, default=False)
    repetition = Column(Integer, ForeignKey("repetitions.id"), nullable=True)

    def __repr__(self):
        if not self.isTask():
            return  f"<Event(id={self.id}, title='{self.title}', start_time='{self.start_time}')>"
        return f"<Task(id={self.id}, title='{self.title}')>"
    
    def isTask(self):
        return self.start_time is None
    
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

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    color = Column(String(7), nullable=True, default="#ffffff")
    effect = Column(SqlEnum(EffectEnum), nullable=True, default=EffectEnum.none)

    def __repr__(self):
        return f"<EventType(id={self.id}, name='{self.name}', color='{self.color}', effect='{self.effect}')>"
    
class EventStatus(Base):
    """Modelo de estado de evento para indicar el estado de un evento"""
    __tablename__ = "event_statuses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    position = Column(Integer, nullable=False, unique=True)

    def __repr__(self):
        return f"<EventStatus(id={self.id}, name='{self.name}', position={self.position})>"
    
class Repetition(Base):
    """Modelo de repetición para definir la frecuencia de repetición"""
    __tablename__ = "repetitions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(30), nullable=False)

    def __repr__(self):
        return f"<Repetition(id={self.id}, name='{self.name}')>"