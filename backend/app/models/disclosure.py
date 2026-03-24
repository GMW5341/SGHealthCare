import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class ProductType(str, enum.Enum):
    MRI = "MRI"
    CT = "CT"
    XRAY = "XRAY"
    AI_SW = "AI_SW"
    ULTRASOUND = "ULTRASOUND"
    DENTAL = "DENTAL"
    UNKNOWN = "UNKNOWN"


class RegionType(str, enum.Enum):
    CENTRAL_ASIA = "CENTRAL_ASIA"
    SOUTH_AMERICA = "SOUTH_AMERICA"
    SOUTHEAST_ASIA = "SOUTHEAST_ASIA"
    MIDDLE_EAST = "MIDDLE_EAST"
    NORTH_AMERICA = "NORTH_AMERICA"
    DOMESTIC = "DOMESTIC"
    UNKNOWN = "UNKNOWN"


class EventType(str, enum.Enum):
    FDA = "FDA"
    CENTER = "CENTER"
    DILUTION = "DILUTION"
    PARTNERSHIP = "PARTNERSHIP"
    CONTRACT = "CONTRACT"
    UNKNOWN = "UNKNOWN"


class DartDisclosure(Base):
    __tablename__ = "dart_disclosures"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rcept_no = Column(String(20), unique=True, nullable=False, index=True)
    disclosure_type = Column(String(50))
    title = Column(String(500), nullable=False)
    filed_at = Column(DateTime, nullable=False)
    raw_content = Column(Text)
    parsed_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    domain_tags = relationship("DomainTag", back_populates="disclosure", cascade="all, delete-orphan")


class DomainTag(Base):
    __tablename__ = "domain_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    disclosure_id = Column(Integer, ForeignKey("dart_disclosures.id"), nullable=False)
    product_type = Column(Enum(ProductType), default=ProductType.UNKNOWN)
    region = Column(Enum(RegionType), default=RegionType.UNKNOWN)
    event_type = Column(Enum(EventType), default=EventType.UNKNOWN)
    amount = Column(Float)
    quantity = Column(Integer)
    counterparty = Column(String(200))
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    disclosure = relationship("DartDisclosure", back_populates="domain_tags")
