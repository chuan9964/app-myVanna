#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna AI 主入口文件
提供交互式命令行界面
"""

import sys
import os
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.vanna_app import VannaZhipuAI
from config.config import vanna_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def print_banner():
    """打印欢迎横幅"""
    print("=" * 60)
    print("🤖 Vanna AI - 智能SQL生成系统")
    print("=" * 60)
    print("支持自然语言查询数据库")
    print("输入 'help' 查看帮助，输入 'quit' 退出")
    print("=" * 60)

def print_help():
    """打印帮助信息"""
    print("\n📖 可用命令:")
    print("  help          - 显示帮助信息")
    print("  examples      - 显示示例问题")
    print("  schema        - 显示数据库结构")
    print("  train         - 添加训练数据")
    print("  history       - 显示查询历史")
    print("  clear         - 清屏")
    print("  quit/exit     - 退出程序")
    print("\n💡 直接输入自然语言问题进行查询，例如:")
    print("  > 查询所有客户信息")
    print("  > 统计每个城市的客户数量")
    print("  > 找出销售额最高的产品")

def show_examples(vn):
    """显示示例问题"""
    print("\n📝 示例问题:")
    try:
        examples = vn.llm.generate_questions(vn.get_schema())
        for i, question in enumerate(examples[:5], 1):
            print(f"  {i}. {question}")
    except Exception as e:
        print("  1. 查询所有客户信息")
        print("  2. 统计每个城市的客户数量")
        print("  3. 查看最近的订单")
        print("  4. 找出销售额最高的产品")
        print("  5. 查询某个客户的所有订单")

def show_schema(vn):
    """显示数据库结构"""
    print("\n🗄️ 数据库结构:")
    try:
        schema = vn.get_schema()
        print(schema)
    except Exception as e:
        print(f"获取数据库结构失败: {e}")

def add_training_data(vn):
    """添加训练数据"""
    print("\n📚 添加训练数据:")
    print("请输入问题和对应的SQL（输入空行结束）")
    
    question = input("问题: ").strip()
    if not question:
        print("已取消")
        return
    
    sql = input("SQL: ").strip()
    if not sql:
        print("已取消")
        return
    
    try:
        result = vn.train(question=question, sql=sql)
        if result == "success":
            print("✓ 训练数据添加成功")
        else:
            print(f"✗ 训练数据添加失败: {result}")
    except Exception as e:
        print(f"✗ 添加训练数据时出错: {e}")

def interactive_mode():
    """交互式模式"""
    try:
        # 初始化Vanna应用
        print("🚀 正在初始化Vanna AI...")
        vn = VannaZhipuAI(vanna_config)
        
        # 快速测试
        try:
            test_result = vn.run_sql("SELECT 1 as test")
            print("✓ 系统初始化成功")
        except Exception as e:
            print(f"⚠️ 系统初始化警告: {e}")
        
        print_banner()
        
        query_history = []
        
        while True:
            try:
                user_input = input("\n💬 您的问题: ").strip()
                
                if not user_input:
                    continue
                
                # 处理命令
                if user_input.lower() in ['quit', 'exit', '退出']:
                    print("👋 感谢使用Vanna AI，再见！")
                    break
                elif user_input.lower() == 'help':
                    print_help()
                elif user_input.lower() == 'examples':
                    show_examples(vn)
                elif user_input.lower() == 'schema':
                    show_schema(vn)
                elif user_input.lower() == 'train':
                    add_training_data(vn)
                elif user_input.lower() == 'history':
                    print("\n📋 查询历史:")
                    for i, query in enumerate(query_history[-10:], 1):
                        print(f"  {i}. {query}")
                elif user_input.lower() == 'clear':
                    os.system('cls' if os.name == 'nt' else 'clear')
                    print_banner()
                else:
                    # 处理自然语言查询
                    print(f"\n🤔 正在分析问题: {user_input}")
                    
                    # 生成SQL
                    print("🔄 正在生成SQL...")
                    sql = vn.generate_sql(user_input)
                    print(f"📝 生成的SQL:\n{sql}")
                    
                    # 执行SQL
                    if sql and not sql.startswith("--"):
                        print("⚡ 正在执行查询...")
                        try:
                            result = vn.run_sql(sql)
                            print(f"\n📊 查询结果 ({len(result)}行):")
                            if not result.empty:
                                # 限制显示行数
                                display_rows = min(20, len(result))
                                print(result.head(display_rows).to_string(index=False))
                                if len(result) > display_rows:
                                    print(f"... 还有 {len(result) - display_rows} 行数据")
                            else:
                                print("查询结果为空")
                            
                            # 添加到历史记录
                            query_history.append(user_input)
                            
                        except Exception as e:
                            print(f"❌ SQL执行失败: {e}")
                    else:
                        print("⚠️ 生成的SQL无效或包含错误")
                
            except KeyboardInterrupt:
                print("\n\n👋 感谢使用Vanna AI，再见！")
                break
            except Exception as e:
                print(f"❌ 处理请求时出错: {e}")
                
    except Exception as e:
        print(f"💥 系统初始化失败: {e}")
        print("请检查配置和依赖是否正确")

def main():
    """主函数"""
    interactive_mode()

if __name__ == "__main__":
    main()