import httpx
import base64
from typing import Optional, Dict, Any, List
import json

class HealthOCRService:
    def __init__(self):
        self.api_key = "sk-8151dcc2b9d14d2f8cca724b1cd73357"
        self.ocr_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.llm_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def analyze_health_report(self, image_data: bytes) -> Dict[str, Any]:
        """分析体检报告图片"""
        try:
            # 第一步：OCR识别
            ocr_result = await self._perform_ocr(image_data)
            if not ocr_result["success"]:
                return ocr_result
            
            # 第二步：大模型分析
            analysis_result = await self._analyze_with_llm(ocr_result["text"])
            if not analysis_result["success"]:
                return analysis_result
            
            return {
                "success": True,
                "ocr_result": ocr_result,
                "analysis": analysis_result["analysis"]
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "ocr_result": None,
                "analysis": None
            }

    async def _perform_ocr(self, image_data: bytes) -> Dict[str, Any]:
        """执行OCR识别"""
        try:
            # 将图片转换为base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # 构建OCR请求数据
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
                            "text": "请识别这张体检报告中的所有文字内容，包括检查项目名称、数值、单位、参考范围等信息。请按照原始格式输出，保持数据的完整性。"
                        }
                    ]
                }]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.ocr_url,
                    headers=self.headers,
                    json=data,
                    timeout=120.0
                )
                response.raise_for_status()
                result = response.json()
                
                # 提取OCR识别结果
                ocr_text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                return {
                    "success": True,
                    "text": ocr_text
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"OCR识别失败: {str(e)}",
                "text": ""
            }

    async def _analyze_with_llm(self, ocr_text: str) -> Dict[str, Any]:
        """使用大模型分析OCR结果"""
        try:
            # 构建大模型分析请求
            data = {
                "model": "deepseek-v3.2-exp",
                "messages": [{
                    "role": "user",
                    "content": f"""请分析以下体检报告的文字内容，提取出所有的健康指标数据。

体检报告内容：
{ocr_text}

请按照以下JSON格式输出分析结果：
{{
    "health_data": [
        {{
            "type": "检查项目名称",
            "value": 数值,
            "unit": "单位",
            "reference_range": "参考范围",
            "status": "正常/异常/偏高/偏低",
            "description": "详细说明"
        }}
    ],
    "summary": "整体健康评估摘要",
    "recommendations": "建议和注意事项"
}}

要求：
1. 提取所有数值型的健康指标
2. 判断每个指标是否在正常范围内
3. 提供专业的健康建议
4. 只返回JSON格式，不要其他文字"""
                }]
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.llm_url,
                    headers=self.headers,
                    json=data,
                    timeout=180.0
                )
                response.raise_for_status()
                result = response.json()
                
                # 提取大模型分析结果
                analysis_text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                # 尝试解析JSON
                try:
                    analysis_data = json.loads(analysis_text)
                    return {
                        "success": True,
                        "analysis": analysis_data
                    }
                except json.JSONDecodeError:
                    # 如果JSON解析失败，返回原始文本
                    return {
                        "success": True,
                        "analysis": {
                            "raw_text": analysis_text,
                            "health_data": [],
                            "summary": "分析完成，但格式解析失败",
                            "recommendations": "请查看原始分析结果"
                        }
                    }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"大模型分析失败: {str(e)}",
                "analysis": None
            }

    def _parse_health_data(self, text: str) -> List[Dict[str, Any]]:
        """解析健康数据（备用方法）"""
        health_data = []
        
        # 简单的关键词匹配来提取常见健康指标
        common_indicators = {
            "血压": ["收缩压", "舒张压", "SBP", "DBP"],
            "血糖": ["空腹血糖", "餐后血糖", "GLU", "FPG"],
            "血脂": ["总胆固醇", "甘油三酯", "高密度脂蛋白", "低密度脂蛋白"],
            "肝功能": ["谷丙转氨酶", "谷草转氨酶", "总胆红素", "ALT", "AST"],
            "肾功能": ["肌酐", "尿素氮", "尿酸", "CREA", "BUN"],
            "血常规": ["白细胞", "红细胞", "血红蛋白", "血小板", "WBC", "RBC", "HGB", "PLT"]
        }
        
        # 这里可以添加更复杂的解析逻辑
        # 目前返回空列表，依赖大模型分析
        
        return health_data

# 创建全局服务实例
health_ocr_service = HealthOCRService()
