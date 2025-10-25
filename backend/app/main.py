from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.core.database import engine, Base
# 导入所有模型以确保它们被注册
from app.models import user, health_record, medication, ai_analysis, medication_knowledge
from app.api import auth, health, medication, ocr, health_ocr, health_analysis

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI医疗健康助手", version="1.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境请限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(health.router, prefix="/api/health", tags=["健康数据"])
app.include_router(medication.router, prefix="/api/medication", tags=["用药管理"])
app.include_router(ocr.router, prefix="/api/ocr", tags=["OCR识别"])
app.include_router(health_ocr.router, prefix="/api/health-ocr", tags=["健康OCR"])
app.include_router(health_analysis.router, prefix="/api/health-analysis", tags=["健康分析"])

@app.get("/")
async def root():
    return {"message": "AI医疗健康助手API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
