from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class MedicationKnowledge(Base):
    __tablename__ = "medication_knowledge"

    id = Column(Integer, primary_key=True, index=True)
    
    # 药品基本信息
    name = Column(String, nullable=False, index=True)  # 药品名称
    generic_name = Column(String)  # 通用名
    brand_names = Column(JSON)  # 商品名列表
    category = Column(String)  # 药品分类
    
    # 药品详细信息
    ingredients = Column(Text)  # 主要成分
    indications = Column(Text)  # 适应症
    contraindications = Column(Text)  # 禁忌症
    side_effects = Column(Text)  # 副作用
    dosage = Column(Text)  # 用法用量
    interactions = Column(Text)  # 药物相互作用
    precautions = Column(Text)  # 注意事项
    
    # 食品相互作用
    food_interactions = Column(Text)  # 食品相互作用
    alcohol_interactions = Column(Text)  # 酒精相互作用
    dietary_restrictions = Column(Text)  # 饮食限制
    
    # 特殊人群
    pregnancy_safety = Column(Text)  # 孕期安全性
    breastfeeding_safety = Column(Text)  # 哺乳期安全性
    pediatric_use = Column(Text)  # 儿童用药
    elderly_use = Column(Text)  # 老年用药
    
    # 数据来源
    source = Column(String, default="bocha_api")  # 数据来源
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)  # 是否有效
    
    # 原始数据
    raw_data = Column(JSON)  # 原始API响应数据
