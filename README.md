# SmartOrder — 基于 A2A 协议的多 Agent 智能点单系统

<p align="center">
  <img src="frontend/public/logo.png" width="120" alt="SmartOrder Logo" />
</p>

<p align="center">
  <b>Multi-Agent Collaborative Ordering System with A2A Protocol</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Google%20ADK-Agent%20Framework-blue" />
  <img src="https://img.shields.io/badge/A2A-Protocol-green" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688" />
  <img src="https://img.shields.io/badge/React-Frontend-61dafb" />
  <img src="https://img.shields.io/badge/License-MIT-yellow" />
</p>

---

## ✨ 项目亮点

- 🤖 **A2A 协议通信** — 使用 Google 提出的 Agent-to-Agent 标准协议，实现 Agent 间服务发现与能力协商
- 🧠 **多 Agent 分层架构** — Root Agent 基于意图自动路由至领域 Agent（咖啡/配送/助手）
- 🔧 **Tool Calling + OpenAPI** — Agent 工具通过 HTTP 调用后端 REST API，实现 Agent 与业务逻辑解耦
- 📡 **SSE 流式响应** — 实时渲染 Agent 思考过程、工具调用和 Agent 转移
- 📊 **Prometheus + Grafana** — 全链路可观测，监控 HTTP 请求 QPS、延迟和错误率
- 🐳 **云原生部署** — 支持统一/分布式两种模式，Docker 容器化

> **� 设计思考**
>
> 1. **微服务化 Agent** — 通过 A2A 协议将不同能力的 Agent 拆分为独立服务，方便团队协作与独立迭代
> 2. **API 即工具** — Agent 不直接读写数据库，而是通过 REST API 通信，保证安全性并复用业务代码
> 3. **流式反馈** — Agent 思考较慢时，通过 SSE 提供即时中间状态，是提升 AI 应用体验的关键

## 📐 系统架构

### Agent 层级

```
root_agent (根 Agent)
├── assistant_agent (日常助手) — 本地调用
│   └── 工具: 天气查询、时间管理、提醒、日程
│
├── coffee_agent (咖啡服务) — A2A 远程调用
│   └── 工具: 获取菜单、搜索商品、创建订单、查询订单
│
└── delivery_agent (配送服务) — A2A 远程调用
    └── 工具: 创建配送、查询配送、更新状态
```

### 服务架构

```
┌─────────────────────────────────────────────────────────────┐
│                     前端 (localhost:5173)                     │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                   主网关 (localhost:8010)                      │
│                        Root Agent                             │
│          ┌─────────────────┼─────────────────┐               │
│          ▼                 ▼                 ▼               │
│     Assistant          A2A 调用          A2A 调用            │
│      Agent                │                 │               │
└───────────────────────────┼─────────────────┼───────────────┘
                            │                 │
            ┌───────────────┘                 └───────────────┐
            ▼                                                 ▼
  ┌──────────────────┐                          ┌──────────────────┐
  │  咖啡 Agent A2A  │                          │  配送 Agent A2A  │
  │  (localhost:8003) │                          │  (localhost:8004) │
  └────────┬─────────┘                          └────────┬─────────┘
           │ HTTP                                        │ HTTP
           ▼                                             ▼
  ┌──────────────────┐                          ┌──────────────────┐
  │  咖啡后端 API    │                          │  配送后端 API    │
  │  (localhost:8001) │                          │  (localhost:8002) │
  └──────────────────┘                          └──────────────────┘
```

## 🛠️ 技术栈

| 层面 | 技术 |
|------|------|
| AI 框架 | Google ADK (Agent Development Kit) |
| Agent 通信 | A2A (Agent-to-Agent) Protocol |
| 后端 | FastAPI + SQLite + aiosqlite |
| 流式响应 | SSE (Server-Sent Events) |
| 前端 | React 18 + TypeScript + TailwindCSS |
| AI 聊天组件 | CopilotKit |
| 可观测性 | Prometheus + Grafana |
| 部署 | Docker |

## 🚀 快速开始

### 前置要求

- Python 3.11+
- Node.js 18+
- 一个 LLM API Key（支持通义千问 / DeepSeek / OpenAI / Gemini）

### 1. 克隆项目

```bash
git clone https://github.com/your-username/smart-order.git
cd smart-order
```

### 2. 配置环境变量

```bash
cp .env.example backend/.env
# 编辑 backend/.env，填入你的模型 API Key 和模型名称
```

### 3. 安装依赖

```bash
# Python 依赖
pip install -r backend/requirements.txt

# 前端依赖
cd frontend && npm install
```

### 4. 启动服务

**方式一：统一部署（推荐开发使用）**

```bash
# 终端 1 — 启动后端全部服务
cd backend && python -m gateway.main

# 终端 2 — 启动前端
cd frontend && npm run dev
```

**方式二：分布式部署（模拟生产环境）**

```bash
make coffee-api        # 咖啡店 API     (:8001)
make delivery-api      # 配送 API       (:8002)
make coffee-agent      # 咖啡 A2A Agent (:8003)
make delivery-agent    # 配送 A2A Agent (:8004)
make gateway-agent     # 主网关         (:8010)
make web               # 前端
```

### 5. 访问

| 服务 | 地址 |
|------|------|
| 🌐 前端界面 | http://localhost:5173 |
| 📖 API 文档 (Swagger) | http://localhost:8010/docs |
| 📊 Grafana（可选） | http://localhost:3005（admin / admin） |

## 📡 API 端点

### 网关 (Gateway) — `:8010`

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/chat/stream` | POST | SSE 流式聊天 |
| `/api/chat` | POST | 非流式聊天 |
| `/api/agents` | GET | 获取已注册的 A2A Agent 列表 |

### 咖啡店 API — `:8001`

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/coffee/products` | GET | 获取商品列表 |
| `/api/coffee/orders` | POST | 创建订单 |
| `/api/coffee/orders/{id}` | GET | 查询订单详情 |
| `/api/coffee/orders/{id}/status` | PUT | 更新订单状态 |

### 配送 API — `:8002`

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/delivery/deliveries` | POST | 创建配送 |
| `/api/delivery/deliveries/{id}` | GET | 查询配送详情 |
| `/api/delivery/deliveries/{id}/status` | PUT | 更新配送状态 |

## 📊 可观测性

项目内置 Prometheus + Grafana 监控，开箱即用：

```bash
cd observability
docker-compose up -d
```

- **Prometheus**：http://localhost:9090 — 自动抓取各服务 `/metrics`
- **Grafana**：http://localhost:3005 — 预置 HTTP 监控 Dashboard（QPS / p95 延迟 / 5xx 错误率）

详见 [observability/README.md](observability/README.md)。

## 📁 项目结构

```
smart-order/
├── backend/
│   ├── gateway/        # 主网关 — Root Agent + SSE 聊天接口
│   ├── coffee/         # 咖啡服务 — Agent + REST API + 数据库
│   ├── delivery/       # 配送服务 — Agent + REST API + 数据库
│   ├── assistant/      # 日常助手 — 天气/时间/提醒
│   ├── shared/         # 公共模块 — A2A、HTTP 客户端、数据库基础设施、Prometheus
│   └── config.py       # 全局配置
├── frontend/           # React + TypeScript 前端
├── observability/      # Prometheus + Grafana 监控
├── data/               # SQLite 数据库（运行时生成）
└── Makefile            # 开发常用命令
```

## 🔑 核心设计思路

### 1. A2A 协议驱动的服务发现

每个领域 Agent 暴露标准的 Agent Card（`/.well-known/agent-card.json`），Root Agent 通过 A2A 协议自动发现并调用远程服务。

### 2. Agent 与业务逻辑解耦

Agent 的工具（Tool）通过 HTTP 调用后端 REST API，而非直接操作数据库。Agent 层和业务层可以独立部署、独立演进。

### 3. 分层路由

Root Agent 根据用户意图，自动将请求路由到最合适的子 Agent，实现关注点分离。

## 📄 License

MIT License

## 🤝 Contributing

欢迎提交 Issue 和 Pull Request！
