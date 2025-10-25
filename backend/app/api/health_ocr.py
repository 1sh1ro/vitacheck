from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.health_record import HealthRecord
from app.services.health_ocr_service import health_ocr_service
import os
from datetime import datetime
import uuid
import json

router = APIRouter()

@router.post("/analyze-report")
async def analyze_health_report(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """分析体检报告图片"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    # 读取图片数据
    image_data = await file.read()
    
    # 调用OCR服务
    result = await health_ocr_service.analyze_health_report(image_data)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=f"分析失败: {result['error']}")
    
    # 保存图片到本地
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"health_report_{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    with open(file_path, "wb") as buffer:
        buffer.write(image_data)
    
    # 解析AI分析结果并保存到数据库
    if result.get("analysis") and result["analysis"].get("health_data"):
        health_data = result["analysis"]["health_data"]
        
        for item in health_data:
            # 创建健康记录
            health_record = HealthRecord(
                user_id=current_user.id,
                type=item.get("type", "未知"),
                value=float(item.get("value", 0)),
                unit=item.get("unit", ""),
                date=datetime.now(),
                notes=f"体检报告识别: {item.get('description', '')}"
            )
            db.add(health_record)
        
        db.commit()
    
    return {
        "success": True,
        "ocr_result": result["ocr_result"],
        "analysis": result["analysis"],
        "image_path": file_path,
        "records_created": len(health_data) if result.get("analysis") and result["analysis"].get("health_data") else 0
    }

@router.get("/report-history")
async def get_report_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的体检报告分析历史"""
    # 获取包含"体检报告识别"的记录
    reports = db.query(HealthRecord).filter(
        HealthRecord.user_id == current_user.id,
        HealthRecord.notes.like("体检报告识别%")
    ).order_by(HealthRecord.date.desc()).all()
    
    # 按日期分组
    grouped_reports = {}
    for report in reports:
        date_key = report.date.strftime("%Y-%m-%d")
        if date_key not in grouped_reports:
            grouped_reports[date_key] = []
        grouped_reports[date_key].append({
            "id": report.id,
            "type": report.type,
            "value": report.value,
            "unit": report.unit,
            "notes": report.notes,
            "created_at": report.date
        })
    
    return {
        "reports": grouped_reports,
        "total_reports": len(reports)
    }
