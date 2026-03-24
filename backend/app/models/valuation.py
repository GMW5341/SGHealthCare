from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON

from app.database import Base


class Valuation(Base):
    __tablename__ = "valuations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scenario_name = Column(String(20), nullable=False, index=True)
    hw_ev = Column(Float)
    sw_ev = Column(Float)
    center_ev = Column(Float)
    net_cash = Column(Float)
    total_ev = Column(Float)
    target_price = Column(Float)
    dcf_value = Column(Float)
    details_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class GuardrailCache(Base):
    __tablename__ = "guardrail_cache"

    id = Column(Integer, primary_key=True, autoincrement=True)
    variable = Column(String(100), nullable=False, index=True)
    question_hash = Column(String(64), unique=True, nullable=False)
    response_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
