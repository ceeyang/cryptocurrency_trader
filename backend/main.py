"""
FastAPI后端主程序
提供RESTful API接口
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import Dict, Any, Optional
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config, get_config_value
from core.utils.logger import get_logger
from backend.api import backtest
from backend.api import config as config_api
from backend.api import exchange
from backend.api import strategy
from backend.api import monitor

# 初始化FastAPI应用
app: FastAPI = FastAPI(
    title="加密货币量化交易机器人 API",
    description="提供回测、配置管理、实时监控等功能的RESTful API",
    version="1.0.0"
)

# 配置CORS，允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(backtest.router, prefix="/api/backtest", tags=["回测"])
app.include_router(config_api.router, prefix="/api/config", tags=["配置"])
app.include_router(exchange.router, prefix="/api/exchange", tags=["交易所"])
app.include_router(strategy.router, prefix="/api/strategy", tags=["策略"])
app.include_router(monitor.router, prefix="/api/monitor", tags=["监控"])

# 初始化日志
logger = get_logger('web_backend')

# 前端路径
frontend_path: Path = project_root / "frontend"


@app.get("/")
async def root():
    """
    根路径，返回前端页面或API信息
    """
    # 优先返回前端页面
    index_file: Path = frontend_path / "templates" / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    
    # 如果没有前端页面，返回API信息
    return {
        "name": "加密货币量化交易机器人 API",
        "version": "1.0.0",
        "docs": "/docs",
        "web_ui": "/index.html",
        "endpoints": {
            "backtest": "/api/backtest",
            "config": "/api/config",
            "exchange": "/api/exchange",
            "strategy": "/api/strategy",
            "monitor": "/api/monitor"
        }
    }


@app.get("/health")
async def health_check():
    """
    健康检查
    """
    return {"status": "healthy"}


# 提供静态文件服务（前端）
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path / "static")), name="static")
    
    @app.get("/index.html")
    async def index():
        """
        返回前端页面
        """
        index_file: Path = frontend_path / "templates" / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        return {"message": "前端页面未找到"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

