# Vanna Configuration for ZhipuAI + ChromaDB + MySQL

# ZhipuAI Configuration
zhipu_config = {
    'api_key': '3216d2e6eca34a52919bb8782eefdf16.edhBsO9OfQceRZI9',  # 替换为您的智普AI API密钥
    'model': 'glm-4.5-flash'  # 智普AI模型名称
}

# ChromaDB Configuration
chromadb_config = {
    'path': './chroma_db',  # ChromaDB数据存储路径
    'client': 'persistent',  # 使用持久化客户端
    'n_results': 10  # 检索结果数量
}

# MySQL Configuration
mysql_config = {
    'host': 'localhost',      # MySQL主机地址
    'port': 3306,            # MySQL端口
    'user': 'root',          # MySQL用户名
    'password': 'Dify@2025',  # MySQL密码
    'database': 'vanna_test',   # 数据库名称
}

# 组合配置
vanna_config = {
    **zhipu_config,
    **chromadb_config,
    **mysql_config
}
