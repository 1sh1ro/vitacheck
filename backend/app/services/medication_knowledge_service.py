from sqlalchemy.orm import Session
from app.models.medication_knowledge import MedicationKnowledge
from app.services.bocha_api_service import bocha_api_service
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

class MedicationKnowledgeService:
    def __init__(self, db: Session):
        self.db = db

    async def get_or_create_medication_knowledge(self, medication_name: str) -> Dict[str, Any]:
        """
        获取或创建药品知识记录
        """
        try:
            # 首先检查数据库中是否已有该药品的知识
            existing_knowledge = self.db.query(MedicationKnowledge).filter(
                MedicationKnowledge.name.ilike(f"%{medication_name}%"),
                MedicationKnowledge.is_active == True
            ).first()
            
            if existing_knowledge:
                logger.info(f"从数据库获取药品知识: {medication_name}")
                return {
                    "success": True,
                    "source": "database",
                    "knowledge": self._format_knowledge_for_analysis(existing_knowledge)
                }
            
            # 如果数据库中没有，则调用博查API获取
            logger.info(f"从博查API获取药品知识: {medication_name}")
            api_result = await bocha_api_service.search_medication_info(medication_name)
            
            if not api_result["success"]:
                return {
                    "success": False,
                    "error": api_result["error"]
                }
            
            # 保存到数据库
            knowledge_record = self._save_knowledge_to_database(api_result)
            
            return {
                "success": True,
                "source": "api",
                "knowledge": self._format_knowledge_for_analysis(knowledge_record)
            }
            
        except Exception as e:
            logger.error(f"获取药品知识失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _save_knowledge_to_database(self, api_result: Dict[str, Any]) -> MedicationKnowledge:
        """
        将API结果保存到数据库
        """
        try:
            medication_name = api_result["medication_name"]
            info = api_result["info"]
            raw_data = api_result["raw_data"]
            
            knowledge_record = MedicationKnowledge(
                name=medication_name,
                generic_name=info.get("generic_name", ""),
                ingredients=info.get("ingredients", ""),
                indications=info.get("indications", ""),
                contraindications=info.get("contraindications", ""),
                side_effects=info.get("side_effects", ""),
                dosage=info.get("dosage", ""),
                interactions=info.get("interactions", ""),
                precautions=info.get("precautions", ""),
                food_interactions=info.get("food_interactions", ""),
                alcohol_interactions=info.get("alcohol_interactions", ""),
                dietary_restrictions=info.get("dietary_restrictions", ""),
                pregnancy_safety=info.get("pregnancy_safety", ""),
                breastfeeding_safety=info.get("breastfeeding_safety", ""),
                pediatric_use=info.get("pediatric_use", ""),
                elderly_use=info.get("elderly_use", ""),
                category=info.get("category", ""),
                source="bocha_api",
                raw_data=raw_data
            )
            
            self.db.add(knowledge_record)
            self.db.commit()
            self.db.refresh(knowledge_record)
            
            logger.info(f"药品知识已保存到数据库: {medication_name}")
            return knowledge_record
            
        except Exception as e:
            logger.error(f"保存药品知识到数据库失败: {e}")
            self.db.rollback()
            raise e

    def _format_knowledge_for_analysis(self, knowledge: MedicationKnowledge) -> str:
        """
        格式化药品知识用于大模型分析
        """
        knowledge_text = f"""
药品名称: {knowledge.name}
通用名: {knowledge.generic_name or '未知'}
分类: {knowledge.category or '未知'}

主要成分: {knowledge.ingredients or '未知'}

适应症: {knowledge.indications or '未知'}

禁忌症: {knowledge.contraindications or '无特殊禁忌'}

副作用: {knowledge.side_effects or '无特殊副作用'}

用法用量: {knowledge.dosage or '请遵医嘱'}

药物相互作用: {knowledge.interactions or '无特殊相互作用'}

注意事项: {knowledge.precautions or '无特殊注意事项'}

食品相互作用: {knowledge.food_interactions or '无特殊食品相互作用'}

酒精相互作用: {knowledge.alcohol_interactions or '无特殊酒精相互作用'}

饮食限制: {knowledge.dietary_restrictions or '无特殊饮食限制'}

孕期安全性: {knowledge.pregnancy_safety or '请咨询医生'}

哺乳期安全性: {knowledge.breastfeeding_safety or '请咨询医生'}

儿童用药: {knowledge.pediatric_use or '请咨询医生'}

老年用药: {knowledge.elderly_use or '请咨询医生'}
"""
        return knowledge_text.strip()

    def get_medication_knowledge_by_name(self, medication_name: str) -> Optional[MedicationKnowledge]:
        """
        根据药品名称获取知识记录
        """
        return self.db.query(MedicationKnowledge).filter(
            MedicationKnowledge.name.ilike(f"%{medication_name}%"),
            MedicationKnowledge.is_active == True
        ).first()

    def get_all_medication_knowledge(self) -> List[MedicationKnowledge]:
        """
        获取所有药品知识记录
        """
        return self.db.query(MedicationKnowledge).filter(
            MedicationKnowledge.is_active == True
        ).all()

    def update_medication_knowledge(self, medication_name: str) -> Dict[str, Any]:
        """
        更新药品知识（重新从API获取）
        """
        try:
            # 标记旧记录为非活跃
            old_records = self.db.query(MedicationKnowledge).filter(
                MedicationKnowledge.name.ilike(f"%{medication_name}%")
            ).all()
            
            for record in old_records:
                record.is_active = False
            
            self.db.commit()
            
            # 重新获取知识
            return self.get_or_create_medication_knowledge(medication_name)
            
        except Exception as e:
            logger.error(f"更新药品知识失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
