# Vanna AI - 智能SQL生成系统

基于ZhipuAI、ChromaDB和MySQL的智能SQL生成系统，支持自然语言查询数据库。

## 项目结构

```
app-myVanna2/
├── 📁 src/                     # 核心源代码
│   ├── core/                   # 核心模块
│   │   └── vanna_app.py       # Vanna主应用
│   ├── llm/                   # LLM模块
│   │   └── zhipu_llm.py       # 智谱AI集成
│   ├── database/              # 数据库模块
│   │   └── database_manager.py # 数据库管理
│   ├── vectorstore/           # 向量存储模块
│   └── utils/                 # 工具模块
│
├── 📁 config/                  # 配置文件
│   ├── config.py              # 主配置文件
│   └── seed_training_data.json # 种子训练数据配置
│
├── 📁 data/                    # 数据文件
│   ├── test_data.sql          # 测试数据
│   ├── database_schema.sql    # 数据库模式
│   ├── chroma_db/             # ChromaDB数据
│   └── training_data_*.json   # 训练数据
│
├── 📁 scripts/                 # 脚本文件
│   ├── start_vanna.py         # 启动脚本
│   └── train_vanna.py         # 训练脚本
│
├── 📁 web/                     # Web应用
│   └── vanna-flask/           # Flask Web应用
│       ├── app.py             # Flask主应用
│       ├── cache.py           # 缓存管理
│       └── static/            # 静态文件
│
├── 📁 tests/                   # 测试文件
│   ├── test_vanna_system.py   # 系统测试
│   ├── Vanna前端.py           # 前端测试
│   └── zhipu测试用例.py       # 智谱AI测试
│
├── 📁 examples/                # 示例文件
│   └── example_usage.py       # 使用示例
│
├── 📁 docs/                    # 文档
│   ├── README.md              # 项目说明
│   └── PROJECT_STRUCTURE.md   # 项目结构说明
│
├── 📁 logs/                    # 日志文件
│
├── main.py                     # 主入口文件
├── run.py                      # 快速启动脚本
└── requirements.txt            # 依赖包
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置数据库和API
编辑 `config/config.py` 文件，设置：
- MySQL数据库连接信息
- 智谱AI API密钥

### 3. 导入测试数据
```bash
mysql -u root -p < data/test_data.sql
```

### 4. 使用快速启动脚本

**系统检查：**
```bash
python run.py check
```

**训练模型：**
```bash
python run.py train
```

**启动主应用：**
```bash
python run.py start
```

**启动Web应用：**
```bash
python run.py web
```

**运行测试：**
```bash
python run.py test
```

**运行示例：**
```bash
python run.py example
```

### 5. 使用传统方式

**启动主应用：**
```bash
python main.py
```

**训练模型：**
```bash
python scripts/train_vanna.py
```

**启动Web应用：**
```bash
cd web/vanna-flask
python app.py
```

## 功能特性

- 🤖 **智能SQL生成**: 使用智谱AI将自然语言转换为SQL查询
- 🗄️ **MySQL支持**: 支持MySQL数据库连接和查询
- 📊 **向量存储**: 使用ChromaDB存储训练数据和相似性搜索
- 🌐 **Web界面**: 提供Flask Web界面进行交互
- 📈 **数据可视化**: 支持Plotly图表生成
- 🔧 **智能训练系统**: 配置化种子数据 + 模板化自动生成

## 🚀 训练系统改进亮点

### 配置化训练数据管理
- **不再硬编码**: 训练数据从代码中分离到配置文件
- **种子数据配置**: `config/seed_training_data.json` 管理高质量训练样本
- **灵活维护**: 可随时修改和扩展训练数据，无需修改代码

### 增强的自动生成
- **模板化生成**: 基于预定义模板生成多样化查询
- **智能分类**: 自动为训练数据添加分类和复杂度标记
- **业务模式识别**: 自动识别客户-订单、产品-销售等业务关系
- **聚合查询增强**: 智能生成SUM、AVG、GROUP BY等复杂查询

### 训练数据质量提升
- **结构化元数据**: 每条数据包含分类、复杂度、生成方式等信息
- **多维度生成**:
  - 基础查询: SELECT、COUNT、DESCRIBE
  - JOIN查询: 基于外键关系的关联查询
  - 聚合查询: 数值列的统计分析
  - 分组查询: 文本列的分组统计
  - 时间序列: 日期字段的趋势分析
  - 业务分析: 客户订单、产品销售等业务场景

## API接口

### Web API
- `GET /api/v0/generate_questions` - 生成示例问题
- `GET /api/v0/generate_sql?question=问题` - 生成SQL查询
- `GET /api/v0/run_sql?id=查询ID` - 执行SQL查询
- `GET /api/v0/generate_plotly_figure?id=查询ID` - 生成图表

### Python API
```python
from src.core.vanna_app import VannaZhipuAI
from config.config import vanna_config

# 初始化
vn = VannaZhipuAI(vanna_config)

# 生成SQL
sql = vn.generate_sql("查询所有客户信息")

# 执行SQL
result = vn.run_sql(sql)
```

## 配置说明

### 智谱AI配置
```python
zhipu_config = {
    'api_key': 'your_api_key',
    'model': 'glm-4.5-flash'
}
```

### MySQL配置
```python
mysql_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'your_password',
    'database': 'vanna_test'
}
```

### ChromaDB配置
```python
chromadb_config = {
    'path': './data/chroma_db',
    'n_results': 10
}
```

## 开发指南

### 添加新的LLM支持
1. 在 `src/llm/` 目录下创建新的LLM类
2. 实现必要的方法
3. 在 `src/core/vanna_app.py` 中集成

### 添加新的数据库支持
1. 在 `src/database/` 目录下创建新的数据库类
2. 实现连接和查询方法
3. 更新配置和初始化代码

### 自定义训练数据
在 `scripts/train_vanna.py` 的 `get_custom_training_data()` 方法中添加自定义训练数据。

## 故障排除

### 常见问题
1. **导入错误**: 确保项目根目录在Python路径中
2. **数据库连接失败**: 检查配置和数据库服务状态
3. **API调用失败**: 验证API密钥和网络连接

### 日志查看
- 应用日志: `logs/` 目录
- 训练日志: `logs/vanna_training.log`

## 许可证
MIT License

## 贡献
欢迎提交Issue和Pull Request来改进项目。
