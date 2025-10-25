from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class AIAnalysisBase(BaseModel):
    analysis_type: str = "health_overview"
    overall_assessment: Optional[str] = None
    key_findings: Optional[List[str]] = None
    dietary_recommendations: Optional[str] = None
    lifestyle_suggestions: Optional[str] = None
    medication_advice: Optional[str] = None
    risk_factors: Optional[str] = None
    improvement_areas: Optional[str] = None
    next_steps: Optional[str] = None
    detailed_analysis: Optional[str] = None
    data_summary: Optional[Dict[str, Any]] = None

class AIAnalysisCreate(AIAnalysisBase):
    pass

class AIAnalysisResponse(AIAnalysisBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AIAnalysisListResponse(BaseModel):
    analyses: List[AIAnalysisResponse]
    total: int
    page: int
    page_size: int
