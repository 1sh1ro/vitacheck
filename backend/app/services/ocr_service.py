import httpx
import base64
from typing import Optional, Dict, Any
from app.config import settings
import json

class OCRService:
    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def analyze_food_image(self, image_data: bytes) -> Dict[str, Any]:
        """分析食品图片，判断是否可以食用"""
        try:
            # 将图片转换为base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # 构建请求数据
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
                            "text": "请分析这张图片中的食品，告诉我：1. 这是什么食品？2. 是否可以安全食用？3. 有什么注意事项？4. 如果有药物相互作用的风险，请特别说明。请用中文回答。"
                        }
                    ]
                }]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                
                # 提取AI回复内容
                ai_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                return {
                    "success": True,
                    "result": ai_response,
                    "analysis": self._parse_food_analysis(ai_response)
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "result": None
            }

    async def analyze_medicine_image(self, image_data: bytes) -> Dict[str, Any]:
        """分析药品图片，识别药品信息"""
        try:
            # 将图片转换为base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # 构建请求数据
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
                            "text": "请识别这张图片中的药品信息，包括：1. 药品名称 2. 主要成分 3. 适应症 4. 用法用量 5. 注意事项 6. 可能的药物相互作用。请用中文回答。"
                        }
                    ]
                }]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                
                # 提取AI回复内容
                ai_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                return {
                    "success": True,
                    "result": ai_response,
                    "analysis": self._parse_medicine_analysis(ai_response)
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "result": None
            }

    def _parse_food_analysis(self, response: str) -> Dict[str, Any]:
        """解析食品分析结果"""
        analysis = {
            "food_name": "未知",
            "is_safe": "unknown",
            "warnings": [],
            "interactions": []
        }
        
        # 简单的关键词匹配来提取信息
        response_lower = response.lower()
        
        # 判断安全性
        if any(word in response_lower for word in ["安全", "可以", "正常", "无问题"]):
            analysis["is_safe"] = "safe"
        elif any(word in response_lower for word in ["注意", "谨慎", "适量", "避免"]):
            analysis["is_safe"] = "warning"
        elif any(word in response_lower for word in ["危险", "有毒", "禁止", "不能"]):
            analysis["is_safe"] = "danger"
        
        # 提取食品名称（简单实现）
        if "这是" in response:
            start = response.find("这是") + 2
            end = response.find("，", start)
            if end == -1:
                end = response.find("。", start)
            if end > start:
                analysis["food_name"] = response[start:end].strip()
        
        return analysis

    def _parse_medicine_analysis(self, response: str) -> Dict[str, Any]:
        """解析药品分析结果"""
        analysis = {
            "medicine_name": "未知",
            "ingredients": [],
            "indications": [],
            "dosage": "",
            "warnings": [],
            "interactions": []
        }
        
        # 简单的关键词匹配来提取信息
        response_lower = response.lower()
        
        # 提取药品名称
        if "药品名称" in response or "名称" in response:
            lines = response.split('\n')
            for line in lines:
                if "名称" in line or "药品" in line:
                    analysis["medicine_name"] = line.strip()
                    break
        
        return analysis

# 创建全局OCR服务实例
ocr_service = OCRService()
