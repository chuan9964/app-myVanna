#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库连接和训练数据管理模块
提供MySQL数据库连接、模式获取和训练数据管理功能
"""

import logging
import pandas as pd
import pymysql
from sqlalchemy import create_engine, text, MetaData, Table, Column, String, Text
from sqlalchemy.orm import sessionmaker
from typing import List, Dict, Any, Optional, Tuple
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class MySQL_DB:
    """MySQL数据库连接和管理类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化MySQL数据库连接
        
        Args:
            config: 数据库配置字典
        """
        self.config = config
        self.engine = None
        self.metadata = None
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
            self.engine = create_engine(
                connection_string, 
                echo=False,
                pool_pre_ping=True,  # 连接池预检查
                pool_recycle=3600    # 连接回收时间
            )
            self.metadata = MetaData()
            logger.info(f"MySQL数据库连接成功: {self.config['host']}:{self.config['port']}/{self.config['database']}")
        except Exception as e:
            logger.error(f"MySQL数据库连接失败: {e}")
            raise e
    
    def test_connection(self) -> bool:
        """测试数据库连接"""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                return True
        except Exception as e:
            logger.error(f"数据库连接测试失败: {e}")
            return False
    
    def run_sql(self, sql: str) -> pd.DataFrame:
        """
        执行SQL查询并返回DataFrame
        
        Args:
            sql: SQL查询语句
            
        Returns:
            查询结果DataFrame
        """
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(sql))
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                logger.info(f"SQL执行成功，返回{len(df)}行数据")
                return df
        except Exception as e:
            logger.error(f"SQL执行失败: {e}")
            logger.error(f"SQL语句: {sql}")
            raise e
    
    def get_schema(self) -> str:
        """
        获取数据库模式信息
        
        Returns:
            格式化的数据库模式字符串
        """
        try:
            schema_sql = """
            SELECT 
                TABLE_NAME,
                COLUMN_NAME,
                DATA_TYPE,
                IS_NULLABLE,
                COLUMN_KEY,
                COLUMN_COMMENT,
                ORDINAL_POSITION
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
                    if current_table is not None:
                        schema_info.append("")  # 表之间添加空行
                    
                    current_table = row['TABLE_NAME']
                    schema_info.append(f"-- 表: {current_table}")
                    if row.get('COLUMN_COMMENT'):
                        schema_info.append(f"-- {row['COLUMN_COMMENT']}")
                
                col_info = f"  {row['COLUMN_NAME']} {row['DATA_TYPE']}"
                if row['IS_NULLABLE'] == 'NO':
                    col_info += " NOT NULL"
                if row['COLUMN_KEY'] == 'PRI':
                    col_info += " PRIMARY KEY"
                if row['COLUMN_KEY'] == 'MUL':
                    col_info += " INDEX"
                if row['COLUMN_KEY'] == 'UNI':
                    col_info += " UNIQUE"
                if row.get('COLUMN_COMMENT'):
                    col_info += f" -- {row['COLUMN_COMMENT']}"
                
                schema_info.append(col_info)
            
            return "\n".join(schema_info)
            
        except Exception as e:
            logger.error(f"获取数据库模式失败: {e}")
            return ""
    
    def get_table_info(self) -> List[Dict[str, Any]]:
        """
        获取表信息列表
        
        Returns:
            表信息列表
        """
        try:
            table_sql = """
            SELECT 
                TABLE_NAME,
                TABLE_COMMENT,
                TABLE_ROWS,
                CREATE_TIME,
                UPDATE_TIME
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = :schema_name
            ORDER BY TABLE_NAME
            """
            
            with self.engine.connect() as connection:
                result = connection.execute(text(table_sql), {"schema_name": self.config['database']})
                tables = []
                
                for row in result:
                    tables.append({
                        'name': row[0],
                        'comment': row[1] or '',
                        'rows': row[2] or 0,
                        'created': row[3],
                        'updated': row[4]
                    })
                
                return tables
                
        except Exception as e:
            logger.error(f"获取表信息失败: {e}")
            return []
    
    def get_sample_data(self, table_name: str, limit: int = 5) -> pd.DataFrame:
        """
        获取表的示例数据
        
        Args:
            table_name: 表名
            limit: 限制行数
            
        Returns:
            示例数据DataFrame
        """
        try:
            sql = f"SELECT * FROM {table_name} LIMIT {limit}"
            return self.run_sql(sql)
        except Exception as e:
            logger.error(f"获取表{table_name}示例数据失败: {e}")
            return pd.DataFrame()
    
    def get_foreign_keys(self) -> List[Dict[str, str]]:
        """
        获取外键关系信息
        
        Returns:
            外键关系列表
        """
        try:
            fk_sql = """
            SELECT 
                TABLE_NAME,
                COLUMN_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = :schema_name 
            AND REFERENCED_TABLE_NAME IS NOT NULL
            ORDER BY TABLE_NAME, COLUMN_NAME
            """
            
            with self.engine.connect() as connection:
                result = connection.execute(text(fk_sql), {"schema_name": self.config['database']})
                foreign_keys = []
                
                for row in result:
                    foreign_keys.append({
                        'table': row[0],
                        'column': row[1],
                        'referenced_table': row[2],
                        'referenced_column': row[3]
                    })
                
                return foreign_keys
                
        except Exception as e:
            logger.error(f"获取外键信息失败: {e}")
            return []

class TrainingDataManager:
    """训练数据管理类"""
    
    def __init__(self, db: MySQL_DB):
        """
        初始化训练数据管理器
        
        Args:
            db: MySQL数据库连接实例
        """
        self.db = db
        self.training_data = []
        self.seed_config = self._load_seed_config()
    
    def _load_seed_config(self) -> Dict[str, Any]:
        """加载种子训练数据配置"""
        import json
        import os
        try:
            config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config', 'seed_training_data.json')
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"加载种子配置失败: {e}")
            return {"seed_questions": [], "templates": {}, "business_patterns": []}
    
    def generate_training_data_from_schema(self) -> List[Dict[str, str]]:
        """
        从数据库模式生成训练数据
        
        Returns:
            训练数据列表
        """
        training_data = []
        
        try:
            # 获取表信息
            tables = self.db.get_table_info()
            foreign_keys = self.db.get_foreign_keys()
            templates = self.seed_config.get('templates', {})
            
            # 为每个表生成基础查询
            for table in tables:
                table_name = table['name']
                
                # 使用模板生成基础查询
                basic_patterns = [
                    (templates.get('basic_select', '查询{table_name}表的所有数据').format(table_name=table_name), 
                     f"SELECT * FROM {table_name}"),
                    (templates.get('count_records', '统计{table_name}表的记录数').format(table_name=table_name), 
                     f"SELECT COUNT(*) FROM {table_name}"),
                    (templates.get('table_structure', '查看{table_name}表的结构').format(table_name=table_name), 
                     f"DESCRIBE {table_name}")
                ]
                
                for question, sql in basic_patterns:
                    training_data.append({
                        'question': question,
                        'sql': sql,
                        'ddl': '',
                        'documentation': f"{table_name}表的基础查询",
                        'category': 'basic_query',
                        'auto_generated': True
                    })
                
                # 生成JOIN查询（如果有外键关系）
                table_fks = [fk for fk in foreign_keys if fk['table'] == table_name]
                for fk in table_fks:
                    ref_table = fk['referenced_table']
                    join_question = templates.get('join_tables', '查询{table1}表和{table2}表的关联数据').format(
                        table1=table_name, table2=ref_table
                    )
                    join_sql = f"SELECT * FROM {table_name} t1 JOIN {ref_table} t2 ON t1.{fk['column']} = t2.{fk['referenced_column']}"
                    
                    training_data.append({
                        'question': join_question,
                        'sql': join_sql,
                        'ddl': '',
                        'documentation': f"{table_name}和{ref_table}表的关联查询",
                        'category': 'join_query',
                        'auto_generated': True
                    })
            
            # 生成聚合查询
            self._generate_aggregation_queries(tables, training_data, templates)
            
            # 生成业务模式查询
            self._generate_business_pattern_queries(tables, foreign_keys, training_data)
            
            logger.info(f"从数据库模式生成了{len(training_data)}条训练数据")
            return training_data
            
        except Exception as e:
            logger.error(f"生成训练数据失败: {e}")
            return []
    
    def _generate_aggregation_queries(self, tables: List[Dict], training_data: List[Dict], templates: Dict):
        """生成聚合查询训练数据"""
        for table in tables:
            table_name = table['name']
            
            # 获取表的列信息来生成更具体的查询
            try:
                sample_data = self.db.get_sample_data(table_name, 1)
                if not sample_data.empty:
                    # 为数值列生成聚合查询
                    numeric_columns = sample_data.select_dtypes(include=['number']).columns
                    for col in numeric_columns:
                        # SUM查询
                        sum_question = templates.get('aggregate_column', '统计{table_name}表中{column_name}列的{function}').format(
                            table_name=table_name, column_name=col, function='总和'
                        )
                        training_data.append({
                            'question': sum_question,
                            'sql': f"SELECT SUM({col}) FROM {table_name}",
                            'ddl': '',
                            'documentation': f"{table_name}表{col}列的聚合查询",
                            'category': 'aggregation',
                            'auto_generated': True
                        })
                        
                        # AVG查询
                        avg_question = templates.get('aggregate_column', '计算{table_name}表中{column_name}列的{function}').format(
                            table_name=table_name, column_name=col, function='平均值'
                        )
                        training_data.append({
                            'question': avg_question,
                            'sql': f"SELECT AVG({col}) FROM {table_name}",
                            'ddl': '',
                            'documentation': f"{table_name}表{col}列的平均值查询",
                            'category': 'aggregation',
                            'auto_generated': True
                        })
                    
                    # 为文本列生成分组查询
                    text_columns = sample_data.select_dtypes(include=['object']).columns
                    for col in text_columns:
                        group_question = templates.get('group_by_column', '按{table_name}表中{column_name}列分组统计').format(
                            table_name=table_name, column_name=col
                        )
                        training_data.append({
                            'question': group_question,
                            'sql': f"SELECT {col}, COUNT(*) FROM {table_name} GROUP BY {col}",
                            'ddl': '',
                            'documentation': f"{table_name}表{col}列的分组统计查询",
                            'category': 'group_by',
                            'auto_generated': True
                        })
            
            except Exception as e:
                logger.warning(f"为表{table_name}生成聚合查询时出错: {e}")
                continue
    
    def _generate_business_pattern_queries(self, tables: List[Dict], foreign_keys: List[Dict], training_data: List[Dict]):
        """根据业务模式生成训练数据"""
        business_patterns = self.seed_config.get('business_patterns', [])
        
        for pattern in business_patterns:
            pattern_type = pattern.get('pattern')
            template = pattern.get('template')
            
            if pattern_type == 'customer_orders':
                # 寻找客户和订单表
                customer_table = next((t for t in tables if 'customer' in t['name'].lower()), None)
                order_table = next((t for t in tables if 'order' in t['name'].lower() and 'item' not in t['name'].lower()), None)
                
                if customer_table and order_table:
                    training_data.append({
                        'question': '分析客户订单统计',
                        'sql': template.format(customer_fields='name, email'),
                        'ddl': '',
                        'documentation': '客户订单关系分析',
                        'category': 'business_analysis',
                        'auto_generated': True
                    })
            
            elif pattern_type == 'product_sales':
                # 寻找产品和订单项表
                product_table = next((t for t in tables if 'product' in t['name'].lower()), None)
                order_item_table = next((t for t in tables if 'order' in t['name'].lower() and 'item' in t['name'].lower()), None)
                
                if product_table and order_item_table:
                    training_data.append({
                        'question': '统计产品销售情况',
                        'sql': template.format(product_fields='name, price'),
                        'ddl': '',
                        'documentation': '产品销售统计分析',
                        'category': 'business_analysis',
                        'auto_generated': True
                    })
            
            elif pattern_type == 'time_series':
                # 为包含日期字段的表生成时间序列查询
                for table in tables:
                    try:
                        sample_data = self.db.get_sample_data(table['name'], 1)
                        if not sample_data.empty:
                            date_columns = sample_data.select_dtypes(include=['datetime64', 'object']).columns
                            date_columns = [col for col in date_columns if any(keyword in col.lower() for keyword in ['date', 'time', 'created', 'updated'])]
                            
                            for date_col in date_columns:
                                training_data.append({
                                    'question': f'分析{table["name"]}表的时间趋势',
                                    'sql': template.format(
                                        date_column=date_col,
                                        date_format='%Y-%m',
                                        table_name=table['name']
                                    ),
                                    'ddl': '',
                                    'documentation': f'{table["name"]}表的时间序列分析',
                                    'category': 'time_analysis',
                                    'auto_generated': True
                                })
                                break  # 只为第一个日期列生成
                    except Exception as e:
                        logger.warning(f"为表{table['name']}生成时间序列查询时出错: {e}")
                        continue
    
    def get_seed_training_data(self) -> List[Dict[str, str]]:
        """
        获取种子训练数据
        
        Returns:
            种子训练数据列表
        """
        return self.seed_config.get('seed_questions', [])
    
    def save_training_data(self, training_data: List[Dict[str, str]], file_path: str = "training_data.json"):
        """
        保存训练数据到文件
        
        Args:
            training_data: 训练数据列表
            file_path: 保存路径
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(training_data, f, ensure_ascii=False, indent=2)
            logger.info(f"训练数据已保存到: {file_path}")
        except Exception as e:
            logger.error(f"保存训练数据失败: {e}")
    
    def load_training_data(self, file_path: str = "training_data.json") -> List[Dict[str, str]]:
        """
        从文件加载训练数据
        
        Args:
            file_path: 文件路径
            
        Returns:
            训练数据列表
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                training_data = json.load(f)
            logger.info(f"从{file_path}加载了{len(training_data)}条训练数据")
            return training_data
        except Exception as e:
            logger.error(f"加载训练数据失败: {e}")
            return []

def test_database_manager():
    """测试数据库管理器功能"""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from config.config import vanna_config
    
    try:
        # 测试数据库连接
        print("测试数据库连接...")
        db = MySQL_DB(vanna_config)
        
        if db.test_connection():
            print("数据库连接成功！")
        else:
            print("数据库连接失败！")
            return
        
        # 测试获取模式信息
        print("\n测试获取数据库模式...")
        schema = db.get_schema()
        print(f"数据库模式信息长度: {len(schema)} 字符")
        print("模式信息预览:")
        print(schema[:500] + "..." if len(schema) > 500 else schema)
        
        # 测试获取表信息
        print("\n测试获取表信息...")
        tables = db.get_table_info()
        print(f"找到{len(tables)}个表:")
        for table in tables:
            print(f"  - {table['name']}: {table['comment']} ({table['rows']}行)")
        
        # 测试获取示例数据
        if tables:
            print(f"\n测试获取表{tables[0]['name']}的示例数据...")
            sample_data = db.get_sample_data(tables[0]['name'], 3)
            print(f"示例数据:\n{sample_data}")
        
        # 测试训练数据生成
        print("\n测试生成训练数据...")
        manager = TrainingDataManager(db)
        training_data = manager.generate_training_data_from_schema()
        print(f"生成了{len(training_data)}条训练数据")
        
        if training_data:
            print("训练数据示例:")
            for i, data in enumerate(training_data[:3]):
                print(f"  {i+1}. 问题: {data['question']}")
                print(f"     SQL: {data['sql']}")
                print()
        
        print("数据库管理器测试完成！")
        
    except Exception as e:
        print(f"测试失败: {e}")

if __name__ == "__main__":
    test_database_manager()
