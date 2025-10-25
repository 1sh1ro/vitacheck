from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.services.health_analysis_service import HealthAnalysisService
from app.schemas.ai_analysis import AIAnalysisListResponse
from typing import Dict, Any
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze-overview", response_model=Dict[str, Any])
async def analyze_health_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    分析用户的整体健康状况并提供AI建议
    """
    try:
        analysis_service = HealthAnalysisService(db)
        result = await analysis_service.analyze_health_overview(current_user.id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"健康数据分析失败: {result['error']}"
            )
        
        return result
        
    except Exception as e:
        logger.error(f"健康数据分析API失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"健康数据分析失败: {e}"
        )

@router.get("/analysis-history", response_model=AIAnalysisListResponse)
async def get_analysis_history(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取用户的AI分析历史记录
    """
    try:
        analysis_service = HealthAnalysisService(db)
        result = analysis_service.get_analysis_history(current_user.id, page, page_size)
        
        return AIAnalysisListResponse(
            analyses=result["analyses"],
            total=result["total"],
            page=result["page"],
            page_size=result["page_size"]
        )
        
    except Exception as e:
        logger.error(f"获取分析历史失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取分析历史失败: {e}"
        )
