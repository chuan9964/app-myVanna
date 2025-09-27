#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna使用示例
展示如何使用Vanna系统进行智能SQL生成
"""

import os
import sys
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.vanna_app import VannaZhipuAI
from config.config import vanna_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """主函数 - 展示Vanna的基本用法"""
    
    print("=" * 60)
    print("Vanna智能SQL生成系统 - 使用示例")
    print("=" * 60)
    
    try:
        # 1. 初始化Vanna应用
        print("\n1. 初始化Vanna应用...")
        vn = VannaZhipuAI(vanna_config)
        print("✓ Vanna应用初始化成功")
        
        # 2. 测试数据库连接
        print("\n2. 测试数据库连接...")
        test_result = vn.run_sql("SELECT 1 as test")
        print(f"✓ 数据库连接正常，测试查询结果: {test_result.iloc[0]['test']}")
        
        # 3. 展示SQL生成功能
        print("\n3. SQL生成功能演示...")
        
        example_questions = [
            "查询所有客户的信息",
            "统计每个城市的客户数量",
            "查看最近的订单信息",
            "找出销售额最高的产品",
            "查询某个客户的所有订单"
        ]
        
        for i, question in enumerate(example_questions, 1):
            print(f"\n问题 {i}: {question}")
            
            # 生成SQL
            sql = vn.generate_sql(question)
            print(f"生成的SQL: {sql}")
            
            # 如果SQL有效，尝试执行
            if sql and not sql.startswith("--"):
                try:
                    result = vn.run_sql(sql)
                    print(f"查询结果: {len(result)}行数据")
                    if not result.empty:
                        print("结果预览:")
                        print(result.head(3).to_string())
                except Exception as e:
                    print(f"SQL执行失败: {e}")
            
            print("-" * 40)
        
        # 4. 展示训练功能
        print("\n4. 训练功能演示...")
        
        # 添加自定义训练数据
        custom_training = {
            'question': '查询北京的客户信息',
            'sql': 'SELECT * FROM customers WHERE city = "北京"',
            'ddl': '',
            'documentation': '查询特定城市的客户信息'
        }
        
        result = vn.train(**custom_training)
        print(f"✓ 自定义训练数据添加结果: {result}")
        
        # 5. 展示问题生成功能
        print("\n5. 问题生成功能演示...")
        
        questions = vn.llm.generate_questions(vn.db.get_schema())
        print("系统生成的示例问题:")
        for i, q in enumerate(questions[:5], 1):
            print(f"  {i}. {q}")
        
        # 6. 展示后续问题生成
        print("\n6. 后续问题生成演示...")
        
        original_question = "查询所有客户信息"
        original_sql = "SELECT * FROM customers"
        
        followup_questions = vn.llm.generate_followup_questions(
            question=original_question,
            sql=original_sql,
            result_summary="查询返回了10行客户数据"
        )
        
        print("基于查询结果的后续问题:")
        for i, q in enumerate(followup_questions[:3], 1):
            print(f"  {i}. {q}")
        
        print("\n" + "=" * 60)
        print("示例演示完成！")
        print("=" * 60)
        
        # 7. 交互式查询
        print("\n7. 交互式查询模式...")
        print("输入您的问题（输入'quit'退出）:")
        
        while True:
            try:
                user_question = input("\n您的问题: ").strip()
                
                if user_question.lower() in ['quit', 'exit', '退出']:
                    print("感谢使用Vanna系统！")
                    break
                
                if not user_question:
                    continue
                
                # 生成SQL
                sql = vn.generate_sql(user_question)
                print(f"\n生成的SQL: {sql}")
                
                # 执行SQL
                if sql and not sql.startswith("--"):
                    try:
                        result = vn.run_sql(sql)
                        print(f"\n查询结果 ({len(result)}行):")
                        if not result.empty:
                            print(result.head(10).to_string())
                        else:
                            print("查询结果为空")
                    except Exception as e:
                        print(f"\nSQL执行失败: {e}")
                else:
                    print("\n无法生成有效的SQL查询")
                
            except KeyboardInterrupt:
                print("\n\n感谢使用Vanna系统！")
                break
            except Exception as e:
                print(f"\n处理问题时出错: {e}")
        
    except Exception as e:
        logger.error(f"示例运行失败: {e}")
        print(f"\n示例运行失败: {e}")
        print("请检查配置和依赖是否正确安装")

if __name__ == "__main__":
    main()
