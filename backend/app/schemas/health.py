from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class HealthRecordBase(BaseModel):
    type: str
    value: float
    unit: str
    date: datetime
    notes: Optional[str] = None

class HealthRecordCreate(HealthRecordBase):
    pass

class HealthRecord(HealthRecordBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class MedicationBase(BaseModel):
    name: str
    dosage: str
    frequency: str
    start_date: datetime
    end_date: Optional[datetime] = None
    is_active: bool = True
    notes: Optional[str] = None

class MedicationCreate(MedicationBase):
    pass

class Medication(MedicationBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ChartData(BaseModel):
    type: str
    data: List[dict]
