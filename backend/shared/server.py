from typing import AsyncGenerator, Awaitable, Callable, Optional, Union
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI

# Prometheus metrics
from time import perf_counter
from fastapi import Request, Response

# 注意：这里使用惰性导入，避免在未安装依赖时产生导入错误（本地装了依赖后会自动启用）。
_PROMETHEUS_AVAILABLE = False
CONTENT_TYPE_LATEST = None
Counter = None
Histogram = None
_generate_latest = None


def _ensure_prometheus():
    global _PROMETHEUS_AVAILABLE, CONTENT_TYPE_LATEST, Counter, Histogram, _generate_latest

    if _PROMETHEUS_AVAILABLE:
        return

    try:
        from prometheus_client import (  # type: ignore
            CONTENT_TYPE_LATEST as _CONTENT_TYPE_LATEST,
            Counter as _Counter,
            Histogram as _Histogram,
            generate_latest as __generate_latest,
        )

        CONTENT_TYPE_LATEST = _CONTENT_TYPE_LATEST
        Counter = _Counter
        Histogram = _Histogram
        _generate_latest = __generate_latest
        _PROMETHEUS_AVAILABLE = True
    except Exception:
        _PROMETHEUS_AVAILABLE = False


# 全局指标（进程级别）：对每个服务进程单独统计。
# 在 _ensure_prometheus() 成功后初始化。
HTTP_REQUESTS_TOTAL = None
HTTP_REQUEST_DURATION_SECONDS = None


def _init_metrics():
    global HTTP_REQUESTS_TOTAL, HTTP_REQUEST_DURATION_SECONDS

    if not _PROMETHEUS_AVAILABLE or HTTP_REQUESTS_TOTAL is not None:
        return

    HTTP_REQUESTS_TOTAL = Counter(  # type: ignore[misc]
        "http_requests_total",
        "Total HTTP requests",
        ["service", "method", "route", "status"],
    )

    HTTP_REQUEST_DURATION_SECONDS = Histogram(  # type: ignore[misc]
        "http_request_duration_seconds",
        "HTTP request duration in seconds",
        ["service", "method", "route"],
        buckets=(
            0.001,
            0.0025,
            0.005,
            0.01,
            0.025,
            0.05,
            0.1,
            0.25,
            0.5,
            1,
            2.5,
            5,
            10,
            30,
        ),
    )


def _get_route_template(request: Request) -> str:
    """尽量获取路由模板（如 /api/coffee/orders/{order_id}），避免高基数 label。"""
    route = getattr(request.scope.get("route"), "path", None)
    if route:
        return str(route)
    return request.url.path


async def _metrics_middleware(request: Request, call_next, service_name: str):
    if not _PROMETHEUS_AVAILABLE:
        return await call_next(request)

    start = perf_counter()
    status_code = "500"
    try:
        response = await call_next(request)
        status_code = str(getattr(response, "status_code", 200))
        return response
    finally:
        duration = perf_counter() - start
        route = _get_route_template(request)
        method = request.method

        if route != "/metrics":
            HTTP_REQUESTS_TOTAL.labels(  # type: ignore[union-attr]
                service=service_name or "service",
                method=method,
                route=route,
                status=status_code,
            ).inc()

            HTTP_REQUEST_DURATION_SECONDS.labels(  # type: ignore[union-attr]
                service=service_name or "service",
                method=method,
                route=route,
            ).observe(duration)


def build_fastapi_app(
    port: int,
    *,
    name: str = "",
    description: str = "",
    lifespan: Optional[Callable[[FastAPI], Awaitable[None]]] = None,
):
    # 在创建 app 时尝试启用 Prometheus（若未安装依赖则静默跳过）
    _ensure_prometheus()
    if _PROMETHEUS_AVAILABLE:
        _init_metrics()

    @asynccontextmanager
    async def _lifespan(app: FastAPI):
        """应用生命周期"""
        print(f"🚀 正在启动 {name} ...")

        if lifespan is not None:
            await lifespan(app)

        print(f"✅ {name} 已启动")
        print(f"📍 地址: http://0.0.0.0:{port}")
        
        yield
        
        print(f"👋 {name} 已关闭")

    app = FastAPI(
        title=name,
        description=description,
        version="1.0.0",
        lifespan=_lifespan,
    )

    # CORS 配置
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Prometheus metrics middleware + /metrics
    if _PROMETHEUS_AVAILABLE:

        @app.middleware("http")
        async def prometheus_middleware(request: Request, call_next):
            return await _metrics_middleware(request, call_next, service_name=name)

        @app.get("/metrics")
        async def metrics():
            return Response(_generate_latest(), media_type=CONTENT_TYPE_LATEST)  # type: ignore[arg-type]

    @app.get("/")
    async def root():
        """健康检查"""
        return {"name": name, "description": description}

    @app.get("/health")
    async def health():
        """健康检查"""
        return {"status": "healthy", "service": name}

    return app
