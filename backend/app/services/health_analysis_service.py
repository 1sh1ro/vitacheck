import httpx
import json
from sqlalchemy.orm import Session
from app.config import settings
from app.models.health_record import HealthRecord
from app.models.medication import Medication
from app.models.ai_analysis import AIAnalysis
from typing import Dict, Any, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class HealthAnalysisService:
    def __init__(self, db: Session):
        self.db = db
        self.dashscope_api_key = settings.DASHSCOPE_API_KEY
        self.llm_api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.llm_model = "deepseek-v3.2-exp"

    async def analyze_health_overview(self, user_id: int) -> Dict[str, Any]:
        """
        分析用户的整体健康状况并提供AI建议
        """
        try:
            # 获取用户最近30天的健康数据
            thirty_days_ago = datetime.now() - timedelta(days=30)
            health_records = self.db.query(HealthRecord).filter(
                HealthRecord.user_id == user_id,
                HealthRecord.date >= thirty_days_ago
            ).order_by(HealthRecord.date.desc()).all()

            # 获取用户的用药记录
            medications = self.db.query(Medication).filter(
                Medication.user_id == user_id
            ).all()

            # 构建分析数据
            analysis_data = self._build_analysis_data(health_records, medications)
            
            # 调用大模型进行分析
            ai_analysis = await self._call_llm_analysis(analysis_data)
            
            # 保存分析结果到数据库
            analysis_record = self._save_analysis_result(user_id, ai_analysis, {
                "health_records_count": len(health_records),
                "medications_count": len(medications),
                "analysis_date": datetime.now().isoformat()
            })
            
            return {
                "success": True,
                "analysis": ai_analysis,
                "analysis_id": analysis_record.id,
                "data_summary": {
                    "health_records_count": len(health_records),
                    "medications_count": len(medications),
                    "analysis_date": datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"健康数据分析失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "analysis": None
            }

    def _build_analysis_data(self, health_records: List[HealthRecord], medications: List[Medication]) -> Dict[str, Any]:
        """
        构建用于AI分析的数据结构
        """
        # 按类型分组健康数据
        health_by_type = {}
        for record in health_records:
            if record.type not in health_by_type:
                health_by_type[record.type] = []
            health_by_type[record.type].append({
                "value": record.value,
                "unit": record.unit,
                "date": record.date.strftime("%Y-%m-%d"),
                "notes": record.notes
            })

        # 构建用药信息
        medication_info = []
        for med in medications:
            medication_info.append({
                "name": med.name,
                "dosage": med.dosage,
                "frequency": med.frequency,
                "start_date": med.start_date.strftime("%Y-%m-%d") if med.start_date else None,
                "end_date": med.end_date.strftime("%Y-%m-%d") if med.end_date else None,
                "notes": med.notes
            })

        return {
            "health_data": health_by_type,
            "medications": medication_info,
            "analysis_period": "最近30天"
        }

    async def _call_llm_analysis(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用大模型进行健康数据分析
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.dashscope_api_key}",
                "Content-Type": "application/json"
            }

            # 构建分析提示词
            prompt = self._build_analysis_prompt(analysis_data)
            
            payload = {
                "model": self.llm_model,
                "messages": [
                    {
                        "role": "system", 
                        "content": "你是一个专业的医疗健康助手，擅长分析健康数据并提供个性化的健康建议。请基于用户提供的健康数据，给出专业的分析和建议。"
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ]
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.llm_api_url, 
                    headers=headers, 
                    json=payload, 
                    timeout=120.0
                )
                response.raise_for_status()
                result = response.json()
                
                # 提取大模型分析结果
                analysis_text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                # 尝试解析JSON格式的分析结果
                try:
                    # 先尝试直接解析
                    analysis_json = json.loads(analysis_text)
                    return analysis_json
                except json.JSONDecodeError:
                    # 如果直接解析失败，尝试提取JSON部分
                    try:
                        # 查找JSON代码块
                        if "```json" in analysis_text:
                            json_start = analysis_text.find("```json") + 7
                            json_end = analysis_text.find("```", json_start)
                            if json_end > json_start:
                                json_content = analysis_text[json_start:json_end].strip()
                                analysis_json = json.loads(json_content)
                                return analysis_json
                        # 查找JSON对象
                        elif "{" in analysis_text and "}" in analysis_text:
                            json_start = analysis_text.find("{")
                            json_end = analysis_text.rfind("}") + 1
                            if json_end > json_start:
                                json_content = analysis_text[json_start:json_end]
                                analysis_json = json.loads(json_content)
                                return analysis_json
                    except json.JSONDecodeError:
                        pass
                    
                    # 如果所有JSON解析都失败，返回结构化文本
                    return {
                        "overall_assessment": "健康数据分析完成",
                        "key_findings": [],
                        "dietary_recommendations": "请查看详细分析结果",
                        "lifestyle_suggestions": "请查看详细分析结果",
                        "medication_advice": "请查看详细分析结果",
                        "detailed_analysis": analysis_text
                    }
                
        except Exception as e:
            logger.error(f"大模型分析调用失败: {e}", exc_info=True)
            return {
                "overall_assessment": "分析暂时不可用",
                "key_findings": [],
                "dietary_recommendations": "请稍后重试",
                "lifestyle_suggestions": "请稍后重试", 
                "medication_advice": "请稍后重试",
                "detailed_analysis": f"分析失败: {str(e)}"
            }

    def _build_analysis_prompt(self, analysis_data: Dict[str, Any]) -> str:
        """
        构建AI分析的提示词
        """
        health_data = analysis_data.get("health_data", {})
        medications = analysis_data.get("medications", [])
        
        prompt = f"""
请分析以下用户的健康数据，并提供专业的健康建议。

## 健康数据 ({analysis_data.get('analysis_period', '最近30天')}):

"""
        
        # 添加健康数据
        for health_type, records in health_data.items():
            prompt += f"\n### {health_type}:\n"
            for record in records[-5:]:  # 只显示最近5条记录
                prompt += f"- {record['date']}: {record['value']} {record['unit']}"
                if record.get('notes'):
                    prompt += f" (备注: {record['notes']})"
                prompt += "\n"
        
        # 添加用药信息
        if medications:
            prompt += f"\n## 用药记录:\n"
            for med in medications:
                prompt += f"- {med['name']}: {med['dosage']}, {med['frequency']}"
                if med.get('start_date'):
                    prompt += f" (开始: {med['start_date']})"
                if med.get('notes'):
                    prompt += f" (备注: {med['notes']})"
                prompt += "\n"
        
        prompt += """
## 请提供以下分析内容:

请以JSON格式返回分析结果，包含以下字段：

{
    "overall_assessment": "整体健康状况评估",
    "key_findings": [
        "关键发现1",
        "关键发现2"
    ],
    "dietary_recommendations": "饮食建议",
    "lifestyle_suggestions": "生活方式建议", 
    "medication_advice": "用药建议",
    "risk_factors": "潜在风险因素",
    "improvement_areas": "需要改善的方面",
    "next_steps": "下一步建议"
}

要求：
1. 基于数据提供客观、专业的分析
2. 给出具体可执行的建议
3. 注意用药安全和相互作用
4. 提供饮食和生活方式的具体指导
5. 如有异常数据，请特别提醒
"""
        
        return prompt

    def _save_analysis_result(self, user_id: int, analysis_data: Dict[str, Any], data_summary: Dict[str, Any]) -> AIAnalysis:
        """
        保存AI分析结果到数据库
        """
        try:
            analysis_record = AIAnalysis(
                user_id=user_id,
                analysis_type="health_overview",
                overall_assessment=analysis_data.get("overall_assessment"),
                key_findings=analysis_data.get("key_findings"),
                dietary_recommendations=analysis_data.get("dietary_recommendations"),
                lifestyle_suggestions=analysis_data.get("lifestyle_suggestions"),
                medication_advice=analysis_data.get("medication_advice"),
                risk_factors=analysis_data.get("risk_factors"),
                improvement_areas=analysis_data.get("improvement_areas"),
                next_steps=analysis_data.get("next_steps"),
                detailed_analysis=analysis_data.get("detailed_analysis"),
                data_summary=data_summary
            )
            
            self.db.add(analysis_record)
            self.db.commit()
            self.db.refresh(analysis_record)
            
            logger.info(f"AI分析结果已保存，ID: {analysis_record.id}")
            return analysis_record
            
        except Exception as e:
            logger.error(f"保存AI分析结果失败: {e}", exc_info=True)
            self.db.rollback()
            raise e

    def get_analysis_history(self, user_id: int, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取用户的AI分析历史记录
        """
        try:
            # 计算偏移量
            offset = (page - 1) * page_size
            
            # 查询分析记录
            analyses = self.db.query(AIAnalysis).filter(
                AIAnalysis.user_id == user_id
            ).order_by(AIAnalysis.created_at.desc()).offset(offset).limit(page_size).all()
            
            # 查询总数
            total = self.db.query(AIAnalysis).filter(
                AIAnalysis.user_id == user_id
            ).count()
            
            return {
                "analyses": analyses,
                "total": total,
                "page": page,
                "page_size": page_size
            }
            
        except Exception as e:
            logger.error(f"获取AI分析历史失败: {e}", exc_info=True)
            raise e
