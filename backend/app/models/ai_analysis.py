from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 分析类型
    analysis_type = Column(String, nullable=False, default="health_overview")  # health_overview, report_analysis等
    
    # 分析结果
    overall_assessment = Column(Text)
    key_findings = Column(JSON)  # 存储数组
    dietary_recommendations = Column(Text)
    lifestyle_suggestions = Column(Text)
    medication_advice = Column(Text)
    risk_factors = Column(Text)
    improvement_areas = Column(Text)
    next_steps = Column(Text)
    detailed_analysis = Column(Text)
    
    # 分析数据摘要
    data_summary = Column(JSON)  # 存储分析时的数据统计
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="ai_analyses")
