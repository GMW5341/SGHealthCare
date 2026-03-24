from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime

from app.database import Base


class Financial(Base):
    __tablename__ = "financials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    period = Column(String(10), unique=True, nullable=False, index=True)  # e.g. "2024Q3"
    revenue = Column(Float)               # 매출액 (백만원)
    op_income = Column(Float)             # 영업이익
    net_income = Column(Float)            # 당기순이익
    total_assets = Column(Float)          # 자산총계
    total_debt = Column(Float)            # 부채총계
    equity = Column(Float)                # 자본총계
    depreciation = Column(Float)          # 감가상각비
    capex = Column(Float)                 # CAPEX
    cogs = Column(Float)                  # 매출원가
    sga = Column(Float)                   # 판관비
    shares_outstanding = Column(Integer)  # 발행주식수
    created_at = Column(DateTime, default=datetime.utcnow)
