from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.health_record import HealthRecord
from app.schemas.health import HealthRecordCreate, HealthRecord as HealthRecordSchema
from datetime import datetime, timedelta

router = APIRouter()

@router.post("/records", response_model=HealthRecordSchema)
async def create_health_record(
    record: HealthRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建体检记录"""
    db_record = HealthRecord(
        user_id=current_user.id,
        type=record.type,
        value=record.value,
        unit=record.unit,
        date=record.date,
        notes=record.notes
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@router.get("/records", response_model=List[HealthRecordSchema])
async def get_health_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的体检记录"""
    records = db.query(HealthRecord).filter(
        HealthRecord.user_id == current_user.id
    ).order_by(HealthRecord.date.desc()).all()
    return records

@router.get("/records/{record_id}", response_model=HealthRecordSchema)
async def get_health_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取特定体检记录"""
    record = db.query(HealthRecord).filter(
        HealthRecord.id == record_id,
        HealthRecord.user_id == current_user.id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    return record

@router.put("/records/{record_id}", response_model=HealthRecordSchema)
async def update_health_record(
    record_id: int,
    record: HealthRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新体检记录"""
    db_record = db.query(HealthRecord).filter(
        HealthRecord.id == record_id,
        HealthRecord.user_id == current_user.id
    ).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    db_record.type = record.type
    db_record.value = record.value
    db_record.unit = record.unit
    db_record.date = record.date
    db_record.notes = record.notes
    
    db.commit()
    db.refresh(db_record)
    return db_record

@router.delete("/records/{record_id}")
async def delete_health_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除体检记录"""
    record = db.query(HealthRecord).filter(
        HealthRecord.id == record_id,
        HealthRecord.user_id == current_user.id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    db.delete(record)
    db.commit()
    return {"message": "记录已删除"}

@router.get("/charts")
async def get_chart_data(
    type: str = "all",
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取图表数据"""
    # 计算日期范围
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # 查询数据
    query = db.query(HealthRecord).filter(
        HealthRecord.user_id == current_user.id,
        HealthRecord.date >= start_date,
        HealthRecord.date <= end_date
    )
    
    if type != "all":
        query = query.filter(HealthRecord.type == type)
    
    records = query.order_by(HealthRecord.date.asc()).all()
    
    # 按类型分组数据
    chart_data = {}
    for record in records:
        if record.type not in chart_data:
            chart_data[record.type] = []
        chart_data[record.type].append({
            "date": record.date.isoformat(),
            "value": record.value,
            "unit": record.unit,
            "notes": record.notes
        })
    
    return {
        "type": type,
        "data": chart_data,
        "period": f"{days}天"
    }
