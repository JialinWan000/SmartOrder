FRONTEND_SOURCES ?= $(shell find frontend -type f -not -path "*/node_modules/*" -not -path "*/dist/*")

# 可配置端口
GATEWAY_PORT ?= 8010


.PHONY: help
help: ## 帮助文件
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {sub("\\\\n",sprintf("\n%22c"," "), $$2);printf "\033[36m%-40s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==================== 环境安装 ====================

.PHONY: setup-nodejs
setup-nodejs:
	cd frontend && npm install

.PHONY: setup-python
setup-python:
	pip install -r backend/requirements.txt

.PHONY: setup
setup: setup-nodejs setup-python ## 初始化开发环境

# ==================== 开发调试 ====================

.PHONY: web
web: ## 调试 - 启动前端开发服务器
	cd frontend && npm run dev

.PHONY: gateway-agent
gateway-agent: ## 调试 - 启动主 Agent (:8010)
	cd backend && python -m gateway.main

.PHONY: coffee-agent
coffee-agent: ## 调试 - 启动 Coffee Agent (:8003)
	cd backend && python -m coffee.a2a

.PHONY: delivery-agent
delivery-agent: ## 调试 - 启动 Delivery Agent (:8004)
	cd backend && python -m delivery.a2a

.PHONY: coffee-api
coffee-api: ## 调试 - 启动 Coffee API 服务 (:8001)
	cd backend && python -m coffee.main

.PHONY: delivery-api
delivery-api: ## 调试 - 启动 Delivery API 服务 (:8002)
	cd backend && python -m delivery.main

# ==================== 可观测性 ====================

.PHONY: observability-up
observability-up: ## 启动 Prometheus + Grafana
	cd observability && docker-compose up -d

.PHONY: observability-down
observability-down: ## 停止 Prometheus + Grafana
	cd observability && docker-compose down

# ==================== Docker ====================

.PHONY: build
build: ## 构建 Docker 镜像
	docker build --platform linux/amd64 -t smart-order:latest backend
