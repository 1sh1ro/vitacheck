from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class FoodCheck(Base):
    __tablename__ = "food_checks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    image_path = Column(String, nullable=False)  # 图片存储路径
    result = Column(Text)  # OCR识别结果
    analysis = Column(Text)  # AI分析结果
    is_safe = Column(String)  # 是否安全: "safe", "warning", "danger"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="food_checks")
