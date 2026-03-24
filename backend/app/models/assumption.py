import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Enum

from app.database import Base


class AssumptionSource(str, enum.Enum):
    USER = "USER"
    GUARDRAIL = "GUARDRAIL"
    DEFAULT = "DEFAULT"


class Assumption(Base):
    __tablename__ = "assumptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scenario_name = Column(String(20), nullable=False, index=True)  # bull/base/bear
    variable_name = Column(String(100), nullable=False)
    value = Column(Float, nullable=False)
    source = Column(Enum(AssumptionSource), default=AssumptionSource.DEFAULT)
    created_at = Column(DateTime, default=datetime.utcnow)
