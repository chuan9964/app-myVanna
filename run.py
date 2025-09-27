#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna AI 快速启动脚本
"""

import sys
import os
import argparse
import time

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def print_banner():
    """打印横幅"""
    print("=" * 60)
    print("🚀 Vanna AI 应用管理工具")
    print("=" * 60)

def check_system():
    """系统检查"""
    print_banner()
    print("🔍 执行系统检查...")
    print()
    
    try:
        from scripts.start_vanna import check_dependencies, check_database_connection, check_zhipu_api
        
        # 检查依赖
        print("1️⃣ 检查依赖包...")
        dep_result = check_dependencies()
        print("   ✓ 依赖包检查完成" if dep_result else "   ✗ 依赖包检查失败")
        
        # 检查数据库
        print("\n2️⃣ 检查数据库连接...")
        db_result = check_database_connection()
        print("   ✓ 数据库连接正常" if db_result else "   ✗ 数据库连接失败")
        
        # 检查AI API
        print("\n3️⃣ 检查智谱AI API...")
        try:
            # 添加超时机制
            import signal
            def timeout_handler(signum, frame):
                raise TimeoutError("API检查超时")
            
            # 在Windows上使用threading.Timer作为替代
            import threading
            api_result = [False]  # 使用列表来在内部函数中修改值
            exception_info = [None]
            
            def api_check():
                try:
                    result = check_zhipu_api()
                    api_result[0] = result
                except Exception as e:
                    exception_info[0] = e
            
            # 启动检查线程
            thread = threading.Thread(target=api_check)
            thread.daemon = True
            thread.start()
            thread.join(timeout=30)  # 30秒超时
            
            if thread.is_alive():
                print("   ⏰ API检查超时（30秒），跳过此项检查")
                api_result[0] = False
            elif exception_info[0]:
                print(f"   ✗ API检查失败: {exception_info[0]}")
                api_result[0] = False
            else:
                print("   ✓ 智谱AI API连接正常" if api_result[0] else "   ✗ 智谱AI API连接失败")
                
        except Exception as e:
            print(f"   ✗ API检查过程出错: {e}")
            api_result = [False]
        
        # 总结
        print("\n" + "="*60)
        if all([dep_result, db_result, api_result[0]]):
            print("🎉 所有检查通过，系统就绪！")
        else:
            print("⚠️ 部分检查失败，请解决问题后重试")
            print("\n建议:")
            if not dep_result:
                print("  - 运行 'pip install -r requirements.txt' 安装依赖")
            if not db_result:
                print("  - 检查MySQL服务是否运行")
                print("  - 验证config/config.py中的数据库配置")
            if not api_result[0]:
                print("  - 验证config/config.py中的智谱AI API密钥")
                print("  - 检查网络连接")
        print("="*60)
        
    except Exception as e:
        print(f"❌ 系统检查失败: {e}")

def train_model():
    """训练模型"""
    print_banner()
    print("🎓 开始训练模型...")
    print()
    
    try:
        from scripts.train_vanna import VannaTrainer
        from config.config import vanna_config
        
        trainer = VannaTrainer(vanna_config)
        print("📚 正在执行完整训练流程...")
        success = trainer.full_training_pipeline()
        
        print("\n" + "="*60)
        if success:
            print("🎉 模型训练完成！")
            print("现在可以启动应用或Web界面使用系统")
        else:
            print("❌ 模型训练失败！")
            print("请检查日志获取详细错误信息")
        print("="*60)
        
    except Exception as e:
        print(f"❌ 训练过程失败: {e}")

def start_main_app():
    """启动主应用"""
    print_banner()
    print("🚀 启动交互式主应用...")
    print()
    
    try:
        from main import main as main_app
        main_app()
    except KeyboardInterrupt:
        print("\n👋 应用已退出")
    except Exception as e:
        print(f"❌ 启动主应用失败: {e}")

def start_web_app():
    """启动Web应用"""
    print_banner()
    print("🌐 启动Web应用...")
    print()
    
    try:
        web_path = os.path.join(project_root, 'web', 'vanna-flask')
        if not os.path.exists(web_path):
            print(f"❌ Web应用目录不存在: {web_path}")
            return
        
        print(f"📂 切换到目录: {web_path}")
        os.chdir(web_path)
        
        print("🚀 启动Flask应用...")
        print("🌍 Web界面将在 http://localhost:5000 启动")
        print("📝 按 Ctrl+C 停止服务")
        print("-" * 40)
        
        os.system(f'{sys.executable} app.py')
        
    except KeyboardInterrupt:
        print("\n👋 Web应用已停止")
    except Exception as e:
        print(f"❌ 启动Web应用失败: {e}")

def run_tests():
    """运行测试"""
    print_banner()
    print("🧪 运行系统测试...")
    print()
    
    try:
        from tests.test_vanna_system import main as test_main
        test_main()
        print("\n" + "="*60)
        print("✅ 测试执行完成")
        print("="*60)
    except Exception as e:
        print(f"❌ 运行测试失败: {e}")

def run_example():
    """运行示例"""
    print_banner()
    print("📝 运行使用示例...")
    print()
    
    try:
        from examples.example_usage import main as example_main
        example_main()
        print("\n" + "="*60)
        print("✅ 示例执行完成")
        print("="*60)
    except Exception as e:
        print(f"❌ 运行示例失败: {e}")

def show_help():
    """显示帮助信息"""
    print_banner()
    print("📖 使用帮助")
    print()
    print("可用命令:")
    print("  check     - 系统检查（检查依赖、数据库、API）")
    print("  train     - 训练模型（生成训练数据并训练）")
    print("  start     - 启动交互式主应用")
    print("  web       - 启动Web应用")
    print("  test      - 运行系统测试")
    print("  example   - 运行使用示例")
    print("  help      - 显示此帮助信息")
    print()
    print("示例:")
    print("  python run.py check     # 检查系统状态")
    print("  python run.py train     # 训练模型")
    print("  python run.py start     # 启动交互式应用")
    print("  python run.py web       # 启动Web界面")
    print()
    print("="*60)

def main():
    parser = argparse.ArgumentParser(description='Vanna AI 应用管理工具')
    parser.add_argument('command', nargs='?', choices=[
        'check', 'train', 'start', 'test', 'web', 'example', 'help'
    ], default='help', help='要执行的命令')
    
    args = parser.parse_args()
    
    if args.command == 'check':
        check_system()
    elif args.command == 'train':
        train_model()
    elif args.command == 'start':
        start_main_app()
    elif args.command == 'web':
        start_web_app()
    elif args.command == 'test':
        run_tests()
    elif args.command == 'example':
        run_example()
    elif args.command == 'help':
        show_help()

if __name__ == "__main__":
    main()