from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.food_check import FoodCheck
from app.services.ocr_service import ocr_service
from app.services.smart_food_analysis_service import SmartFoodAnalysisService
import os
from datetime import datetime
import uuid

router = APIRouter()

@router.post("/analyze-food")
async def analyze_food(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """分析食品图片（基础版本）"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    # 读取图片数据
    image_data = await file.read()
    
    # 调用OCR服务
    result = await ocr_service.analyze_food_image(image_data)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=f"分析失败: {result['error']}")
    
    # 保存图片到本地
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    with open(file_path, "wb") as buffer:
        buffer.write(image_data)
    
    # 保存分析结果到数据库
    food_check = FoodCheck(
        user_id=current_user.id,
        image_path=file_path,
        result=result["result"],
        analysis=str(result["analysis"]),
        is_safe=result["analysis"].get("is_safe", "unknown")
    )
    db.add(food_check)
    db.commit()
    db.refresh(food_check)
    
    return {
        "success": True,
        "result": result["result"],
        "analysis": result["analysis"],
        "record_id": food_check.id
    }

@router.post("/analyze-food-smart")
async def analyze_food_smart(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """智能食品分析 - 结合用户健康状况和用药情况"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    # 读取图片数据
    image_data = await file.read()
    
    # 调用智能分析服务
    smart_service = SmartFoodAnalysisService(db)
    result = await smart_service.analyze_food_with_health_context(current_user.id, image_data)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=f"智能分析失败: {result['error']}")
    
    # 保存图片到本地
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    with open(file_path, "wb") as buffer:
        buffer.write(image_data)
    
    # 保存智能分析结果到数据库
    food_check = FoodCheck(
        user_id=current_user.id,
        image_path=file_path,
        result=result["step1_ocr_result"]["food_description"],
        analysis=str(result["step2_smart_analysis"]),
        is_safe=result["step2_smart_analysis"].get("overall_recommendation", "unknown")
    )
    db.add(food_check)
    db.commit()
    db.refresh(food_check)
    
    return {
        "success": True,
        "step1_ocr_result": result["step1_ocr_result"],
        "step2_health_context": result["step2_health_context"],
        "step2_medication_context": result["step2_medication_context"],
        "step2_smart_analysis": result["step2_smart_analysis"],
        "record_id": food_check.id
    }

@router.post("/analyze-medicine")
async def analyze_medicine(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """分析药品图片"""
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    # 读取图片数据
    image_data = await file.read()
    
    # 调用OCR服务
    result = await ocr_service.analyze_medicine_image(image_data)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=f"分析失败: {result['error']}")
    
    # 保存图片到本地
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    with open(file_path, "wb") as buffer:
        buffer.write(image_data)
    
    return {
        "success": True,
        "result": result["result"],
        "analysis": result["analysis"]
    }

@router.get("/food-history")
async def get_food_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的食品检测历史"""
    food_checks = db.query(FoodCheck).filter(
        FoodCheck.user_id == current_user.id
    ).order_by(FoodCheck.created_at.desc()).all()
    
    return [
        {
            "id": check.id,
            "image_path": check.image_path,
            "result": check.result,
            "analysis": check.analysis,
            "is_safe": check.is_safe,
            "created_at": check.created_at
        }
        for check in food_checks
    ]
