from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship, declarative_base
import datetime

Base = declarative_base()

class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    original_prompt = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    variants = relationship("Variant", back_populates="session")

class Variant(Base):
    __tablename__ = "variants"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    content = Column(Text)
    token_count = Column(Integer)
    is_original = Column(Integer, default=0) # 1 if original, 0 if variant
    
    session = relationship("Session", back_populates="variants")
    results = relationship("Result", back_populates="variant")

class Result(Base):
    __tablename__ = "results"
    id = Column(Integer, primary_key=True, index=True)
    variant_id = Column(Integer, ForeignKey("variants.id"))
    output = Column(Text)
    quality_score = Column(Float) # 0.0 - 1.0
    relevance = Column(Float)
    completeness = Column(Float)
    clarity = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    variant = relationship("Variant", back_populates="results")
