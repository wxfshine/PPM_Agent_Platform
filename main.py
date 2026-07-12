"""
PPM Agent Platform - FastAPI应用入口
通用可配置项目流程管理平台
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from contextlib import asynccontextmanager
from loguru import logger
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 加载 .env 文件
from dotenv import load_dotenv
env_path = project_root / '.env'
load_dotenv(env_path)
print(f"加载环境变量文件: {env_path}")
print(f"数据库配置: host={os.getenv('DB_HOST')}, user={os.getenv('DB_USER')}, password={'*' * len(os.getenv('DB_PASSWORD', ''))}")

from app.config import settings
from app.presentation.exception_handler import (
    global_exception_handler,
    validation_exception_handler,
    http_exception_handler
)

# 导入路由
from app.presentation.api.v1 import (
    swimlane_router,
    user_router,
    project_router,
    iteration_router,
    task_router,
    board_router,
    project_config_router,
    email_config_router,
    iteration_instance_router,
    node_task_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("PPM Agent Platform is starting...")
    logger.info(f"Database: {settings.database.db_host}:{settings.database.db_port}/{settings.database.db_name}")
    logger.info(f"Log level: {settings.log.log_level}")
    
    # 启动邮箱同步调度器
    from app.data_processing.email_collector.sync_scheduler import start_email_sync_scheduler
    try:
        await start_email_sync_scheduler()
        logger.info("Email sync scheduler started")
    except Exception as e:
        logger.warning(f"Failed to start email sync scheduler: {str(e)}")
    
    yield
    
    # 关闭时执行
    logger.info("PPM Agent Platform is shutting down...")
    
    # 关闭邮箱同步调度器
    from app.data_processing.email_collector.sync_scheduler import stop_email_sync_scheduler
    try:
        await stop_email_sync_scheduler()
    except Exception as e:
        logger.warning(f"Failed to stop email sync scheduler: {str(e)}")


# 创建FastAPI应用实例
app = FastAPI(
    title="PPM Agent Platform",
    description="通用可配置项目流程管理平台 - 支持多系统数据采集、规则引擎、状态机、SLA监控、风险预警、审批流转",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境需要配置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置日志
logger.remove()  # 移除默认handler
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.log.log_level
)
logger.add(
    settings.log.log_file,
    rotation=settings.log.log_rotation,
    retention=settings.log.log_retention,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level=settings.log.log_level
)

# 注册异常处理器
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

# 注册中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """记录所有请求"""
    start_time = logger.start_time if hasattr(logger, 'start_time') else None
    
    try:
        if start_time is None:
            import time
            start_time = time.time()
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Time: {process_time:.3f}s"
        )
        
        response.headers["X-Process-Time"] = str(process_time)
        return response
    except Exception as e:
        logger.error(f"Request failed: {request.method} {request.url.path} - Error: {str(e)}")
        raise


# 注册路由
app.include_router(user_router, prefix="/api/v1")
app.include_router(project_router, prefix="/api/v1")
app.include_router(iteration_router, prefix="/api/v1")
app.include_router(swimlane_router, prefix="/api/v1")
app.include_router(task_router, prefix="/api/v1")
app.include_router(board_router, prefix="/api/v1")
app.include_router(project_config_router, prefix="/api/v1")
app.include_router(email_config_router, prefix="/api/v1")
app.include_router(iteration_instance_router, prefix="/api/v1")
app.include_router(node_task_router, prefix="/api/v1")


# 健康检查接口
@app.get("/health", tags=["System"])
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "database": "connected",  # 将在Task 2中实现实际检查
        "services": {
            "collectors": "running",
            "rule_engine": "running",
            "scheduler": "running"
        }
    }


# 根路径
@app.get("/", tags=["System"])
async def root():
    """根路径接口"""
    return {
        "name": "PPM Agent Platform",
        "version": "1.0.0",
        "description": "通用可配置项目流程管理平台",
        "docs": "/docs",
        "redoc": "/redoc"
    }


# 启动应用
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.app.app_host,
        port=settings.app.app_port,
        reload=settings.app.app_debug,
        log_level=settings.log.log_level.lower(),
        access_log=True
    )