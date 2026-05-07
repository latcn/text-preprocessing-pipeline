# 文档加载与预处理系统 - 实现计划

## [x] Task 1: 项目初始化与依赖配置
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 创建项目目录结构
  - 配置 requirements.txt 依赖（包含 LangChain 和可选的 LlamaIndex）
  - 设置环境变量配置（嵌入模型、底层引擎等）
- **Acceptance Criteria Addressed**: [AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8]
- **Test Requirements**:
  - `programmatic` TR-1.1: 项目目录结构正确创建
  - `programmatic` TR-1.2: 依赖安装成功
  - `programmatic` TR-1.3: 环境变量配置正确加载（包括嵌入模型和引擎配置）
- **Notes**: 需要安装 pgvector 扩展到 PostgreSQL

## [ ] Task 2: 数据库表创建与配置
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 创建业务表：documents, processing_tasks, text_segments
  - 创建必要索引
  - 配置 SQLAlchemy 连接
- **Acceptance Criteria Addressed**: [AC-4, AC-5]
- **Test Requirements**:
  - `programmatic` TR-2.1: 所有业务表创建成功
  - `programmatic` TR-2.2: 索引创建成功
  - `programmatic` TR-2.3: 数据库连接测试通过
- **Notes**: LangChain PGVector 会自动创建向量表

## [ ] Task 3: 文档解析策略实现
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 实现 DocumentParserStrategy 接口
  - 实现 PdfParserStrategy（PyPDFLoader）
  - 实现 DocxParserStrategy（Docx2txtLoader）
  - 实现 TxtParserStrategy（TextLoader）
  - 实现 MarkdownParserStrategy（UnstructuredMarkdownLoader）
  - 实现 DocumentParserSelector 策略选择器
- **Acceptance Criteria Addressed**: [AC-1]
- **Test Requirements**:
  - `programmatic` TR-3.1: 各格式文档解析测试通过
  - `programmatic` TR-3.2: 策略选择器正确选择解析器
  - `human-judgement` TR-3.3: 解析结果内容完整，无乱码
- **Notes**: 需要安装 pypdf, python-docx, unstructured 等依赖

## [ ] Task 4: 文本分割策略实现
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 实现 TextSplitterStrategy 接口
  - 实现 RecursiveSplitterStrategy（RecursiveCharacterTextSplitter）
  - 实现 MarkdownSplitterStrategy（MarkdownHeaderTextSplitter）
  - 实现 SemanticSplitterStrategy（SentenceTransformersTokenTextSplitter）
  - 实现 TextSplitterSelector 策略选择器
- **Acceptance Criteria Addressed**: [AC-2]
- **Test Requirements**:
  - `programmatic` TR-4.1: 递归分割测试通过
  - `programmatic` TR-4.2: Markdown标题感知分割测试通过
  - `programmatic` TR-4.3: 语义分割测试通过
  - `human-judgement` TR-4.4: 分割结果语义完整
- **Notes**: chunk_size=300, chunk_overlap=30

## [ ] Task 5: 向量化服务实现（远程服务调用 + 多地址配置 + 负载均衡）
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 实现 EmbeddingService 类，通过远程大模型服务调用实现向量化
  - 支持多种嵌入模型配置（BAAI/bge-m3、BAAI/bge-large-zh-v1.5、OpenAI text-embedding-3-small等）
  - 支持大模型多地址配置（多个服务端点）
  - 实现自动负载均衡（轮询/加权轮询策略）
  - 实现故障转移机制（服务故障时自动切换到其他可用服务）
  - 实现批量并行向量化优化
- **Acceptance Criteria Addressed**: [AC-3]
- **Test Requirements**:
  - `programmatic` TR-5.1: 向量化单文本测试通过（不同模型）
  - `programmatic` TR-5.2: 批量向量化测试通过
  - `programmatic` TR-5.3: 向量维度验证（根据模型返回正确维度）
  - `programmatic` TR-5.4: 模型切换配置测试通过
  - `programmatic` TR-5.5: 多地址配置测试通过
  - `programmatic` TR-5.6: 负载均衡策略测试通过（请求分配到不同服务）
  - `programmatic` TR-5.7: 故障转移测试通过（单服务故障时自动切换）
- **Notes**: 使用 httpx 进行远程服务调用，需要配置服务端点列表和 API Key

## [ ] Task 6: 向量存储策略实现
- **Priority**: P0
- **Depends On**: Task 2, Task 5
- **Description**: 
  - 实现 VectorStoreStrategy 接口
  - 实现 PgVectorStoreStrategy（LangChain PGVector）
  - 实现保存、查询、删除方法
- **Acceptance Criteria Addressed**: [AC-4]
- **Test Requirements**:
  - `programmatic` TR-6.1: 向量保存测试通过
  - `programmatic` TR-6.2: 相似度检索测试通过
  - `programmatic` TR-6.3: 按文档删除测试通过
- **Notes**: 使用 custom_id 关联业务表

## [ ] Task 7: 文档处理流水线实现
- **Priority**: P0
- **Depends On**: Task 3, Task 4, Task 5, Task 6
- **Description**: 
  - 实现 DocumentProcessingPipeline 类
  - 集成解析、分割、向量化、存储各阶段
  - 实现错误处理与重试机制
- **Acceptance Criteria Addressed**: [AC-1, AC-2, AC-3, AC-4]
- **Test Requirements**:
  - `programmatic` TR-7.1: 完整流水线测试通过
  - `programmatic` TR-7.2: 错误处理测试通过
  - `programmatic` TR-7.3: 重试机制测试通过
- **Notes**: 注入 LangChain callbacks 记录状态

## [ ] Task 8: 异步任务队列实现
- **Priority**: P0
- **Depends On**: Task 2, Task 7
- **Description**: 
  - 实现 TaskQueue（生产者）
  - 实现 QueueConsumer（消费者）
  - 实现任务状态管理
- **Acceptance Criteria Addressed**: [AC-5]
- **Test Requirements**:
  - `programmatic` TR-8.1: 任务入队测试通过
  - `programmatic` TR-8.2: 异步消费测试通过
  - `programmatic` TR-8.3: 任务状态更新测试通过
- **Notes**: 使用 asyncio.Queue

## [ ] Task 9: REST API 控制器实现（含自然语言查询）
- **Priority**: P0
- **Depends On**: Task 2, Task 7, Task 8
- **Description**: 
  - 实现 DocumentController
  - 实现 TaskController
  - 实现 ConfigController
  - 实现 SearchController（自然语言查询接口，支持分页）
- **Acceptance Criteria Addressed**: [AC-6, AC-7]
- **Test Requirements**:
  - `programmatic` TR-9.1: 文档上传接口测试通过
  - `programmatic` TR-9.2: 文档查询接口测试通过
  - `programmatic` TR-9.3: 文档删除接口测试通过
  - `programmatic` TR-9.4: 任务状态接口测试通过
  - `programmatic` TR-9.5: 配置接口测试通过
  - `programmatic` TR-9.6: 自然语言查询接口测试通过（支持分页 skip/limit）
- **Notes**: 使用 FastAPI，支持 multipart/form-data 文件上传

## [ ] Task 10: LlamaIndex 备选引擎支持
- **Priority**: P1
- **Depends On**: Task 3, Task 4, Task 5, Task 6
- **Description**: 
  - 实现 LlamaIndex 文档解析策略（SimpleDirectoryReader）
  - 实现 LlamaIndex 文本分割策略（SentenceSplitter）
  - 实现 LlamaIndex 向量存储策略（PGVectorStore）
  - 实现引擎选择器（EngineSelector）支持 langchain/llamaindex 切换
- **Acceptance Criteria Addressed**: [AC-8]
- **Test Requirements**:
  - `programmatic` TR-10.1: LlamaIndex 文档解析测试通过
  - `programmatic` TR-10.2: LlamaIndex 文本分割测试通过
  - `programmatic` TR-10.3: LlamaIndex 向量存储测试通过
  - `programmatic` TR-10.4: 引擎切换配置测试通过
- **Notes**: LlamaIndex 需要额外安装依赖包

## [x] Task 11: 系统集成与启动配置
- **Priority**: P1
- **Depends On**: 所有 P0 任务, Task 10
- **Description**: 
  - 实现 FastAPI 启动事件
  - 注册所有策略（包括 LlamaIndex 策略）
  - 初始化服务组件（根据配置选择引擎）
- **Acceptance Criteria Addressed**: [AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8]
- **Test Requirements**:
  - `programmatic` TR-11.1: 应用启动成功
  - `programmatic` TR-11.2: 所有组件注册成功
  - `programmatic` TR-11.3: 引擎配置生效测试通过
  - `human-judgement` TR-11.4: 启动日志正常
- **Notes**: 确保依赖顺序正确