"""
OCR服务
处理图片文字识别
"""
from typing import Optional, Dict, Any, List
from loguru import logger
import base64
import io

from app.config import settings


class OCRService:
    """
    OCR识别服务
    提供图片文字识别功能
    """
    
    def __init__(self):
        self.enabled = getattr(settings, 'ocr_enabled', False)
        self.provider = getattr(settings, 'ocr_provider', 'local')  # local / baidu / tencent
        logger.info(f"OCR service initialized: provider={self.provider}, enabled={self.enabled}")
    
    async def recognize_text(
        self, 
        image_data: bytes,
        language: str = "zh-CN"
    ) -> Dict[str, Any]:
        """
        识别图片中的文字
        
        Args:
            image_data: 图片数据（字节流）
            language: 识别语言
            
        Returns:
            Dict[str, Any]: 识别结果
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "OCR service is disabled",
                "text": "",
                "confidence": 0
            }
        
        try:
            if self.provider == "baidu":
                return await self._recognize_baidu(image_data, language)
            elif self.provider == "tencent":
                return await self._recognize_tencent(image_data, language)
            else:
                return await self._recognize_local(image_data)
                
        except Exception as e:
            logger.error(f"OCR recognition failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0
            }
    
    async def recognize_from_base64(
        self,
        base64_data: str,
        language: str = "zh-CN"
    ) -> Dict[str, Any]:
        """
        从Base64数据识别文字
        
        Args:
            base64_data: Base64编码的图片数据
            language: 识别语言
            
        Returns:
            Dict[str, Any]: 识别结果
        """
        try:
            image_data = base64.b64decode(base64_data)
            return await self.recognize_text(image_data, language)
        except Exception as e:
            logger.error(f"Failed to decode base64 data: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to decode base64: {str(e)}",
                "text": "",
                "confidence": 0
            }
    
    async def recognize_from_url(
        self,
        image_url: str,
        language: str = "zh-CN"
    ) -> Dict[str, Any]:
        """
        从URL识别文字
        
        Args:
            image_url: 图片URL
            language: 识别语言
            
        Returns:
            Dict[str, Any]: 识别结果
        """
        try:
            from app.common.http_client import HttpClient
            
            async with HttpClient() as client:
                response = await client.get(image_url)
                
                if response.status_code == 200:
                    return await self.recognize_text(response.content, language)
                else:
                    return {
                        "success": False,
                        "error": f"Failed to fetch image: {response.status_code}",
                        "text": "",
                        "confidence": 0
                    }
                    
        except Exception as e:
            logger.error(f"Failed to fetch image from URL: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0
            }
    
    async def recognize_layout(
        self,
        image_data: bytes
    ) -> List[Dict[str, Any]]:
        """
        识别文字布局（返回每个文字块的位置和信息）
        
        Args:
            image_data: 图片数据
            
        Returns:
            List[Dict[str, Any]]: 文字块列表
        """
        if not self.enabled:
            return []
        
        try:
            if self.provider == "baidu":
                return await self._recognize_layout_baidu(image_data)
            elif self.provider == "tencent":
                return await self._recognize_layout_tencent(image_data)
            else:
                return []
                
        except Exception as e:
            logger.error(f"OCR layout recognition failed: {str(e)}")
            return []
    
    async def _recognize_local(self, image_data: bytes) -> Dict[str, Any]:
        """本地OCR识别（需要安装tesseract）"""
        try:
            import pytesseract
            from PIL import Image
            
            image = Image.open(io.BytesIO(image_data))
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            
            return {
                "success": True,
                "text": text.strip(),
                "confidence": 0.8,  # 本地OCR不返回置信度
                "language": "zh-CN+en"
            }
            
        except ImportError:
            logger.warning("tesseract not installed, falling back to mock")
            return {
                "success": True,
                "text": "[OCR Mock Result - Install tesseract for real OCR]",
                "confidence": 0.5
            }
    
    async def _recognize_baidu(self, image_data: bytes, language: str) -> Dict[str, Any]:
        """百度OCR识别"""
        try:
            import aip
            
            app_id = getattr(settings, 'baidu_ocr_app_id', '')
            api_key = getattr(settings, 'baidu_ocr_api_key', '')
            secret_key = getattr(settings, 'baidu_ocr_secret_key', '')
            
            client = aip.AipOcr(app_id, api_key, secret_key)
            
            result = client.basicGeneral(image_data)
            
            if 'words_result' in result:
                words = [item['words'] for item in result['words_result']]
                text = '\n'.join(words)
                
                return {
                    "success": True,
                    "text": text,
                    "confidence": result.get('words_result_num', 0) / max(len(words), 1),
                    "language": language
                }
            else:
                return {
                    "success": False,
                    "error": result.get('error_msg', 'Unknown error'),
                    "text": "",
                    "confidence": 0
                }
                
        except Exception as e:
            logger.error(f"Baidu OCR failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0
            }
    
    async def _recognize_tencent(self, image_data: bytes, language: str) -> Dict[str, Any]:
        """腾讯OCR识别"""
        # TODO: 实现腾讯OCR
        logger.warning("Tencent OCR not implemented")
        return {
            "success": False,
            "error": "Tencent OCR not implemented",
            "text": "",
            "confidence": 0
        }
    
    async def _recognize_layout_baidu(self, image_data: bytes) -> List[Dict[str, Any]]:
        """百度OCR布局识别"""
        try:
            import aip
            
            app_id = getattr(settings, 'baidu_ocr_app_id', '')
            api_key = getattr(settings, 'baidu_ocr_api_key', '')
            secret_key = getattr(settings, 'baidu_ocr_secret_key', '')
            
            client = aip.AipOcr(app_id, api_key, secret_key)
            
            result = client.tableRecognition(image_data)
            
            if 'result' in result:
                return result['result'].get('body', [])
            return []
            
        except Exception as e:
            logger.error(f"Baidu OCR layout failed: {str(e)}")
            return []
    
    async def _recognize_layout_tencent(self, image_data: bytes) -> List[Dict[str, Any]]:
        """腾讯OCR布局识别"""
        return []


# 全局OCR服务实例
ocr_service = OCRService()
