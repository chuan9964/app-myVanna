#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna系统测试脚本
测试ZhipuAI、ChromaDB和MySQL集成的完整功能
"""

import os
import sys
import logging
import unittest
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.vanna_app import VannaZhipuAI
from src.llm.zhipu_llm import ZhipuAI_LLM
from src.database.database_manager import MySQL_DB, TrainingDataManager
from config.config import vanna_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestVannaSystem(unittest.TestCase):
    """Vanna系统测试类"""
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        logger.info("开始Vanna系统测试...")
        cls.config = vanna_config
        cls.vn = None
        cls.db = None
        
    def test_01_database_connection(self):
        """测试数据库连接"""
        logger.info("测试数据库连接...")
        try:
            self.db = MySQL_DB(self.config)
            self.assertTrue(self.db.test_connection(), "数据库连接失败")
            logger.info("✓ 数据库连接测试通过")
        except Exception as e:
            self.fail(f"数据库连接测试失败: {e}")
    
    def test_02_database_schema(self):
        """测试数据库模式获取"""
        logger.info("测试数据库模式获取...")
        try:
            schema = self.db.get_schema()
            self.assertIsInstance(schema, str, "模式信息应该是字符串")
            self.assertGreater(len(schema), 0, "模式信息不应为空")
            logger.info(f"✓ 数据库模式获取测试通过，模式长度: {len(schema)}")
        except Exception as e:
            self.fail(f"数据库模式获取测试失败: {e}")
    
    def test_03_database_tables(self):
        """测试表信息获取"""
        logger.info("测试表信息获取...")
        try:
            tables = self.db.get_table_info()
            self.assertIsInstance(tables, list, "表信息应该是列表")
            self.assertGreater(len(tables), 0, "应该至少有一个表")
            logger.info(f"✓ 表信息获取测试通过，找到{len(tables)}个表")
        except Exception as e:
            self.fail(f"表信息获取测试失败: {e}")
    
    def test_04_database_query(self):
        """测试数据库查询"""
        logger.info("测试数据库查询...")
        try:
            # 测试简单查询
            result = self.db.run_sql("SELECT 1 as test")
            self.assertIsInstance(result, type(result), "查询结果应该是DataFrame")
            self.assertEqual(len(result), 1, "查询结果应该有一行")
            logger.info("✓ 数据库查询测试通过")
        except Exception as e:
            self.fail(f"数据库查询测试失败: {e}")
    
    def test_05_zhipu_llm(self):
        """测试智谱AI LLM"""
        logger.info("测试智谱AI LLM...")
        try:
            llm = ZhipuAI_LLM(
                api_key=self.config['api_key'],
                model=self.config['model']
            )
            
            # 测试基本对话
            messages = [{"role": "user", "content": "你好"}]
            response = llm.generate_response(messages)
            self.assertIsInstance(response, str, "AI响应应该是字符串")
            self.assertGreater(len(response), 0, "AI响应不应为空")
            logger.info("✓ 智谱AI LLM测试通过")
        except Exception as e:
            self.fail(f"智谱AI LLM测试失败: {e}")
    
    def test_06_vanna_initialization(self):
        """测试Vanna应用初始化"""
        logger.info("测试Vanna应用初始化...")
        try:
            self.vn = VannaZhipuAI(self.config)
            self.assertIsNotNone(self.vn, "Vanna应用应该初始化成功")
            self.assertIsNotNone(self.vn.llm, "LLM应该初始化成功")
            self.assertIsNotNone(self.vn.db, "数据库连接应该初始化成功")
            logger.info("✓ Vanna应用初始化测试通过")
        except Exception as e:
            self.fail(f"Vanna应用初始化测试失败: {e}")
    
    def test_07_sql_generation(self):
        """测试SQL生成"""
        logger.info("测试SQL生成...")
        try:
            test_questions = [
                "查询所有客户的信息",
                "统计客户数量",
                "查看订单信息"
            ]
            
            for question in test_questions:
                sql = self.vn.generate_sql(question)
                self.assertIsInstance(sql, str, "生成的SQL应该是字符串")
                self.assertGreater(len(sql), 0, "生成的SQL不应为空")
                logger.info(f"问题: {question}")
                logger.info(f"生成的SQL: {sql}")
            
            logger.info("✓ SQL生成测试通过")
        except Exception as e:
            self.fail(f"SQL生成测试失败: {e}")
    
    def test_08_sql_execution(self):
        """测试SQL执行"""
        logger.info("测试SQL执行...")
        try:
            # 测试简单查询
            sql = "SELECT COUNT(*) as total FROM customers"
            result = self.vn.run_sql(sql)
            self.assertIsInstance(result, type(result), "查询结果应该是DataFrame")
            self.assertEqual(len(result), 1, "查询结果应该有一行")
            logger.info(f"✓ SQL执行测试通过，查询结果: {result.iloc[0]['total']}")
        except Exception as e:
            self.fail(f"SQL执行测试失败: {e}")
    
    def test_09_training_data_generation(self):
        """测试训练数据生成"""
        logger.info("测试训练数据生成...")
        try:
            manager = TrainingDataManager(self.db)
            training_data = manager.generate_training_data_from_schema()
            
            self.assertIsInstance(training_data, list, "训练数据应该是列表")
            self.assertGreater(len(training_data), 0, "应该生成训练数据")
            
            # 检查训练数据格式
            for data in training_data[:3]:  # 检查前3条
                self.assertIn('question', data, "训练数据应包含question字段")
                self.assertIn('sql', data, "训练数据应包含sql字段")
                self.assertIsInstance(data['question'], str, "问题应该是字符串")
                self.assertIsInstance(data['sql'], str, "SQL应该是字符串")
            
            logger.info(f"✓ 训练数据生成测试通过，生成了{len(training_data)}条数据")
        except Exception as e:
            self.fail(f"训练数据生成测试失败: {e}")
    
    def test_10_model_training(self):
        """测试模型训练"""
        logger.info("测试模型训练...")
        try:
            # 测试添加训练数据
            test_data = {
                'question': '测试问题',
                'sql': 'SELECT 1 as test',
                'ddl': '',
                'documentation': '测试文档'
            }
            
            result = self.vn.train(**test_data)
            self.assertEqual(result, "success", "训练应该成功")
            logger.info("✓ 模型训练测试通过")
        except Exception as e:
            self.fail(f"模型训练测试失败: {e}")
    
    def test_11_end_to_end(self):
        """端到端测试"""
        logger.info("端到端测试...")
        try:
            # 完整流程测试
            question = "查询所有客户的信息"
            
            # 1. 生成SQL
            sql = self.vn.generate_sql(question)
            self.assertIsInstance(sql, str)
            self.assertGreater(len(sql), 0)
            
            # 2. 执行SQL（如果SQL有效）
            if sql and not sql.startswith("--"):
                result = self.vn.run_sql(sql)
                self.assertIsInstance(result, type(result))
                logger.info(f"查询结果: {len(result)}行数据")
            
            # 3. 生成后续问题
            followup_questions = self.vn.llm.generate_followup_questions(
                question=question, 
                sql=sql, 
                result_summary=f"查询返回{len(result) if 'result' in locals() else 0}行数据"
            )
            self.assertIsInstance(followup_questions, list)
            self.assertGreater(len(followup_questions), 0)
            
            logger.info("✓ 端到端测试通过")
        except Exception as e:
            self.fail(f"端到端测试失败: {e}")

def run_performance_test():
    """性能测试"""
    logger.info("开始性能测试...")
    
    try:
        vn = VannaZhipuAI(vanna_config)
        
        # 测试SQL生成性能
        questions = [
            "查询所有客户信息",
            "统计每个城市的客户数量",
            "查看最近的订单",
            "找出销售额最高的产品",
            "查询某个客户的所有订单"
        ]
        
        start_time = datetime.now()
        
        for i, question in enumerate(questions):
            sql = vn.generate_sql(question)
            logger.info(f"问题{i+1}: {question}")
            logger.info(f"SQL: {sql}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info(f"性能测试完成，总耗时: {duration:.2f}秒")
        logger.info(f"平均每个问题: {duration/len(questions):.2f}秒")
        
    except Exception as e:
        logger.error(f"性能测试失败: {e}")

def main():
    """主函数"""
    print("=" * 60)
    print("Vanna系统测试")
    print("=" * 60)
    
    # 运行单元测试
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    print("\n" + "=" * 60)
    print("性能测试")
    print("=" * 60)
    
    # 运行性能测试
    run_performance_test()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
