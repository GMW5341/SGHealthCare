from datetime import datetime, date

from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Enum

from app.database import Base
from app.models.disclosure import ProductType, RegionType


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    disclosure_id = Column(Integer, ForeignKey("dart_disclosures.id"), nullable=True)
    counterparty = Column(String(200))
    product_type = Column(Enum(ProductType))
    amount = Column(Float)          # 계약금액 (백만원)
    region = Column(Enum(RegionType))
    delivery_date = Column(Date)
    quantity = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
