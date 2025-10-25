from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.medication import Medication
from app.schemas.health import MedicationCreate, Medication as MedicationSchema
from app.services.medication_knowledge_service import MedicationKnowledgeService

router = APIRouter()

@router.post("/list", response_model=MedicationSchema)
async def create_medication(
    medication: MedicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """添加用药记录并自动获取药品知识"""
    try:
        # 创建用药记录
        db_medication = Medication(
            user_id=current_user.id,
            name=medication.name,
            dosage=medication.dosage,
            frequency=medication.frequency,
            start_date=medication.start_date,
            end_date=medication.end_date,
            is_active=medication.is_active,
            notes=medication.notes
        )
        db.add(db_medication)
        db.commit()
        db.refresh(db_medication)
        
        # 异步获取药品知识（不阻塞响应）
        try:
            knowledge_service = MedicationKnowledgeService(db)
            knowledge_result = await knowledge_service.get_or_create_medication_knowledge(medication.name)
            if knowledge_result["success"]:
                print(f"药品知识获取成功: {medication.name}")
            else:
                print(f"药品知识获取失败: {knowledge_result.get('error', '未知错误')}")
        except Exception as e:
            print(f"获取药品知识时出错: {e}")
        
        return db_medication
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"添加用药记录失败: {str(e)}")

@router.get("/list", response_model=List[MedicationSchema])
async def get_medications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的用药清单"""
    medications = db.query(Medication).filter(
        Medication.user_id == current_user.id
    ).order_by(Medication.created_at.desc()).all()
    return medications

@router.get("/list/{medication_id}", response_model=MedicationSchema)
async def get_medication(
    medication_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取特定用药记录"""
    medication = db.query(Medication).filter(
        Medication.id == medication_id,
        Medication.user_id == current_user.id
    ).first()
    if not medication:
        raise HTTPException(status_code=404, detail="用药记录不存在")
    return medication

@router.put("/list/{medication_id}", response_model=MedicationSchema)
async def update_medication(
    medication_id: int,
    medication: MedicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用药记录"""
    db_medication = db.query(Medication).filter(
        Medication.id == medication_id,
        Medication.user_id == current_user.id
    ).first()
    if not db_medication:
        raise HTTPException(status_code=404, detail="用药记录不存在")
    
    db_medication.name = medication.name
    db_medication.dosage = medication.dosage
    db_medication.frequency = medication.frequency
    db_medication.start_date = medication.start_date
    db_medication.end_date = medication.end_date
    db_medication.is_active = medication.is_active
    db_medication.notes = medication.notes
    
    db.commit()
    db.refresh(db_medication)
    return db_medication

@router.delete("/list/{medication_id}")
async def delete_medication(
    medication_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除用药记录"""
    medication = db.query(Medication).filter(
        Medication.id == medication_id,
        Medication.user_id == current_user.id
    ).first()
    if not medication:
        raise HTTPException(status_code=404, detail="用药记录不存在")
    
    db.delete(medication)
    db.commit()
    return {"message": "用药记录已删除"}

@router.post("/check-conflict")
async def check_medication_conflict(
    medication_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """检测用药冲突"""
    # 获取用户当前正在服用的药物
    active_medications = db.query(Medication).filter(
        Medication.user_id == current_user.id,
        Medication.is_active == True
    ).all()
    
    # 简单的冲突检测逻辑（实际应用中应该使用专业的药物数据库）
    conflicts = []
    warnings = []
    
    # 常见药物冲突规则
    conflict_rules = {
        "阿司匹林": ["华法林", "肝素"],
        "华法林": ["阿司匹林", "布洛芬"],
        "地高辛": ["利尿剂", "钙通道阻滞剂"],
        "他汀类药物": ["贝特类药物", "烟酸"]
    }
    
    for rule_med, conflicting_meds in conflict_rules.items():
        if medication_name.lower() in rule_med.lower() or rule_med.lower() in medication_name.lower():
            for active_med in active_medications:
                for conflicting_med in conflicting_meds:
                    if conflicting_med.lower() in active_med.name.lower():
                        conflicts.append({
                            "medication1": medication_name,
                            "medication2": active_med.name,
                            "severity": "high",
                            "description": f"{medication_name} 与 {active_med.name} 存在严重相互作用"
                        })
    
    # 检查是否有重复用药
    for active_med in active_medications:
        if medication_name.lower() in active_med.name.lower() or active_med.name.lower() in medication_name.lower():
            warnings.append({
                "type": "duplicate",
                "description": f"检测到可能的重复用药: {medication_name} 与 {active_med.name}"
            })
    
    return {
        "medication": medication_name,
        "conflicts": conflicts,
        "warnings": warnings,
        "active_medications": [med.name for med in active_medications]
    }
