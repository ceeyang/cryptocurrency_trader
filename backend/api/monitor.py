"""
监控API接口
提供实时监控数据
"""
from fastapi import APIRouter
from typing import Dict, Any
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config, get_config_value
from core.utils.logger import get_logger

router: APIRouter = APIRouter()
logger = get_logger('monitor_api')


@router.get("/")
async def get_monitor_info() -> Dict[str, Any]:
    """
    获取监控信息（根路径）
    
    Returns:
        监控数据
    """
    return await get_dashboard()


@router.get("/dashboard")
async def get_dashboard() -> Dict[str, Any]:
    """
    获取仪表板数据
    
    Returns:
        仪表板数据
    """
    try:
        config = load_config()
        
        # 获取配置信息
        exchange_config = get_config_value(config, 'exchange', {})
        trading_config = get_config_value(config, 'trading', {})
        strategy_config = get_config_value(config, 'strategy', {})
        risk_config = get_config_value(config, 'risk', {})
        
        dashboard_data = {
            "success": True,
            "data": {
                "timestamp": datetime.now().isoformat(),
                "exchange": {
                    "name": exchange_config.get('name', 'binance'),
                    "sandbox": exchange_config.get('sandbox', True),
                    "connected": True  # 可以从交易所API获取实际状态
                },
                "trading": {
                    "symbol": trading_config.get('symbol', 'BTC/USDT'),
                    "timeframe": trading_config.get('timeframe', '1h'),
                    "initial_capital": trading_config.get('initial_capital', 10000)
                },
                "strategy": {
                    "name": strategy_config.get('name', 'SimpleMA'),
                    "params": strategy_config.get('params', {})
                },
                "risk": {
                    "stop_loss": risk_config.get('stop_loss', 0.02),
                    "take_profit": risk_config.get('take_profit', 0.05),
                    "max_drawdown": risk_config.get('max_drawdown', 0.1)
                }
            }
        }
        
        return dashboard_data
    except Exception as e:
        logger.error(f"获取仪表板数据失败: {e}")
        return {
            "success": False,
            "error": str(e)
        }

