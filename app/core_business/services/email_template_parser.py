import re
import json
from typing import List, Dict, Optional, Any
from loguru import logger


class EmailTemplateParser:
    """
    结构化邮件模板解析引擎

    功能：
    1. 智能识别：从样例邮件中自动识别固定文本标签和变量值
    2. 邮件解析：根据模板规则从邮件内容中提取结构化数据
    """

    def analyze_template(self, sample_text: str) -> Dict[str, Any]:
        """
        智能分析样例邮件，识别字段标签和变量

        Args:
            sample_text: 样例邮件文本

        Returns:
            分析结果，包含块分隔符和字段定义
        """
        lines = sample_text.strip().split('\n')
        
        block_separator = ""
        fields = []
        
        title_lines = []
        key_value_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            
            if not line_stripped:
                continue
            
            if line_stripped.startswith('#'):
                title_lines.append(line_stripped)
                continue
            
            colon_match = re.match(r'^(.+?)[:\：]\s*(.+)$', line_stripped)
            if colon_match:
                key_value_lines.append((colon_match.group(1).strip(), colon_match.group(2).strip()))
        
        if len(title_lines) >= 2:
            block_separator = title_lines[-1]
        
        for key, value in key_value_lines:
            field_info = self._infer_field_type(key, value)
            fields.append(field_info)
        
        return {
            "block_separator": block_separator,
            "fields": fields
        }

    def _infer_field_type(self, label: str, sample_value: str) -> Dict[str, Any]:
        """
        根据标签和样例值推断字段类型

        Args:
            label: 字段标签（如"项目名称"）
            sample_value: 样例值（如"CMIT 月度更新"）

        Returns:
            字段定义字典
        """
        field_name = self._label_to_field_name(label)
        value_type = "string"
        required = False
        
        if re.match(r'^\d{4}-\d{2}-\d{2}$', sample_value):
            value_type = "date"
        elif re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', sample_value):
            value_type = "email"
        elif re.match(r'^\d+$', sample_value):
            value_type = "integer"
        elif re.match(r'^\d+\.\d+$', sample_value):
            value_type = "float"
        
        if "节点名称" in label or "node_name" in field_name:
            required = True
        if "节点状态" in label or "node_status" in field_name:
            required = True
        
        return {
            "field_name": field_name,
            "label_prefix": label,
            "value_type": value_type,
            "required": required,
            "sample_value": sample_value
        }

    def _label_to_field_name(self, label: str) -> str:
        """
        将中文标签转换为系统字段名
        
        Args:
            label: 中文标签（如"当前节点名称"）
        
        Returns:
            系统字段名（如"node_name"）
        """
        mapping = {
            "项目名称": "project_name",
            "当前节点名称": "node_name",
            "节点名称": "node_name",
            "当前节点状态": "node_status",
            "节点状态": "node_status",
            "状态": "node_status",
            "同步日期": "sync_date",
            "日期": "sync_date",
            "汇报人": "reporter",
            "汇报人邮箱": "reporter_email",
            "邮箱": "reporter_email",
            "负责人": "assignee",
            "处理人": "assignee",
            "完成时间": "completed_time",
            "开始时间": "start_time",
            "备注": "remark",
            "说明": "remark"
        }
        
        for key, value in mapping.items():
            if key in label:
                return value
        
        name = re.sub(r'[^\w\u4e00-\u9fa5]', '', label)
        if not name:
            return "unknown"
        
        parts = []
        for char in name:
            if char >= '\u4e00' and char <= '\u9fa5':
                parts.append(char)
            else:
                parts.append(char)
        
        result = "_".join(parts).lower()
        return result[:30]

    def parse(self, email_body: str, pattern: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        根据模板规则解析邮件内容

        Args:
            email_body: 邮件正文（纯文本或HTML）
            pattern: 模板规则

        Returns:
            解析出的记录列表，每条记录对应一个节点状态块
        """
        results = []
        
        text = self._clean_email_body(email_body)
        
        if not text or not pattern:
            return results
        
        separator = pattern.get("block_separator", "")
        fields = pattern.get("fields", [])
        
        if separator and separator in text:
            blocks = text.split(separator)[1:]
        else:
            blocks = [text]
        
        for block in blocks:
            record = self._parse_block(block, fields)
            
            required_fields = [f["field_name"] for f in fields if f.get("required")]
            if all(r in record and record[r] for r in required_fields):
                results.append(record)
        
        return results

    def _clean_email_body(self, body: str) -> str:
        """
        清洗邮件正文，去除HTML标签等

        Args:
            body: 邮件正文

        Returns:
            纯文本内容
        """
        if not body:
            return ""
        
        body = body.strip()
        
        if '<' in body and '>' in body:
            body = re.sub(r'<[^>]+>', '\n', body)
            body = re.sub(r'\n+', '\n', body)
        
        body = re.sub(r'\r\n', '\n', body)
        body = re.sub(r'[ \t]+', ' ', body)
        
        return body.strip()

    def _parse_block(self, block: str, fields: List[Dict[str, Any]]) -> Dict[str, str]:
        """
        解析单个数据块

        Args:
            block: 数据块文本
            fields: 字段定义列表

        Returns:
            解析出的字段值字典
        """
        record = {}
        
        for field in fields:
            label_prefix = field.get("label_prefix", "")
            field_name = field.get("field_name", "")
            
            if not label_prefix or not field_name:
                continue
            
            value = self._extract_field(block, label_prefix)
            if value:
                record[field_name] = value.strip()
        
        return record

    def _extract_field(self, block: str, label_prefix: str) -> Optional[str]:
        """
        在块中提取字段值

        Args:
            block: 数据块文本
            label_prefix: 字段标签前缀

        Returns:
            提取的字段值，如果未找到返回None
        """
        escaped_prefix = re.escape(label_prefix)
        
        pattern = rf'{escaped_prefix}[:\：]?\s*(.*?)(?:\n|$)'
        match = re.search(pattern, block, re.IGNORECASE)
        
        if match:
            return match.group(1).strip()
        
        return None

    def validate_pattern(self, pattern: Dict[str, Any]) -> List[str]:
        """
        验证模板规则的合法性

        Args:
            pattern: 模板规则

        Returns:
            错误信息列表，如果验证通过返回空列表
        """
        errors = []
        
        if not isinstance(pattern, dict):
            errors.append("模板规则必须是JSON对象")
            return errors
        
        fields = pattern.get("fields", [])
        
        if not isinstance(fields, list):
            errors.append("fields必须是数组")
            return errors
        
        field_names = []
        for i, field in enumerate(fields):
            if not isinstance(field, dict):
                errors.append(f"第{i+1}个字段定义不是对象")
                continue
            
            field_name = field.get("field_name")
            label_prefix = field.get("label_prefix")
            
            if not field_name:
                errors.append(f"第{i+1}个字段缺少field_name")
            if not label_prefix:
                errors.append(f"第{i+1}个字段缺少label_prefix")
            
            if field_name in field_names:
                errors.append(f"字段名'{field_name}'重复")
            field_names.append(field_name)
        
        return errors

    def validate_status_mapping(self, mapping: Dict[str, str]) -> List[str]:
        """
        验证状态值映射的合法性

        Args:
            mapping: 状态值映射字典

        Returns:
            错误信息列表，如果验证通过返回空列表
        """
        errors = []
        
        allowed_statuses = {"planned", "active", "completed", "blocked", "error"}
        
        if not isinstance(mapping, dict):
            errors.append("状态映射必须是JSON对象")
            return errors
        
        for email_status, system_status in mapping.items():
            if not email_status:
                errors.append("邮件状态值不能为空")
            if system_status not in allowed_statuses:
                errors.append(f"系统状态'{system_status}'不合法，必须是: {', '.join(allowed_statuses)}")
        
        return errors


email_template_parser = EmailTemplateParser()