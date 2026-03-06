# Observability（本机运行：Prometheus + Grafana）

本目录提供一套开箱即用的 HTTP 指标监控：
- Prometheus：抓取各服务 `/metrics`
- Grafana：预置数据源与 Dashboard（QPS / p95 延迟 / 5xx 错误率 + Top routes）

## 1. 后端暴露 /metrics

项目已在 `backend/shared/server.py` 的 `build_fastapi_app()` 中统一接入 Prometheus 指标：
- `GET /metrics`：Prometheus 指标
- 指标包括：
  - `http_requests_total{service,method,route,status}`
  - `http_request_duration_seconds_bucket{service,method,route,le}`

> 注意：需要安装 Python 依赖 `prometheus-client`（已加入 `backend/requirements.txt`）。

## 2. 启动 Prometheus + Grafana

在你已经把后端各端口跑起来的前提下，进入本目录启动：

- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 （账号密码：admin/admin）

## 3. 端口抓取

Prometheus 会抓取以下目标（本机端口）：
- 8010 gateway
- 8001 coffee api
- 8002 delivery api
- 8003 coffee a2a
- 8004 delivery a2a

在 Linux 下 docker 容器无法直接访问宿主机 `localhost`，这里通过：
- `extra_hosts: host.docker.internal:host-gateway`
- Prometheus targets 使用 `host.docker.internal:<port>`

如果你修改了端口，请同步修改 `prometheus.yml`。

## 4. Dashboard

Grafana 已通过 provisioning 自动加载：
- `Buy Me A Coffee - HTTP 监控`

Dashboard 支持变量：`service` / `route` / `method`，用于过滤与定位。
