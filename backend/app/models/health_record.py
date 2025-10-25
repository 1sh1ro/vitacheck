from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class HealthRecord(Base):
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String, nullable=False)  # 如: "血压", "血糖", "体重"等
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)  # 如: "mmHg", "mg/dL", "kg"等
    date = Column(DateTime(timezone=True), nullable=False)
    notes = Column(String)  # 备注
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="health_records")
