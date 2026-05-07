# 文档加载与预处理系统

基于 FastAPI + LangChain + PostgreSQL 的文档处理流水线系统，支持多格式文档解析、文本分割、向量化存储和相似度检索。

## 功能特性

- **文档解析**：支持 PDF、DOCX、TXT、Markdown 等多种格式
- **文本分割**：递归分割、Markdown 标题感知、语义分割、Token 分割
- **向量化服务**：远程大模型服务调用，支持多地址配置和负载均衡
- **向量存储**：PostgreSQL + pgvector 相似度检索
- **异步任务队列**：任务状态追踪、重试机制
- **REST API**：完整的文档管理和搜索接口
- **LlamaIndex 支持**：可选的备选引擎

## 技术栈

- **框架**: FastAPI 0.104+
- **语言**: Python 3.10+
- **数据库**: PostgreSQL 15+ + pgvector
- **向量数据库**: pgvector
- **LLM 框架**: LangChain / LlamaIndex（可选）
- **HTTP 客户端**: httpx

## 项目结构

```
text-preprocessing-pipeline/
├── src/                    # 源代码目录
│   ├── config/             # 配置管理
│   │   └── settings.py     # 环境变量配置
│   ├── controllers/        # REST API 控制器
│   │   ├── document_controller.py   # 文档管理接口
│   │   ├── task_controller.py       # 任务状态接口
│   │   ├── config_controller.py     # 配置查询接口
│   │   └── search_controller.py     # 搜索接口
│   ├── models/             # 数据库模型
│   │   └── database_models.py
│   ├── persistence/        # 数据库连接配置
│   │   └── database.py
│   ├── schemas/            # API 数据结构
│   │   └── api_schemas.py
│   ├── services/           # 业务服务
│   │   ├── embedding_service.py     # 向量化服务
│   │   └── document_pipeline.py     # 文档处理流水线
│   ├── strategies/         # 策略模式实现
│   │   ├── document_parser.py       # 文档解析策略
│   │   ├── text_splitter.py         # 文本分割策略
│   │   ├── vector_store.py          # 向量存储策略
│   │   ├── llamaindex_strategies.py # LlamaIndex 策略
│   │   └── engine_selector.py       # 引擎选择器
│   ├── tasks/              # 异步任务队列
│   │   └── task_queue.py
│   └── main.py             # FastAPI 主应用
├── scripts/                # 脚本文件
│   ├── init_db.py          # 数据库初始化
│   ├── start.sh            # Linux/Mac 启动脚本
│   └── start.bat           # Windows 启动脚本
├── tests/                  # 测试目录
├── .env                    # 环境变量配置文件
└── requirements.txt        # 依赖列表
```

## 快速开始

### 1. 环境要求

- Python 3.10+
- PostgreSQL 15+（需安装 pgvector 扩展）

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows
.venv\Scripts\activate.bat
# Linux/Mac
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 数据库配置

#### 3.1 安装 PostgreSQL 和 pgvector

**Ubuntu/Debian**:

```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo -u postgres psql -c "CREATE EXTENSION vector;"
```

**macOS（使用 Homebrew）**:

```bash
brew install postgresql
brew services start postgresql
psql postgres -c "CREATE EXTENSION vector;"
```

#### 3.2 创建数据库

```bash
psql -U postgres
CREATE DATABASE document_db;
CREATE USER postgres WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE document_db TO postgres;
```

#### 3.3 初始化数据表

```bash
python scripts/init_db.py
```

### 4. 配置环境变量

编辑 `.env` 文件，根据实际情况修改配置：

```env
# 数据库配置
DATABASE_URL=postgresql://postgres:password@localhost:5432/document_db

# 嵌入模型配置
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_API_KEY=your_api_key_here

# 多地址配置（逗号分隔）
EMBEDDING_SERVICE_URLS=http://localhost:8001/v1/embeddings,http://localhost:8002/v1/embeddings

# 负载均衡策略：round_robin 或 weighted_round_robin
LOAD_BALANCING_STRATEGY=round_robin

# 引擎类型：langchain 或 llamaindex
ENGINE_TYPE=langchain

# 文本分割配置
CHUNK_SIZE=300
CHUNK_OVERLAP=30

# API 端口
API_PORT=8000

# 批处理配置
BATCH_SIZE=32
MAX_PARALLEL_REQUESTS=4
```

### 5. 启动服务

**方式一：使用启动脚本**

```bash
# Linux/Mac
bash scripts/start.sh

# Windows
scripts\start.bat
```

**方式二：直接运行**

```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### 6. 访问 API 文档

启动后访问 Swagger UI：

```
http://localhost:8000/docs
```

## API 接口说明

### 文档管理

| 方法     | 路径                  | 描述     |
| ------ | ------------------- | ------ |
| POST   | `/documents/upload` | 上传文档   |
| GET    | `/documents/`       | 获取文档列表 |
| GET    | `/documents/{id}`   | 获取单个文档 |
| DELETE | `/documents/{id}`   | 删除文档   |

### 任务管理

| 方法  | 路径                              | 描述       |
| --- | ------------------------------- | -------- |
| GET | `/tasks/`                       | 获取任务列表   |
| GET | `/tasks/{id}`                   | 获取任务状态   |
| GET | `/tasks/document/{document_id}` | 获取文档相关任务 |

### 搜索接口

| 方法   | 路径         | 描述           |
| ---- | ---------- | ------------ |
| POST | `/search/` | 自然语言搜索（支持分页） |

### 配置查询

| 方法  | 路径         | 描述     |
| --- | ---------- | ------ |
| GET | `/config/` | 获取当前配置 |

## 使用示例

### 上传文档

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -F "file=@example.pdf"
```

### 搜索文档

```bash
curl -X POST "http://localhost:8000/search/" \
  -H "Content-Type: application/json" \
  -d '{"query": "人工智能", "skip": 0, "limit": 10}'
```

### 查询任务状态

```bash
curl "http://localhost:8000/tasks/1"
```

## 向量化服务配置

系统支持配置多个向量化服务端点，实现负载均衡和故障转移：

```env
EMBEDDING_SERVICE_URLS=http://embedding1.example.com:8000/v1/embeddings,http://embedding2.example.com:8000/v1/embeddings
LOAD_BALANCING_STRATEGY=round_robin
```

支持的模型：

- BAAI/bge-m3
- BAAI/bge-large-zh-v1.5
- OpenAI text-embedding-3-small
- OpenAI text-embedding-3-large
- OpenAI text-embedding-ada-002

## 引擎切换

系统支持两种引擎：

**LangChain（默认）**：

```env
ENGINE_TYPE=langchain
```

**LlamaIndex**：

```env
ENGINE_TYPE=llamaindex
```

切换引擎后需重启服务生效。

## 开发指南

### 代码规范

- 遵循 PEP8 规范
- 使用 `async/await` 进行异步编程
- 关键函数添加类型注解

### 测试

```bash
cd tests/
python -m pytest .
```

## 部署建议

### 使用 Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或联系开发团队。
