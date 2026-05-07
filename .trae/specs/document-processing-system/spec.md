# 文档加载与预处理系统 - 产品需求文档

## Overview
- **Summary**: 基于 LangChain 集成的文档加载与预处理系统，实现文档解析、文本分割、向量化和向量存储的完整流水线。支持 PDF、DOCX、TXT、Markdown 等多种文件格式，采用异步队列处理架构，最终存储到 PostgreSQL + pgvector 数据库。
- **Purpose**: 为 RAG（Retrieval-Augmented Generation）系统提供文档预处理能力，将原始文档转换为可检索的向量数据。
- **Target Users**: RAG 系统开发人员、后端服务集成者、系统管理员

## Goals
- 支持多种文档格式（PDF、DOCX、TXT、Markdown）的解析
- 提供多种文本分割策略（递归分割、Markdown标题感知、语义分割、Token分割）
- 集成向量化服务，通过远程大模型服务调用实现向量化，支持多种嵌入模型可配置（BAAI/bge-m3、BAAI/bge-large-zh-v1.5、OpenAI text-embedding-3-small等），支持批量并行处理和自动负载均衡
- 实现向量存储与检索，基于 PostgreSQL + pgvector
- 提供完整的 REST API 接口，包括自然语言查询功能
- 支持异步任务处理和状态追踪
- 支持 LlamaIndex 作为备选底层引擎

## Non-Goals (Out of Scope)
- 不实现前端界面
- 不提供完整的 RAG 查询接口（仅预处理部分）
- 不支持图像、视频等非文本文件
- 不包含大语言模型（LLM）推理功能

## Background & Context
- 本系统是 RAG 技术栈的基础设施层，负责文档的预处理工作
- 采用 LangChain 作为底层引擎，复用成熟的社区生态
- 架构设计遵循策略模式，便于扩展新的解析、分割和存储策略
- 采用异步队列模式，支持高并发文档处理
- 向量化服务通过调用远程大模型服务实现，支持多地址配置和自动负载均衡，提高系统可用性和性能

## Functional Requirements
- **FR-1**: 文档解析 - 支持 PDF、DOCX、TXT、Markdown 格式解析
- **FR-2**: 文本分割 - 提供多种分割策略，支持自定义参数
- **FR-3**: 向量化 - 通过远程大模型服务调用实现向量化，支持多种嵌入模型可配置，支持批量并行处理和自动负载均衡
- **FR-4**: 向量存储 - 集成 pgvector，支持相似度检索
- **FR-5**: 异步任务 - 支持任务队列、状态追踪、重试机制
- **FR-6**: REST API - 提供文档上传、查询、删除及任务状态查询接口

## Non-Functional Requirements
- **NFR-1**: 性能 - 支持批量并行向量化，提升吞吐量
- **NFR-2**: 扩展性 - 策略模式设计，便于添加新的解析/分割/存储策略
- **NFR-3**: 可靠性 - 任务状态持久化，支持失败重试；远程服务调用支持故障转移和自动恢复
- **NFR-4**: 兼容性 - 兼容 LangChain 生态，便于升级和扩展
- **NFR-5**: 可配置性 - 嵌入模型和底层引擎可通过配置切换；支持大模型多地址配置和自动负载均衡

## Constraints
- **Technical**: Python 3.10+, FastAPI, PostgreSQL 14+ with pgvector extension
- **Business**: 需要部署 PostgreSQL 数据库并启用 pgvector 扩展；需要可访问的远程大模型服务端点
- **Dependencies**: LangChain 相关包、httpx（用于远程服务调用）、可选 LlamaIndex 包
- **Network**: 需要网络连接到远程大模型服务

## Assumptions
- 数据库已配置并运行，pgvector 扩展已启用
- 远程大模型服务已部署并可访问
- 大模型服务端点列表已配置
- 系统运行环境具备网络连接到远程服务

## Acceptance Criteria

### AC-1: 文档解析功能
- **Given**: 上传一个 PDF/DOCX/TXT/MD 文件
- **When**: 调用文档上传 API
- **Then**: 文件被正确解析为文本内容
- **Verification**: `programmatic`
- **Notes**: 使用 LangChain 文档加载器实现

### AC-2: 文本分割功能
- **Given**: 已解析的文档内容
- **When**: 应用文本分割策略
- **Then**: 文档被分割为指定大小的文本片段，保留语义完整性
- **Verification**: `programmatic`
- **Notes**: 支持递归分割、Markdown标题感知、语义分割、Token分割

### AC-3: 向量化功能（远程服务调用 + 多地址配置 + 负载均衡）
- **Given**: 文本片段列表、配置的嵌入模型、多个远程大模型服务地址
- **When**: 调用向量化服务
- **Then**: 通过远程大模型服务调用生成向量表示，请求自动分配到不同服务地址，支持批量并行处理，单个服务故障时自动切换到其他可用服务
- **Verification**: `programmatic`
- **Notes**: 嵌入模型和服务地址通过环境变量或配置文件指定，支持轮询/加权轮询等负载均衡策略

### AC-4: 向量存储功能
- **Given**: 文本片段及其向量
- **When**: 调用存储服务
- **Then**: 向量和元数据被持久化到 pgvector，支持相似度检索
- **Verification**: `programmatic`

### AC-5: 异步任务处理
- **Given**: 上传文档触发处理流程
- **When**: 任务进入队列
- **Then**: 任务状态被正确追踪，支持查询进度和重试失败任务
- **Verification**: `programmatic`

### AC-6: REST API 接口
- **Given**: 客户端发送 HTTP 请求
- **When**: 调用相应 API 端点
- **Then**: 返回正确的状态码和响应体
- **Verification**: `programmatic`

### AC-7: 自然语言查询功能
- **Given**: 用户输入自然语言查询语句和分页参数
- **When**: 调用查询 API 端点
- **Then**: 返回与查询相关的文本片段，支持分页（skip/limit），并按相似度排序
- **Verification**: `programmatic`

### AC-8: 引擎可配置功能
- **Given**: 配置文件中指定底层引擎（langchain 或 llamaindex）
- **When**: 启动应用
- **Then**: 系统使用配置的引擎进行文档处理和向量存储
- **Verification**: `programmatic`
- **Notes**: 默认使用 LangChain

## Open Questions
- [x] 支持其他嵌入模型（BAAI/bge-m3、BAAI/bge-large-zh-v1.5、OpenAI text-embedding-3-small等）- 已确认
- [ ] 是否需要实现增量索引更新功能？
- [x] 支持 LlamaIndex 作为备选方案 - 已确认
- [x] 支持自然语言查询（分页）- 已确认