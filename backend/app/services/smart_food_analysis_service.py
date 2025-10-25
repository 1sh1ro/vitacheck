import httpx
import base64
import json
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.config import settings
from app.models.health_record import HealthRecord
from app.models.medication import Medication
from app.services.medication_knowledge_service import MedicationKnowledgeService
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class SmartFoodAnalysisService:
    def __init__(self, db: Session):
        self.db = db
        self.api_key = settings.DASHSCOPE_API_KEY
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def analyze_food_with_health_context(self, user_id: int, image_data: bytes) -> Dict[str, Any]:
        """
        结合用户健康状况和用药情况分析食品
        分两步：1. OCR识别食品信息 2. 智能分析
        """
        try:
            # 1. 获取用户健康数据
            health_context = self._get_user_health_context(user_id)
            
            # 2. 获取用户用药情况和药品知识
            medication_context = await self._get_user_medication_context_with_knowledge(user_id)
            
            # 3. 第一步：调用OCR识别食品基本信息
            logger.info("开始OCR识别食品信息...")
            food_ocr_result = await self._analyze_food_image(image_data)
            
            # 4. 第二步：结合健康数据进行分析
            logger.info("开始智能分析...")
            smart_analysis = await self._analyze_food_with_context(
                food_ocr_result, health_context, medication_context
            )
            
            return {
                "success": True,
                "step1_ocr_result": food_ocr_result,
                "step2_health_context": health_context,
                "step2_medication_context": medication_context,
                "step2_smart_analysis": smart_analysis
            }
            
        except Exception as e:
            logger.error(f"智能食品分析失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }

    def _get_user_health_context(self, user_id: int) -> Dict[str, Any]:
        """获取用户最近的健康数据"""
        try:
            # 获取最近30天的健康记录
            thirty_days_ago = datetime.now() - timedelta(days=30)
            health_records = self.db.query(HealthRecord).filter(
                HealthRecord.user_id == user_id,
                HealthRecord.date >= thirty_days_ago
            ).order_by(HealthRecord.date.desc()).all()
            
            # 按类型分组健康数据
            health_data = {}
            for record in health_records:
                if record.type not in health_data:
                    health_data[record.type] = []
                health_data[record.type].append({
                    "value": record.value,
                    "unit": record.unit,
                    "date": record.date.strftime('%Y-%m-%d'),
                    "notes": record.notes
                })
            
            # 获取最新值
            latest_values = {}
            for health_type, records in health_data.items():
                if records:
                    latest_values[health_type] = records[0]
            
            return {
                "recent_records": health_data,
                "latest_values": latest_values,
                "total_records": len(health_records)
            }
            
        except Exception as e:
            logger.error(f"获取健康数据失败: {e}")
            return {"recent_records": {}, "latest_values": {}, "total_records": 0}

    def _get_user_medication_context(self, user_id: int) -> Dict[str, Any]:
        """获取用户当前用药情况"""
        try:
            medications = self.db.query(Medication).filter(
                Medication.user_id == user_id
            ).all()
            
            medication_list = []
            for med in medications:
                medication_list.append({
                    "name": med.name,
                    "dosage": med.dosage,
                    "frequency": med.frequency,
                    "start_date": med.start_date.strftime('%Y-%m-%d') if med.start_date else None,
                    "end_date": med.end_date.strftime('%Y-%m-%d') if med.end_date else None,
                    "notes": med.notes
                })
            
            return {
                "medications": medication_list,
                "total_medications": len(medications)
            }
            
        except Exception as e:
            logger.error(f"获取用药数据失败: {e}")
            return {"medications": [], "total_medications": 0}

    async def _get_user_medication_context_with_knowledge(self, user_id: int) -> Dict[str, Any]:
        """获取用户用药情况和药品知识"""
        try:
            medications = self.db.query(Medication).filter(
                Medication.user_id == user_id
            ).all()
            
            medication_list = []
            knowledge_service = MedicationKnowledgeService(self.db)
            
            for med in medications:
                medication_info = {
                    "name": med.name,
                    "dosage": med.dosage,
                    "frequency": med.frequency,
                    "start_date": med.start_date.strftime('%Y-%m-%d') if med.start_date else None,
                    "end_date": med.end_date.strftime('%Y-%m-%d') if med.end_date else None,
                    "notes": med.notes
                }
                
                # 获取药品知识
                try:
                    knowledge_result = await knowledge_service.get_or_create_medication_knowledge(med.name)
                    if knowledge_result["success"]:
                        medication_info["knowledge"] = knowledge_result["knowledge"]
                        medication_info["knowledge_source"] = knowledge_result["source"]
                    else:
                        medication_info["knowledge"] = "药品知识获取失败"
                        medication_info["knowledge_source"] = "error"
                except Exception as e:
                    logger.error(f"获取药品 {med.name} 知识失败: {e}")
                    medication_info["knowledge"] = "药品知识获取失败"
                    medication_info["knowledge_source"] = "error"
                
                medication_list.append(medication_info)
            
            return {
                "medications": medication_list,
                "total_medications": len(medications)
            }
            
        except Exception as e:
            logger.error(f"获取用药数据和知识失败: {e}")
            return {"medications": [], "total_medications": 0}

    async def _analyze_food_image(self, image_data: bytes) -> Dict[str, Any]:
        """分析食品图片，获取基本信息"""
        try:
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            data = {
                "model": "qwen-vl-plus",
                "messages": [{
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        },
                        {
                            "type": "text",
                            "text": "请详细分析这张图片中的食品，包括：1. 食品名称 2. 主要营养成分 3. 热量含量 4. 糖分、盐分、脂肪含量 5. 特殊成分或添加剂 6. 一般人群的食用建议。请用中文回答，格式要清晰。"
                        }
                    ]
                }]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=data,
                    timeout=60.0
                )
                response.raise_for_status()
                result = response.json()
                
                ai_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                return {
                    "food_description": ai_response,
                    "parsed_info": self._parse_food_basic_info(ai_response)
                }
                
        except Exception as e:
            logger.error(f"食品图片分析失败: {e}")
            return {
                "food_description": "分析失败",
                "parsed_info": {}
            }

    async def _analyze_food_with_context(self, food_info: Dict[str, Any], 
                                       health_context: Dict[str, Any], 
                                       medication_context: Dict[str, Any]) -> Dict[str, Any]:
        """结合健康数据对食品进行智能分析"""
        try:
            # 构建分析提示词
            prompt = self._build_analysis_prompt(food_info, health_context, medication_context)
            
            data = {
                "model": "deepseek-v3.2-exp",
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个专业的营养师和医疗顾问，擅长根据用户的健康状况和用药情况提供个性化的饮食建议。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=data,
                    timeout=120.0
                )
                response.raise_for_status()
                result = response.json()
                
                ai_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                # 尝试解析JSON格式的响应
                try:
                    # 先尝试直接解析
                    analysis_json = json.loads(ai_response)
                    return analysis_json
                except json.JSONDecodeError:
                    # 如果直接解析失败，尝试提取JSON部分
                    try:
                        # 查找JSON代码块
                        if "```json" in ai_response:
                            json_start = ai_response.find("```json") + 7
                            json_end = ai_response.find("```", json_start)
                            if json_end > json_start:
                                json_content = ai_response[json_start:json_end].strip()
                                analysis_json = json.loads(json_content)
                                return analysis_json
                        # 查找JSON对象
                        elif "{" in ai_response and "}" in ai_response:
                            json_start = ai_response.find("{")
                            json_end = ai_response.rfind("}") + 1
                            if json_end > json_start:
                                json_content = ai_response[json_start:json_end]
                                analysis_json = json.loads(json_content)
                                return analysis_json
                    except json.JSONDecodeError:
                        pass
                    
                    # 如果所有JSON解析都失败，返回结构化文本
                    return {
                        "overall_recommendation": "建议咨询专业医生",
                        "safety_assessment": "需要进一步评估",
                        "health_considerations": ai_response,
                        "medication_interactions": "请咨询医生",
                        "specific_advice": "建议适量食用",
                        "risk_factors": [],
                        "benefits": [],
                        "dosage_suggestion": "请咨询医生",
                        "timing_advice": "请咨询医生",
                        "alternatives": "请咨询医生"
                    }
                
        except Exception as e:
            logger.error(f"智能分析失败: {e}")
            return {
                "overall_recommendation": "分析暂时不可用",
                "safety_assessment": "无法评估",
                "health_considerations": f"分析失败: {str(e)}",
                "medication_interactions": "请咨询医生",
                "specific_advice": "建议谨慎食用",
                "risk_factors": [],
                "benefits": []
            }

    def _build_analysis_prompt(self, food_info: Dict[str, Any], 
                             health_context: Dict[str, Any], 
                             medication_context: Dict[str, Any]) -> str:
        """构建分析提示词"""
        
        prompt = f"""
请根据以下信息，为用户提供个性化的食品食用建议，特别关注食品与用户身体状况和用药的相互作用：

【食品信息】
{food_info.get('food_description', '食品信息获取失败')}

【用户健康数据】
"""
        
        if health_context.get('latest_values'):
            prompt += "最近健康指标：\n"
            for health_type, data in health_context['latest_values'].items():
                prompt += f"- {health_type}: {data['value']}{data['unit']} (测量日期: {data['date']})\n"
        else:
            prompt += "暂无最近健康数据\n"
        
        prompt += f"\n【用户用药情况和药品知识】\n"
        if medication_context.get('medications'):
            for med in medication_context['medications']:
                prompt += f"\n药物: {med['name']}\n"
                prompt += f"剂量: {med['dosage']}, 频率: {med['frequency']}\n"
                if med.get('notes'):
                    prompt += f"备注: {med['notes']}\n"
                
                # 添加药品知识
                if med.get('knowledge') and med['knowledge'] != "药品知识获取失败":
                    prompt += f"药品知识:\n{med['knowledge']}\n"
                else:
                    prompt += f"药品知识: 暂无详细知识\n"
                prompt += "-" * 50 + "\n"
        else:
            prompt += "暂无用药记录\n"
        
        prompt += """
请以JSON格式返回分析结果，包含以下字段：
{
    "overall_recommendation": "整体建议(适合/谨慎/不适合)",
    "safety_assessment": "安全性评估",
    "health_considerations": "健康考虑因素",
    "medication_interactions": "药物相互作用分析",
    "specific_advice": "具体建议",
    "risk_factors": ["风险因素列表"],
    "benefits": ["益处列表"],
    "dosage_suggestion": "建议食用量",
    "timing_advice": "食用时间建议",
    "alternatives": "替代食品建议"
}

请特别关注以下方面：
1. **健康指标影响**：分析食品对用户当前健康指标的影响
   - 血压、血糖、血脂、血小板等指标的变化
   - 是否可能加重现有健康问题
   
2. **药物相互作用**：详细分析食品与用药的相互作用
   - 影响药物吸收、代谢、排泄的成分
   - 可能增强或减弱药效的成分
   - 可能增加药物副作用的成分
   - 影响药物稳定性的成分
   
3. **身体状况考虑**：根据用户的具体健康状况
   - 慢性病管理（如糖尿病、高血压、心脏病等）
   - 特殊生理状态（如孕期、老年等）
   - 过敏史和禁忌症
   
4. **风险等级评估**：
   - 高风险：可能引起严重不良反应
   - 中风险：需要谨慎食用，注意观察
   - 低风险：相对安全，但需适量
   
5. **具体建议**：提供可执行的建议
   - 食用量控制
   - 食用时间安排
   - 注意事项
   - 替代选择
"""
        
        return prompt

    def _parse_food_basic_info(self, response: str) -> Dict[str, Any]:
        """解析食品基本信息"""
        info = {
            "food_name": "未知食品",
            "nutrition": {},
            "calories": "未知",
            "sugar": "未知",
            "salt": "未知",
            "fat": "未知"
        }
        
        # 简单的信息提取逻辑
        response_lower = response.lower()
        
        # 提取食品名称
        if "这是" in response:
            start = response.find("这是") + 2
            end = response.find("，", start)
            if end == -1:
                end = response.find("。", start)
            if end > start:
                info["food_name"] = response[start:end].strip()
        
        return info
