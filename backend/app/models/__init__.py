from .user import User
from .health_record import HealthRecord
from .medication import Medication
from .food_check import FoodCheck

# 更新User模型以包含关系
from sqlalchemy.orm import relationship

# 为User模型添加关系
User.health_records = relationship("HealthRecord", back_populates="user")
User.medications = relationship("Medication", back_populates="user")
User.food_checks = relationship("FoodCheck", back_populates="user")
