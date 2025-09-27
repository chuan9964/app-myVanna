#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna应用主文件
集成ZhipuAI、ChromaDB和MySQL的智能SQL生成系统
"""

import os
import sys
import logging
from typing import List, Dict, Any, Optional
import pandas as pd
import pymysql
from sqlalchemy import create_engine, text
import chromadb
from chromadb.config import Settings
from zai import ZhipuAiClient
import vanna
from vanna.base import VannaBase
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.llm.zhipu_llm import ZhipuAI_LLM
from config.config import vanna_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleVectorStore:
    """简单的向量存储类"""
    
    def __init__(self, client, collection_name: str):
        self.client = client
        self.collection_name = collection_name
        self.collection = None
        self._init_collection()
    
    def _init_collection(self):
        """初始化集合"""
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            logger.error(f"初始化ChromaDB集合失败: {e}")
            self.collection = None
    
    def add_question_sql(self, question: str, sql: str, **kwargs):
        """添加问答对"""
        if not self.collection:
            return
        try:
            self.collection.add(
                documents=[f"问题: {question}\nSQL: {sql}"],
                metadatas=[{"question": question, "sql": sql, "type": "question_sql"}],
                ids=[f"qs_{len(self.collection.get()['ids'])}"]
            )
        except Exception as e:
            logger.error(f"添加问答对失败: {e}")
    
    def add_ddl(self, ddl: str, **kwargs):
        """添加DDL"""
        if not self.collection:
            return
        try:
            self.collection.add(
                documents=[ddl],
                metadatas=[{"type": "ddl"}],
                ids=[f"ddl_{len(self.collection.get()['ids'])}"]
            )
        except Exception as e:
            logger.error(f"添加DDL失败: {e}")
    
    def add_documentation(self, documentation: str, **kwargs):
        """添加文档"""
        if not self.collection:
            return
        try:
            self.collection.add(
                documents=[documentation],
                metadatas=[{"type": "documentation"}],
                ids=[f"doc_{len(self.collection.get()['ids'])}"]
            )
        except Exception as e:
            logger.error(f"添加文档失败: {e}")
    
    def similarity_search(self, query_text: str, n_results: int = 5):
        """相似性搜索"""
        if not self.collection:
            return []
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results
            )
            
            # 转换结果格式
            formatted_results = []
            if results['metadatas'] and results['metadatas'][0]:
                for i, metadata in enumerate(results['metadatas'][0]):
                    formatted_results.append({
                        'question': metadata.get('question', ''),
                        'sql': metadata.get('sql', ''),
                        'ddl': metadata.get('ddl', ''),
                        'documentation': metadata.get('documentation', ''),
                        'type': metadata.get('type', '')
                    })
            
            return formatted_results
        except Exception as e:
            logger.error(f"相似性搜索失败: {e}")
            return []


class MySQL_DB:
    """MySQL数据库连接类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.engine = None
        self._connect()
    
    def _connect(self):
        """建立数据库连接"""
        try:
            # URL编码密码中的特殊字符
            import urllib.parse
            encoded_password = urllib.parse.quote_plus(self.config['password'])
            
            connection_string = (
                f"mysql+pymysql://{self.config['user']}:{encoded_password}"
                f"@{self.config['host']}:{self.config['port']}/{self.config['database']}"
            )
            self.engine = create_engine(connection_string, echo=False)
            logger.info("MySQL数据库连接成功")
        except Exception as e:
            logger.error(f"MySQL数据库连接失败: {e}")
            raise e
    
    def run_sql(self, sql: str) -> pd.DataFrame:
        """执行SQL查询并返回DataFrame"""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(sql))
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                return df
        except Exception as e:
            logger.error(f"SQL执行失败: {e}")
            raise e
    
    def get_schema(self) -> str:
        """获取数据库模式信息"""
        try:
            schema_sql = """
            SELECT 
                TABLE_NAME,
                COLUMN_NAME,
                DATA_TYPE,
                IS_NULLABLE,
                COLUMN_KEY,
                COLUMN_COMMENT
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = :schema_name
            ORDER BY TABLE_NAME, ORDINAL_POSITION
            """
            
            with self.engine.connect() as connection:
                result = connection.execute(text(schema_sql), {"schema_name": self.config['database']})
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                
            # 格式化模式信息
            schema_info = []
            current_table = None
            
            for _, row in df.iterrows():
                if current_table != row['TABLE_NAME']:
                    current_table = row['TABLE_NAME']
                    schema_info.append(f"\n-- 表: {current_table}")
                    schema_info.append(f"-- {row.get('COLUMN_COMMENT', '')}")
                
                col_info = f"  {row['COLUMN_NAME']} {row['DATA_TYPE']}"
                if row['IS_NULLABLE'] == 'NO':
                    col_info += " NOT NULL"
                if row['COLUMN_KEY'] == 'PRI':
                    col_info += " PRIMARY KEY"
                if row['COLUMN_KEY'] == 'MUL':
                    col_info += " INDEX"
                if row.get('COLUMN_COMMENT'):
                    col_info += f" -- {row['COLUMN_COMMENT']}"
                
                schema_info.append(col_info)
            
            return "\n".join(schema_info)
            
        except Exception as e:
            logger.error(f"获取数据库模式失败: {e}")
            return ""

class VannaZhipuAI(VannaBase):
    """集成ZhipuAI、ChromaDB和MySQL的Vanna实现"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config
        
        # 初始化组件
        self.llm = ZhipuAI_LLM(
            api_key=config['api_key'],
            model=config['model']
        )
        
        self.db = MySQL_DB(config)
        
        # 初始化ChromaDB - 使用绝对路径确保一致性
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        chroma_path = os.path.join(project_root, 'data', 'chroma_db')
        self.chroma_client = chromadb.PersistentClient(
            path=chroma_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        self.vectorstore = SimpleVectorStore(
            client=self.chroma_client,
            collection_name="vanna_sql_training"
        )
        
        logger.info("VannaZhipuAI初始化完成")
    
    # 实现VannaBase的抽象方法
    def add_ddl(self, ddl: str, **kwargs) -> str:
        """添加DDL到向量存储"""
        try:
            self.vectorstore.add_ddl(ddl=ddl)
            return "success"
        except Exception as e:
            logger.error(f"添加DDL失败: {e}")
            return f"error: {str(e)}"
    
    def add_documentation(self, documentation: str, **kwargs) -> str:
        """添加文档到向量存储"""
        try:
            self.vectorstore.add_documentation(documentation=documentation)
            return "success"
        except Exception as e:
            logger.error(f"添加文档失败: {e}")
            return f"error: {str(e)}"
    
    def add_question_sql(self, question: str, sql: str, **kwargs) -> str:
        """添加问答对到向量存储"""
        try:
            self.vectorstore.add_question_sql(question=question, sql=sql)
            return "success"
        except Exception as e:
            logger.error(f"添加问答对失败: {e}")
            return f"error: {str(e)}"
    
    def assistant_message(self, message: str) -> Any:
        """助手消息"""
        return {"role": "assistant", "content": message}
    
    def generate_embedding(self, text: str, **kwargs) -> List[float]:
        """生成文本嵌入向量"""
        try:
            # 使用智谱AI生成嵌入向量
            # 这里简化实现，实际应该调用智谱AI的嵌入API
            import hashlib
            # 使用文本的哈希值作为简单的向量表示
            hash_obj = hashlib.md5(text.encode())
            hash_bytes = hash_obj.digest()
            # 将哈希值转换为浮点数向量
            embedding = [float(b) / 255.0 for b in hash_bytes]
            return embedding
        except Exception as e:
            logger.error(f"生成嵌入向量失败: {e}")
            return [0.0] * 16  # 返回默认向量
    
    def get_related_ddl(self, question: str, **kwargs) -> List[str]:
        """获取相关的DDL"""
        try:
            results = self.vectorstore.similarity_search(
                query_text=question,
                n_results=kwargs.get('n_results', 5)
            )
            return [result.get('ddl', '') for result in results if result.get('ddl')]
        except Exception as e:
            logger.error(f"获取相关DDL失败: {e}")
            return []
    
    def get_related_documentation(self, question: str, **kwargs) -> List[str]:
        """获取相关的文档"""
        try:
            results = self.vectorstore.similarity_search(
                query_text=question,
                n_results=kwargs.get('n_results', 5)
            )
            return [result.get('documentation', '') for result in results if result.get('documentation')]
        except Exception as e:
            logger.error(f"获取相关文档失败: {e}")
            return []
    
    def get_similar_question_sql(self, question: str, **kwargs) -> List[Dict[str, str]]:
        """获取相似的问题和SQL"""
        try:
            results = self.vectorstore.similarity_search(
                query_text=question,
                n_results=kwargs.get('n_results', 5)
            )
            return [
                {
                    'question': result.get('question', ''),
                    'sql': result.get('sql', '')
                }
                for result in results
                if result.get('question') and result.get('sql')
            ]
        except Exception as e:
            logger.error(f"获取相似问答对失败: {e}")
            return []
    
    def get_training_data(self, **kwargs) -> pd.DataFrame:
        """获取训练数据"""
        try:
            # 从ChromaDB获取所有训练数据
            if not self.vectorstore.collection:
                return pd.DataFrame()
            
            data = self.vectorstore.collection.get()
            
            if not data or not data.get('ids'):
                return pd.DataFrame()
            
            # 解析训练数据
            training_records = []
            
            for i, (doc_id, document, metadata) in enumerate(zip(
                data['ids'], data['documents'], data['metadatas']
            )):
                data_type = metadata.get('type', 'unknown')
                
                if data_type == 'question_sql':
                    # 解析问题-SQL对
                    try:
                        lines = document.split('\n')
                        question = ''
                        sql = ''
                        ddl = metadata.get('ddl', '')
                        documentation = metadata.get('documentation', '')
                        
                        for line in lines:
                            if line.startswith('问题:'):
                                question = line.replace('问题:', '').strip()
                            elif line.startswith('SQL:'):
                                sql = line.replace('SQL:', '').strip()
                        
                        if question and sql:
                            training_records.append({
                                'id': doc_id,
                                'question': question,
                                'sql': sql,
                                'ddl': ddl,
                                'documentation': documentation
                            })
                    except Exception as e:
                        logger.warning(f"解析训练数据失败 {doc_id}: {e}")
                        continue
                
                elif data_type == 'ddl':
                    # DDL数据
                    training_records.append({
                        'id': doc_id,
                        'question': '',
                        'sql': '',
                        'ddl': document,
                        'documentation': metadata.get('documentation', '数据库结构定义')
                    })
            
            if training_records:
                df = pd.DataFrame(training_records)
                logger.info(f"获取到{len(training_records)}条训练数据")
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"获取训练数据失败: {e}")
            return pd.DataFrame()
    
    def remove_training_data(self, id: str, **kwargs) -> bool:
        """删除训练数据"""
        try:
            # 这里需要实现从ChromaDB删除训练数据的逻辑
            return True
        except Exception as e:
            logger.error(f"删除训练数据失败: {e}")
            return False
    
    def submit_prompt(self, prompt: str, **kwargs) -> str:
        """提交提示词到LLM"""
        try:
            messages = [
                {"role": "system", "content": "你是一个专业的SQL查询生成助手。"},
                {"role": "user", "content": prompt}
            ]
            return self.llm.generate_response(messages)
        except Exception as e:
            logger.error(f"提交提示词失败: {e}")
            return f"错误: {str(e)}"
    
    def system_message(self, message: str) -> Any:
        """系统消息"""
        return {"role": "system", "content": message}
    
    def user_message(self, message: str) -> Any:
        """用户消息"""
        return {"role": "user", "content": message}
    
    def get_schema(self) -> str:
        """获取数据库模式信息"""
        return self.db.get_schema()
    
    def generate_sql(self, question: str, **kwargs) -> str:
        """生成SQL查询"""
        try:
            # 获取相关的训练数据
            similar_questions = self.get_similar_questions(question)
            similar_sql = self.get_similar_sql(question)
            
            # 构建提示
            messages = [
                {
                    "role": "system",
                    "content": """你是一个专业的SQL查询生成助手。请根据用户的问题和数据库模式生成准确的SQL查询。

数据库模式信息：
{}

相关示例问题：
{}

相关示例SQL：
{}

请生成SQL查询，要求：
1. 使用正确的表名和列名
2. 包含适当的JOIN操作
3. 使用合适的WHERE条件
4. 格式化SQL使其易读
5. 只返回SQL查询，不要包含其他解释""".format(
                        self.db.get_schema(),
                        "\n".join(similar_questions[:3]) if similar_questions else "无",
                        "\n".join(similar_sql[:3]) if similar_sql else "无"
                    )
                },
                {
                    "role": "user",
                    "content": f"问题：{question}"
                }
            ]
            
            sql = self.llm.generate_response(messages)
            
            # 清理SQL（移除代码块标记等）
            sql = sql.strip()
            if sql.startswith("```sql"):
                sql = sql[6:]
            if sql.startswith("```"):
                sql = sql[3:]
            if sql.endswith("```"):
                sql = sql[:-3]
            
            return sql.strip()
            
        except Exception as e:
            logger.error(f"生成SQL失败: {e}")
            return f"-- 生成SQL时出错: {str(e)}"
    
    def run_sql(self, sql: str) -> pd.DataFrame:
        """执行SQL查询"""
        return self.db.run_sql(sql)
    
    def get_similar_questions(self, question: str, n_results: int = 5) -> List[str]:
        """获取相似的问题"""
        try:
            results = self.vectorstore.similarity_search(
                query_text=question,
                n_results=n_results
            )
            return [result.get('question', '') for result in results if result.get('question')]
        except Exception as e:
            logger.error(f"获取相似问题失败: {e}")
            return []
    
    def get_similar_sql(self, question: str, n_results: int = 5) -> List[str]:
        """获取相似的SQL"""
        try:
            results = self.vectorstore.similarity_search(
                query_text=question,
                n_results=n_results
            )
            return [result.get('sql', '') for result in results if result.get('sql')]
        except Exception as e:
            logger.error(f"获取相似SQL失败: {e}")
            return []
    
    def train(self, question: str = None, sql: str = None, ddl: str = None, documentation: str = None, **kwargs) -> str:
        """训练模型"""
        try:
            if question and sql:
                # 存储问答对
                result = self.add_question_sql(question=question, sql=sql)
                if result == "success":
                    logger.info(f"已添加训练数据: {question[:50]}...")
                return result
            elif ddl:
                # 存储DDL
                result = self.add_ddl(ddl=ddl)
                if result == "success":
                    logger.info("已添加DDL数据")
                return result
            elif documentation:
                # 存储文档
                result = self.add_documentation(documentation=documentation)
                if result == "success":
                    logger.info("已添加文档数据")
                return result
            else:
                return "error: 缺少必要的训练数据"
                
        except Exception as e:
            logger.error(f"训练失败: {e}")
            return f"error: {str(e)}"
    

def main():
    """主函数"""
    try:
        # 初始化Vanna应用
        vn = VannaZhipuAI(vanna_config)
        
        # 测试连接
        logger.info("测试数据库连接...")
        test_df = vn.run_sql("SELECT 1 as test")
        logger.info(f"数据库连接测试成功: {test_df}")
        
        # 测试AI生成
        logger.info("测试AI生成...")
        test_question = "查询所有客户的信息"
        test_sql = vn.generate_sql(test_question)
        logger.info(f"问题: {test_question}")
        logger.info(f"生成的SQL: {test_sql}")
        
        # 测试SQL执行
        if test_sql and not test_sql.startswith("--"):
            logger.info("测试SQL执行...")
            result_df = vn.run_sql(test_sql)
            logger.info(f"查询结果: {result_df}")
        
        logger.info("Vanna应用初始化完成！")
        return vn
        
    except Exception as e:
        logger.error(f"Vanna应用初始化失败: {e}")
        raise e

if __name__ == "__main__":
    vn = main()
