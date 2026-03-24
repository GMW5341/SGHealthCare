import enum
from datetime import datetime, date

from sqlalchemy import Column, Integer, String, Float, DateTime, Date, Enum

from app.database import Base


class CenterStatus(str, enum.Enum):
    PLANNED = "PLANNED"
    UNDER_CONSTRUCTION = "UNDER_CONSTRUCTION"
    OPERATING = "OPERATING"
    CLOSED = "CLOSED"


class Center(Base):
    __tablename__ = "centers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    location = Column(String(200))
    country = Column(String(100))
    opened_at = Column(Date)
    capex = Column(Float)                  # 초기 투자 (백만원)
    monthly_opex = Column(Float)           # 월 운영비 (백만원)
    monthly_cases = Column(Integer)        # 월 검진 건수
    status = Column(Enum(CenterStatus), default=CenterStatus.PLANNED)
    created_at = Column(DateTime, default=datetime.utcnow)
