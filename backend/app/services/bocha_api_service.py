import httpx
import json
import re
from typing import Dict, Any, Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class BochaAPIService:
    def __init__(self):
        self.api_key = "sk-adf87cf97f7944cfaef6d62dd563a65a"
        self.base_url = "https://api.bochaai.com/v1/web-search"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def search_medication_info(self, medication_name: str) -> Dict[str, Any]:
        """
        搜索药品信息
        """
        try:
            # 构建搜索查询
            query = f"{medication_name} 药品 成分 适应症 副作用 相互作用 用法用量"
            
            payload = {
                "query": query,
                "summary": True,
                "freshness": "noLimit",
                "count": 10
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                
                # 解析搜索结果
                medication_info = self._parse_medication_search_result(medication_name, result)
                
                return {
                    "success": True,
                    "medication_name": medication_name,
                    "info": medication_info,
                    "raw_data": result
                }
                
        except Exception as e:
            logger.error(f"博查API搜索失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "medication_name": medication_name
            }

    def _parse_medication_search_result(self, medication_name: str, search_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析博查API搜索结果，提取药品信息
        """
        try:
            # 获取搜索结果
            results = search_result.get("results", [])
            summary = search_result.get("summary", "")
            
            # 合并所有结果文本
            all_text = summary + " " + " ".join([result.get("content", "") for result in results])
            
            # 提取药品信息
            medication_info = {
                "name": medication_name,
                "generic_name": self._extract_generic_name(all_text, medication_name),
                "ingredients": self._extract_ingredients(all_text),
                "indications": self._extract_indications(all_text),
                "contraindications": self._extract_contraindications(all_text),
                "side_effects": self._extract_side_effects(all_text),
                "dosage": self._extract_dosage(all_text),
                "interactions": self._extract_interactions(all_text),
                "precautions": self._extract_precautions(all_text),
                "food_interactions": self._extract_food_interactions(all_text),
                "alcohol_interactions": self._extract_alcohol_interactions(all_text),
                "dietary_restrictions": self._extract_dietary_restrictions(all_text),
                "pregnancy_safety": self._extract_pregnancy_safety(all_text),
                "breastfeeding_safety": self._extract_breastfeeding_safety(all_text),
                "pediatric_use": self._extract_pediatric_use(all_text),
                "elderly_use": self._extract_elderly_use(all_text),
                "category": self._extract_category(all_text),
                "summary": summary
            }
            
            return medication_info
            
        except Exception as e:
            logger.error(f"解析药品信息失败: {e}")
            return {
                "name": medication_name,
                "error": f"解析失败: {str(e)}"
            }

    def _extract_generic_name(self, text: str, medication_name: str) -> str:
        """提取通用名"""
        patterns = [
            r"通用名[：:]\s*([^\n\r]+)",
            r"化学名[：:]\s*([^\n\r]+)",
            r"主要成分[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return medication_name

    def _extract_ingredients(self, text: str) -> str:
        """提取主要成分"""
        patterns = [
            r"主要成分[：:]\s*([^\n\r]+)",
            r"成分[：:]\s*([^\n\r]+)",
            r"有效成分[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_indications(self, text: str) -> str:
        """提取适应症"""
        patterns = [
            r"适应症[：:]\s*([^\n\r]+)",
            r"主治[：:]\s*([^\n\r]+)",
            r"用于[：:]\s*([^\n\r]+)",
            r"治疗[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_contraindications(self, text: str) -> str:
        """提取禁忌症"""
        patterns = [
            r"禁忌症[：:]\s*([^\n\r]+)",
            r"禁用[：:]\s*([^\n\r]+)",
            r"禁忌[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_side_effects(self, text: str) -> str:
        """提取副作用"""
        patterns = [
            r"副作用[：:]\s*([^\n\r]+)",
            r"不良反应[：:]\s*([^\n\r]+)",
            r"可能引起[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_dosage(self, text: str) -> str:
        """提取用法用量"""
        patterns = [
            r"用法用量[：:]\s*([^\n\r]+)",
            r"用法[：:]\s*([^\n\r]+)",
            r"用量[：:]\s*([^\n\r]+)",
            r"服用[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_interactions(self, text: str) -> str:
        """提取药物相互作用"""
        patterns = [
            r"药物相互作用[：:]\s*([^\n\r]+)",
            r"相互作用[：:]\s*([^\n\r]+)",
            r"配伍禁忌[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_precautions(self, text: str) -> str:
        """提取注意事项"""
        patterns = [
            r"注意事项[：:]\s*([^\n\r]+)",
            r"注意[：:]\s*([^\n\r]+)",
            r"慎用[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_food_interactions(self, text: str) -> str:
        """提取食品相互作用"""
        patterns = [
            r"食物相互作用[：:]\s*([^\n\r]+)",
            r"食品相互作用[：:]\s*([^\n\r]+)",
            r"饮食注意[：:]\s*([^\n\r]+)",
            r"与食物[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_alcohol_interactions(self, text: str) -> str:
        """提取酒精相互作用"""
        patterns = [
            r"酒精相互作用[：:]\s*([^\n\r]+)",
            r"饮酒[：:]\s*([^\n\r]+)",
            r"与酒精[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_dietary_restrictions(self, text: str) -> str:
        """提取饮食限制"""
        patterns = [
            r"饮食限制[：:]\s*([^\n\r]+)",
            r"饮食禁忌[：:]\s*([^\n\r]+)",
            r"忌食[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_pregnancy_safety(self, text: str) -> str:
        """提取孕期安全性"""
        patterns = [
            r"孕期[：:]\s*([^\n\r]+)",
            r"妊娠期[：:]\s*([^\n\r]+)",
            r"孕妇[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_breastfeeding_safety(self, text: str) -> str:
        """提取哺乳期安全性"""
        patterns = [
            r"哺乳期[：:]\s*([^\n\r]+)",
            r"哺乳[：:]\s*([^\n\r]+)",
            r"母乳喂养[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_pediatric_use(self, text: str) -> str:
        """提取儿童用药"""
        patterns = [
            r"儿童[：:]\s*([^\n\r]+)",
            r"小儿[：:]\s*([^\n\r]+)",
            r"儿科[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_elderly_use(self, text: str) -> str:
        """提取老年用药"""
        patterns = [
            r"老年[：:]\s*([^\n\r]+)",
            r"老年人[：:]\s*([^\n\r]+)",
            r"高龄[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

    def _extract_category(self, text: str) -> str:
        """提取药品分类"""
        patterns = [
            r"分类[：:]\s*([^\n\r]+)",
            r"类别[：:]\s*([^\n\r]+)",
            r"属于[：:]\s*([^\n\r]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""

# 创建全局服务实例
bocha_api_service = BochaAPIService()
