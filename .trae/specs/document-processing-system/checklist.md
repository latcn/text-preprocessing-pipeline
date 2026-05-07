# 文档加载与预处理系统 - 验证检查清单

## 项目初始化
- [x] 项目目录结构正确创建
- [x] requirements.txt 依赖配置完成（包含 LangChain 和可选 LlamaIndex）
- [x] 环境变量配置文件创建完成（嵌入模型、底层引擎等）
- [x] 依赖安装成功

## 数据库配置
- [ ] PostgreSQL 数据库连接配置正确
- [ ] pgvector 扩展已启用
- [ ] 业务表（documents, processing_tasks, text_segments）创建成功
- [ ] 索引创建成功
- [ ] SQLAlchemy 连接测试通过

## 文档解析策略
- [ ] DocumentParserStrategy 接口定义完成
- [ ] PdfParserStrategy 实现完成并测试通过
- [ ] DocxParserStrategy 实现完成并测试通过
- [ ] TxtParserStrategy 实现完成并测试通过
- [ ] MarkdownParserStrategy 实现完成并测试通过
- [ ] DocumentParserSelector 策略选择器实现完成

## 文本分割策略
- [ ] TextSplitterStrategy 接口定义完成
- [ ] RecursiveSplitterStrategy 实现完成并测试通过
- [ ] MarkdownSplitterStrategy 实现完成并测试通过
- [ ] SemanticSplitterStrategy 实现完成并测试通过
- [ ] TextSplitterSelector 策略选择器实现完成

## 向量化服务（远程服务调用 + 多地址配置 + 负载均衡）
- [ ] EmbeddingService 类实现完成（通过远程大模型服务调用）
- [ ] 远程服务调用客户端实现完成（使用 httpx）
- [ ] 多模型支持集成完成（BAAI/bge-m3、BAAI/bge-large-zh-v1.5、OpenAI text-embedding-3-small等）
- [ ] 大模型多地址配置支持完成
- [ ] 自动负载均衡实现完成（轮询/加权轮询策略）
- [ ] 故障转移机制实现完成
- [ ] 批量并行向量化优化实现完成
- [ ] 向量化测试通过（单文本和批量）
- [ ] 向量维度验证通过（根据模型返回正确维度）
- [ ] 嵌入模型配置切换测试通过
- [ ] 多地址配置测试通过
- [ ] 负载均衡策略测试通过（请求分配到不同服务）
- [ ] 故障转移测试通过（单服务故障时自动切换）

## 向量存储策略
- [ ] VectorStoreStrategy 接口定义完成
- [ ] PgVectorStoreStrategy 实现完成
- [ ] 保存方法测试通过
- [ ] 相似度检索测试通过
- [ ] 按文档删除测试通过
- [ ] custom_id 关联业务表正确

## 文档处理流水线
- [ ] DocumentProcessingPipeline 类实现完成
- [ ] 各阶段集成完成（解析→分割→向量化→存储）
- [ ] 错误处理机制实现完成
- [ ] 重试机制实现完成
- [ ] LangChain callbacks 集成完成

## 异步任务队列
- [ ] TaskQueue（生产者）实现完成
- [ ] QueueConsumer（消费者）实现完成
- [ ] 任务状态管理实现完成
- [ ] 任务入队测试通过
- [ ] 异步消费测试通过
- [ ] 任务状态更新测试通过

## REST API 控制器
- [ ] DocumentController 实现完成
- [ ] 文档上传接口测试通过
- [ ] 文档查询接口测试通过
- [ ] 文档删除接口测试通过
- [ ] TaskController 实现完成
- [ ] 任务状态查询接口测试通过
- [ ] ConfigController 实现完成
- [ ] 配置查询/更新接口测试通过
- [ ] SearchController 实现完成（自然语言查询）
- [ ] 自然语言查询接口测试通过（支持分页）

## LlamaIndex 备选引擎支持
- [ ] LlamaIndex 文档解析策略实现完成
- [ ] LlamaIndex 文本分割策略实现完成
- [ ] LlamaIndex 向量存储策略实现完成
- [ ] EngineSelector 引擎选择器实现完成
- [ ] LlamaIndex 解析测试通过
- [ ] LlamaIndex 分割测试通过
- [ ] LlamaIndex 存储测试通过
- [ ] 引擎切换配置测试通过

## 系统集成
- [x] FastAPI 启动事件实现完成
- [x] 所有策略注册完成（包括 LlamaIndex 策略）
- [x] 服务组件初始化完成（根据配置选择引擎）
- [x] 应用启动测试通过
- [x] 端到端集成测试通过
- [x] 引擎配置生效测试通过

## 代码质量
- [x] 代码符合 PEP8 规范
- [x] 关键函数有适当的注释
- [x] 异常处理完善
- [x] 日志记录完整

## 部署验证
- [x] 数据库初始化脚本可执行
- [x] 应用启动脚本可执行
- [x] API 文档可访问（Swagger UI）