from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)  # 药品名称
    dosage = Column(String, nullable=False)  # 剂量
    frequency = Column(String, nullable=False)  # 服用频率
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)  # 是否正在服用
    notes = Column(String)  # 备注
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="medications")
