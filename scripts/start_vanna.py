#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vanna应用启动脚本
提供简单的命令行界面来启动和管理Vanna应用
"""

import os
import sys
import argparse
import subprocess
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """检查依赖包是否安装"""
    logger.info("检查依赖包...")
    
    required_packages = [
        'flask', 'vanna', 'zai', 'pymysql', 'sqlalchemy', 
        'pandas', 'chromadb', 'plotly', 'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"缺少以下依赖包: {', '.join(missing_packages)}")
        logger.info("请运行: pip install -r requirements.txt")
        return False
    
    logger.info("✓ 所有依赖包已安装")
    return True

def check_database_connection():
    """检查数据库连接"""
    logger.info("检查数据库连接...")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from src.database.database_manager import MySQL_DB
        from config.config import vanna_config
        
        db = MySQL_DB(vanna_config)
        if db.test_connection():
            logger.info("✓ 数据库连接正常")
            return True
        else:
            logger.error("✗ 数据库连接失败")
            return False
    except Exception as e:
        logger.error(f"✗ 数据库连接检查失败: {e}")
        return False

def check_zhipu_api():
    """检查智谱AI API"""
    logger.info("检查智谱AI API...")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from src.llm.zhipu_llm import ZhipuAI_LLM
        from config.config import vanna_config
        
        llm = ZhipuAI_LLM(
            api_key=vanna_config['api_key'],
            model=vanna_config['model']
        )
        
        # 测试API调用
        messages = [{"role": "user", "content": "测试"}]
        response = llm.generate_response(messages)
        
        if response:
            logger.info("✓ 智谱AI API连接正常")
            return True
        else:
            logger.error("✗ 智谱AI API响应异常")
            return False
    except Exception as e:
        logger.error(f"✗ 智谱AI API检查失败: {e}")
        return False

def train_model():
    """训练模型"""
    logger.info("开始训练模型...")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from scripts.train_vanna import VannaTrainer
        from config.config import vanna_config
        
        trainer = VannaTrainer(vanna_config)
        success = trainer.full_training_pipeline()
        
        if success:
            logger.info("✓ 模型训练完成")
            return True
        else:
            logger.error("✗ 模型训练失败")
            return False
    except Exception as e:
        logger.error(f"✗ 模型训练失败: {e}")
        return False

def start_flask_app():
    """启动Flask应用"""
    logger.info("启动Flask应用...")
    
    try:
        # 切换到vanna-flask目录
        flask_dir = os.path.join(os.path.dirname(__file__), 'vanna-flask')
        os.chdir(flask_dir)
        
        # 启动Flask应用
        subprocess.run([sys.executable, 'app.py'])
        
    except KeyboardInterrupt:
        logger.info("Flask应用已停止")
    except Exception as e:
        logger.error(f"启动Flask应用失败: {e}")

def run_tests():
    """运行测试"""
    logger.info("运行系统测试...")
    
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from tests.test_vanna_system import main as test_main
        test_main()
    except Exception as e:
        logger.error(f"运行测试失败: {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Vanna应用管理工具')
    parser.add_argument('command', choices=[
        'check', 'train', 'start', 'test', 'all'
    ], help='要执行的命令')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Vanna应用管理工具")
    print("=" * 60)
    
    if args.command == 'check':
        print("执行系统检查...")
        checks = [
            check_dependencies,
            check_database_connection,
            check_zhipu_api
        ]
        
        all_passed = True
        for check in checks:
            if not check():
                all_passed = False
        
        if all_passed:
            print("\n✓ 所有检查通过，系统就绪！")
        else:
            print("\n✗ 部分检查失败，请解决问题后重试")
    
    elif args.command == 'train':
        print("开始训练模型...")
        if train_model():
            print("✓ 模型训练完成")
        else:
            print("✗ 模型训练失败")
    
    elif args.command == 'start':
        print("启动Flask应用...")
        start_flask_app()
    
    elif args.command == 'test':
        print("运行系统测试...")
        run_tests()
    
    elif args.command == 'all':
        print("执行完整流程...")
        
        # 1. 检查系统
        print("\n1. 系统检查...")
        if not all([check_dependencies(), check_database_connection(), check_zhipu_api()]):
            print("✗ 系统检查失败，请解决问题后重试")
            return
        
        # 2. 训练模型
        print("\n2. 训练模型...")
        if not train_model():
            print("✗ 模型训练失败")
            return
        
        # 3. 运行测试
        print("\n3. 运行测试...")
        run_tests()
        
        # 4. 启动应用
        print("\n4. 启动应用...")
        start_flask_app()

if __name__ == "__main__":
    main()
