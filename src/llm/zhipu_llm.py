#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智谱AI LLM集成模块
为Vanna提供智谱AI的LLM能力
"""

import logging
from typing import List, Dict, Any, Optional
from zai import ZhipuAiClient
import json

logger = logging.getLogger(__name__)

class ZhipuAI_LLM:
    """智谱AI LLM包装类，适配Vanna框架"""
    
    def __init__(self, api_key: str, model: str = "glm-4.5-flash"):
        """
        初始化智谱AI客户端
        
        Args:
            api_key: 智谱AI API密钥
            model: 使用的模型名称
        """
        self.client = ZhipuAiClient(api_key=api_key)
        self.model = model
        logger.info(f"智谱AI LLM初始化完成，模型: {model}")
    
    def generate_response(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        生成AI响应
        
        Args:
            messages: 消息列表，格式为[{"role": "user/assistant/system", "content": "内容"}]
            **kwargs: 其他参数，如max_tokens, temperature等
            
        Returns:
            AI生成的响应文本
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=kwargs.get('max_tokens', 4096),
                temperature=kwargs.get('temperature', 0.7),
                top_p=kwargs.get('top_p', 0.9),
                stream=kwargs.get('stream', False)
            )
            
            if hasattr(response, 'choices') and response.choices:
                return response.choices[0].message.content
            else:
                logger.error("智谱AI响应格式异常")
                return "抱歉，AI响应格式异常，请稍后重试。"
                
        except Exception as e:
            logger.error(f"智谱AI API调用失败: {e}")
            raise e
    
    def generate_sql(self, question: str, schema_info: str = "", 
                    similar_questions: List[str] = None, 
                    similar_sql: List[str] = None) -> str:
        """
        专门用于生成SQL的方法
        
        Args:
            question: 用户问题
            schema_info: 数据库模式信息
            similar_questions: 相似的问题示例
            similar_sql: 相似的SQL示例
            
        Returns:
            生成的SQL查询
        """
        # 构建系统提示
        system_prompt = """你是一个专业的SQL查询生成助手。请根据用户的问题和数据库模式生成准确的SQL查询。

请遵循以下规则：
1. 使用正确的表名和列名
2. 包含适当的JOIN操作
3. 使用合适的WHERE条件
4. 格式化SQL使其易读
5. 只返回SQL查询，不要包含其他解释
6. 如果问题不明确，请生成一个合理的查询
7. 确保SQL语法正确

数据库模式信息：
{schema_info}

相关示例问题：
{similar_questions}

相关示例SQL：
{similar_sql}""".format(
            schema_info=schema_info or "无",
            similar_questions="\n".join(similar_questions[:3]) if similar_questions else "无",
            similar_sql="\n".join(similar_sql[:3]) if similar_sql else "无"
        )
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"问题：{question}"}
        ]
        
        try:
            sql = self.generate_response(messages, temperature=0.3)  # 降低随机性
            
            # 清理SQL（移除代码块标记等）
            sql = self._clean_sql(sql)
            return sql
            
        except Exception as e:
            logger.error(f"生成SQL失败: {e}")
            return f"-- 生成SQL时出错: {str(e)}"
    
    def generate_questions(self, schema_info: str = "") -> List[str]:
        """
        生成示例问题
        
        Args:
            schema_info: 数据库模式信息
            
        Returns:
            生成的问题列表
        """
        system_prompt = f"""基于以下数据库模式，生成5个有代表性的问题，这些问题应该能够展示数据库的主要功能：

{schema_info}

请生成的问题应该：
1. 涵盖不同的查询类型（SELECT、JOIN、聚合等）
2. 涉及不同的表
3. 包含各种条件查询
4. 问题要具体且实用

只返回问题列表，每行一个问题，不要包含其他内容。"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "请生成示例问题"}
        ]
        
        try:
            response = self.generate_response(messages)
            questions = [q.strip() for q in response.split('\n') if q.strip()]
            return questions[:5]  # 限制为5个问题
            
        except Exception as e:
            logger.error(f"生成问题失败: {e}")
            return [
                "查询所有客户的信息",
                "统计每个城市的客户数量",
                "查看最近的订单信息",
                "找出销售额最高的产品",
                "查询某个客户的所有订单"
            ]
    
    def generate_followup_questions(self, question: str, sql: str, 
                                  result_summary: str = "", df=None, **kwargs) -> List[str]:
        """
        生成后续问题
        
        Args:
            question: 原始问题
            sql: 执行的SQL
            result_summary: 结果摘要
            df: 数据框（可选，用于生成更相关的后续问题）
            **kwargs: 其他参数
            
        Returns:
            后续问题列表
        """
        # 生成数据框摘要信息
        df_info = ""
        if df is not None:
            try:
                df_info = f"\n数据结果信息:\n- 行数: {len(df)}\n- 列数: {len(df.columns)}\n- 列名: {', '.join(df.columns.tolist())}"
                if not df.empty:
                    # 添加数值列的统计信息
                    numeric_cols = df.select_dtypes(include=['number']).columns
                    if len(numeric_cols) > 0:
                        df_info += f"\n- 数值列: {', '.join(numeric_cols.tolist())}"
            except Exception as e:
                logger.warning(f"处理DataFrame信息时出错: {e}")
        
        system_prompt = """基于用户的问题、执行的SQL和结果，生成3-5个相关的后续问题。

这些后续问题应该：
1. 与原始问题相关
2. 能够进一步探索数据
3. 提供更深入的分析
4. 问题要具体且实用
5. 基于实际的数据结构和内容

只返回问题列表，每行一个问题，不要包含其他内容。"""
        
        user_content = f"原始问题: {question}\n执行的SQL: {sql}\n结果摘要: {result_summary}{df_info}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        try:
            response = self.generate_response(messages)
            questions = [q.strip() for q in response.split('\n') if q.strip()]
            return questions[:5]  # 限制为5个问题
            
        except Exception as e:
            logger.error(f"生成后续问题失败: {e}")
            return [
                "能否按时间排序显示结果？",
                "能否统计一下总数？",
                "能否按某个字段分组？",
                "能否添加更多筛选条件？"
            ]
    
    def generate_plotly_code(self, question: str, sql: str, df_metadata: str) -> str:
        """
        生成Plotly可视化代码
        
        Args:
            question: 问题
            sql: SQL查询
            df_metadata: DataFrame元数据
            
        Returns:
            Plotly代码
        """
        system_prompt = """基于问题、SQL查询和DataFrame元数据，生成Plotly可视化代码。

要求：
1. 选择合适的图表类型（柱状图、折线图、饼图等）
2. 代码要完整且可执行
3. 图表要美观且有意义
4. 使用中文标签
5. 只返回Python代码，不要包含其他内容

DataFrame元数据：
{df_metadata}""".format(df_metadata=df_metadata)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"问题: {question}\nSQL: {sql}"}
        ]
        
        try:
            code = self.generate_response(messages, temperature=0.5)
            return self._clean_python_code(code)
            
        except Exception as e:
            logger.error(f"生成Plotly代码失败: {e}")
            return """
import plotly.express as px
import plotly.graph_objects as go

# 基础柱状图
fig = px.bar(df, x=df.columns[0], y=df.columns[1], title='数据可视化')
fig.show()
"""
    
    def _clean_sql(self, sql: str) -> str:
        """清理SQL代码"""
        sql = sql.strip()
        
        # 移除代码块标记
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]
        
        if sql.endswith("```"):
            sql = sql[:-3]
        
        # 移除多余的空白行
        lines = [line.strip() for line in sql.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def _clean_python_code(self, code: str) -> str:
        """清理Python代码"""
        code = code.strip()
        
        # 移除代码块标记
        if code.startswith("```python"):
            code = code[9:]
        elif code.startswith("```"):
            code = code[3:]
        
        if code.endswith("```"):
            code = code[:-3]
        
        return code.strip()

def test_zhipu_llm():
    """测试智谱AI LLM功能"""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from config.config import vanna_config
    
    try:
        llm = ZhipuAI_LLM(
            api_key=vanna_config['api_key'],
            model=vanna_config['model']
        )
        
        # 测试基本对话
        print("测试基本对话...")
        messages = [
            {"role": "user", "content": "你好，请介绍一下你自己"}
        ]
        response = llm.generate_response(messages)
        print(f"AI回复: {response}")
        
        # 测试SQL生成
        print("\n测试SQL生成...")
        sql = llm.generate_sql("查询所有客户信息", "CREATE TABLE customers (id INT, name VARCHAR(100))")
        print(f"生成的SQL: {sql}")
        
        print("\n智谱AI LLM测试完成！")
        
    except Exception as e:
        print(f"测试失败: {e}")

if __name__ == "__main__":
    test_zhipu_llm()
