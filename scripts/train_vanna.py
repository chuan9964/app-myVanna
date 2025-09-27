#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna训练脚本
用于导入数据库结构、生成训练数据并训练模型
"""

import os
import sys
import logging
import json
from datetime import datetime
from typing import List, Dict, Any

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.vanna_app import VannaZhipuAI
from src.database.database_manager import MySQL_DB, TrainingDataManager
from config.config import vanna_config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vanna_training.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VannaTrainer:
    """Vanna训练器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化训练器
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.vn = None
        self.db = None
        self.training_manager = None
        
    def initialize(self):
        """初始化组件"""
        try:
            logger.info("初始化Vanna训练器...")
            
            # 初始化数据库连接
            self.db = MySQL_DB(self.config)
            if not self.db.test_connection():
                raise Exception("数据库连接失败")
            
            # 初始化训练数据管理器
            self.training_manager = TrainingDataManager(self.db)
            
            # 初始化Vanna应用
            self.vn = VannaZhipuAI(self.config)
            
            logger.info("Vanna训练器初始化完成")
            
        except Exception as e:
            logger.error(f"初始化失败: {e}")
            raise e
    
    def import_database_schema(self) -> str:
        """
        导入数据库模式
        
        Returns:
            数据库模式字符串
        """
        try:
            logger.info("导入数据库模式...")
            schema = self.db.get_schema()
            
            if schema:
                # 保存模式到文件
                schema_file = "database_schema.sql"
                with open(schema_file, 'w', encoding='utf-8') as f:
                    f.write(schema)
                logger.info(f"数据库模式已保存到: {schema_file}")
                
                # 训练DDL
                self.vn.train(ddl=schema)
                logger.info("数据库模式已导入到Vanna")
                
                return schema
            else:
                logger.warning("未获取到数据库模式信息")
                return ""
                
        except Exception as e:
            logger.error(f"导入数据库模式失败: {e}")
            return ""
    
    def generate_training_data(self) -> List[Dict[str, str]]:
        """
        生成训练数据
        
        Returns:
            训练数据列表
        """
        try:
            logger.info("生成训练数据...")
            training_data = self.training_manager.generate_training_data_from_schema()
            
            if training_data:
                # 保存训练数据到文件
                training_file = f"training_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                self.training_manager.save_training_data(training_data, training_file)
                logger.info(f"生成了{len(training_data)}条训练数据，已保存到: {training_file}")
                
                return training_data
            else:
                logger.warning("未生成训练数据")
                return []
                
        except Exception as e:
            logger.error(f"生成训练数据失败: {e}")
            return []
    
    def train_model(self, training_data: List[Dict[str, str]]):
        """
        训练模型
        
        Args:
            training_data: 训练数据列表
        """
        try:
            logger.info(f"开始训练模型，共{len(training_data)}条数据...")
            
            success_count = 0
            error_count = 0
            
            for i, data in enumerate(training_data):
                try:
                    result = self.vn.train(
                        question=data.get('question'),
                        sql=data.get('sql'),
                        ddl=data.get('ddl'),
                        documentation=data.get('documentation')
                    )
                    
                    if result == "success":
                        success_count += 1
                    else:
                        error_count += 1
                        logger.warning(f"训练数据{i+1}失败: {result}")
                    
                    if (i + 1) % 10 == 0:
                        logger.info(f"已处理{i+1}/{len(training_data)}条训练数据")
                        
                except Exception as e:
                    error_count += 1
                    logger.error(f"训练数据{i+1}时出错: {e}")
            
            logger.info(f"训练完成！成功: {success_count}, 失败: {error_count}")
            
        except Exception as e:
            logger.error(f"训练模型失败: {e}")
            raise e
    
    def add_custom_training_data(self, custom_data: List[Dict[str, str]]):
        """
        添加自定义训练数据
        
        Args:
            custom_data: 自定义训练数据列表
        """
        try:
            logger.info(f"添加{len(custom_data)}条自定义训练数据...")
            
            for i, data in enumerate(custom_data):
                try:
                    result = self.vn.train(
                        question=data.get('question'),
                        sql=data.get('sql'),
                        ddl=data.get('ddl'),
                        documentation=data.get('documentation')
                    )
                    
                    if result == "success":
                        logger.info(f"自定义训练数据{i+1}添加成功")
                    else:
                        logger.warning(f"自定义训练数据{i+1}添加失败: {result}")
                        
                except Exception as e:
                    logger.error(f"添加自定义训练数据{i+1}时出错: {e}")
            
            logger.info("自定义训练数据添加完成")
            
        except Exception as e:
            logger.error(f"添加自定义训练数据失败: {e}")
            raise e
    
    def test_model(self, test_questions: List[str] = None):
        """
        测试模型
        
        Args:
            test_questions: 测试问题列表
        """
        try:
            if test_questions is None:
                test_questions = [
                    "查询所有客户的信息",
                    "统计每个城市的客户数量",
                    "查看最近的订单信息",
                    "找出销售额最高的产品",
                    "查询某个客户的所有订单"
                ]
            
            logger.info(f"开始测试模型，共{len(test_questions)}个问题...")
            
            for i, question in enumerate(test_questions):
                try:
                    logger.info(f"\n测试问题{i+1}: {question}")
                    
                    # 生成SQL
                    sql = self.vn.generate_sql(question)
                    logger.info(f"生成的SQL: {sql}")
                    
                    # 执行SQL（如果SQL有效）
                    if sql and not sql.startswith("--"):
                        try:
                            result = self.vn.run_sql(sql)
                            logger.info(f"查询结果: {len(result)}行数据")
                            if not result.empty:
                                logger.info(f"结果预览:\n{result.head(3)}")
                        except Exception as e:
                            logger.warning(f"SQL执行失败: {e}")
                    
                except Exception as e:
                    logger.error(f"测试问题{i+1}时出错: {e}")
            
            logger.info("模型测试完成")
            
        except Exception as e:
            logger.error(f"测试模型失败: {e}")
            raise e
    
    def full_training_pipeline(self):
        """完整的训练流程"""
        try:
            logger.info("开始完整训练流程...")
            
            # 1. 初始化
            self.initialize()
            
            # 2. 导入数据库模式
            schema = self.import_database_schema()
            if not schema:
                logger.error("无法获取数据库模式，训练终止")
                return False
            
            # 3. 生成训练数据
            training_data = self.generate_training_data()
            if not training_data:
                logger.error("无法生成训练数据，训练终止")
                return False
            
            # 4. 获取种子训练数据
            seed_data = self.get_custom_training_data()
            logger.info(f"加载了{len(seed_data)}条种子训练数据")
            
            # 5. 合并所有训练数据
            all_training_data = training_data + seed_data
            logger.info(f"总计{len(all_training_data)}条训练数据（自动生成: {len(training_data)}, 种子数据: {len(seed_data)}）")
            
            # 6. 训练模型
            self.train_model(all_training_data)
            
            # 7. 测试模型
            self.test_model()
            
            logger.info("完整训练流程成功完成！")
            logger.info(f"训练数据统计:")
            logger.info(f"  - 自动生成数据: {len(training_data)}条")
            logger.info(f"  - 种子数据: {len(seed_data)}条")
            logger.info(f"  - 总训练数据: {len(all_training_data)}条")
            return True
            
        except Exception as e:
            logger.error(f"完整训练流程失败: {e}")
            return False
    
    def get_custom_training_data(self) -> List[Dict[str, str]]:
        """
        获取自定义训练数据（从配置文件加载）
        
        Returns:
            自定义训练数据列表
        """
        return self.training_manager.get_seed_training_data()

def main():
    """主函数"""
    try:
        logger.info("=" * 50)
        logger.info("Vanna训练脚本启动")
        logger.info("=" * 50)
        
        # 创建训练器
        trainer = VannaTrainer(vanna_config)
        
        # 执行完整训练流程
        success = trainer.full_training_pipeline()
        
        if success:
            logger.info("训练成功完成！")
            print("\n" + "=" * 50)
            print("训练成功完成！")
            print("您现在可以启动Flask应用来使用Vanna了。")
            print("运行命令: python vanna-flask/app.py")
            print("=" * 50)
        else:
            logger.error("训练失败！")
            print("\n" + "=" * 50)
            print("训练失败！请检查日志文件获取详细信息。")
            print("=" * 50)
        
    except Exception as e:
        logger.error(f"训练脚本执行失败: {e}")
        print(f"\n训练脚本执行失败: {e}")

if __name__ == "__main__":
    main()
