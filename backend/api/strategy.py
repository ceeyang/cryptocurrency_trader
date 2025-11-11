"""
策略管理API接口
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import sys
from pathlib import Path
import importlib
import inspect

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.logger import get_logger
from core.strategy.base import BaseStrategy
from core.strategy.simple_ma import SimpleMAStrategy
from core.strategy.rsi_strategy import RSIStrategy
from core.strategy.macd_strategy import MACDStrategy
from core.strategy.bollinger_strategy import BollingerStrategy
from core.strategy.ema_strategy import EMAStrategy
from core.strategy.momentum_strategy import MomentumStrategy

router: APIRouter = APIRouter()
logger = get_logger('strategy_api')


@router.get("/list")
async def get_strategies() -> Dict[str, Any]:
    """
    获取所有可用策略列表
    
    Returns:
        策略列表
    """
    strategies = [
        {
            "name": "SimpleMA",
            "display_name": "简单移动平均策略",
            "description": "基于快速和慢速移动平均线交叉的策略。当快速均线上穿慢速均线时买入，下穿时卖出。适合趋势明显的市场。",
            "class_name": "SimpleMAStrategy",
            "params": {
                "fast_period": {
                    "type": "number",
                    "default": 10,
                    "min": 1,
                    "max": 100,
                    "description": "快速均线周期"
                },
                "slow_period": {
                    "type": "number",
                    "default": 30,
                    "min": 1,
                    "max": 200,
                    "description": "慢速均线周期"
                }
            }
        },
        {
            "name": "EMA",
            "display_name": "指数移动平均策略",
            "description": "基于快速和慢速指数移动平均线交叉的策略。EMA对价格变化更敏感，适合捕捉短期趋势。",
            "class_name": "EMAStrategy",
            "params": {
                "fast_period": {
                    "type": "number",
                    "default": 12,
                    "min": 1,
                    "max": 100,
                    "description": "快速EMA周期"
                },
                "slow_period": {
                    "type": "number",
                    "default": 26,
                    "min": 1,
                    "max": 200,
                    "description": "慢速EMA周期"
                }
            }
        },
        {
            "name": "RSI",
            "display_name": "RSI超买超卖策略",
            "description": "基于相对强弱指标的超买超卖策略。当RSI低于超卖阈值时买入，高于超买阈值时卖出。适合震荡市场。",
            "class_name": "RSIStrategy",
            "params": {
                "period": {
                    "type": "number",
                    "default": 14,
                    "min": 1,
                    "max": 50,
                    "description": "RSI周期"
                },
                "oversold": {
                    "type": "number",
                    "default": 30,
                    "min": 10,
                    "max": 40,
                    "description": "超卖阈值"
                },
                "overbought": {
                    "type": "number",
                    "default": 70,
                    "min": 60,
                    "max": 90,
                    "description": "超买阈值"
                }
            }
        },
        {
            "name": "MACD",
            "display_name": "MACD交叉策略",
            "description": "基于MACD指标的金叉死叉策略。当MACD线上穿信号线时买入，下穿时卖出。适合中长期趋势。",
            "class_name": "MACDStrategy",
            "params": {
                "fast_period": {
                    "type": "number",
                    "default": 12,
                    "min": 1,
                    "max": 50,
                    "description": "快速EMA周期"
                },
                "slow_period": {
                    "type": "number",
                    "default": 26,
                    "min": 1,
                    "max": 100,
                    "description": "慢速EMA周期"
                },
                "signal_period": {
                    "type": "number",
                    "default": 9,
                    "min": 1,
                    "max": 30,
                    "description": "信号线周期"
                }
            }
        },
        {
            "name": "Bollinger",
            "display_name": "布林带突破策略",
            "description": "基于布林带的价格突破策略。当价格触及下轨时买入，触及上轨时卖出。适合波动较大的市场。",
            "class_name": "BollingerStrategy",
            "params": {
                "period": {
                    "type": "number",
                    "default": 20,
                    "min": 5,
                    "max": 50,
                    "description": "布林带周期"
                },
                "std_dev": {
                    "type": "number",
                    "default": 2.0,
                    "min": 1.0,
                    "max": 3.0,
                    "step": 0.1,
                    "description": "标准差倍数"
                }
            }
        },
        {
            "name": "Momentum",
            "display_name": "动量策略",
            "description": "基于价格动量和RSI的组合策略。结合价格趋势和超买超卖指标，适合多种市场环境。",
            "class_name": "MomentumStrategy",
            "params": {
                "rsi_period": {
                    "type": "number",
                    "default": 14,
                    "min": 1,
                    "max": 50,
                    "description": "RSI周期"
                },
                "ema_period": {
                    "type": "number",
                    "default": 20,
                    "min": 1,
                    "max": 100,
                    "description": "EMA周期"
                },
                "rsi_oversold": {
                    "type": "number",
                    "default": 40,
                    "min": 20,
                    "max": 50,
                    "description": "RSI超卖阈值"
                },
                "rsi_overbought": {
                    "type": "number",
                    "default": 60,
                    "min": 50,
                    "max": 80,
                    "description": "RSI超买阈值"
                }
            }
        }
    ]
    
    return {
        "success": True,
        "strategies": strategies
    }


@router.get("/{strategy_name}")
async def get_strategy_info(strategy_name: str) -> Dict[str, Any]:
    """
    获取策略详细信息
    
    Args:
        strategy_name: 策略名称
        
    Returns:
        策略信息
    """
    strategies_response = await get_strategies()
    strategies = strategies_response["strategies"]
    
    strategy = next((s for s in strategies if s["name"] == strategy_name), None)
    
    if not strategy:
        raise HTTPException(status_code=404, detail=f"策略 {strategy_name} 不存在")
    
    return {
        "success": True,
        "strategy": strategy
    }


@router.post("/create")
async def create_strategy(request: Dict[str, Any]) -> Dict[str, Any]:
    """
    创建策略实例（用于测试）
    
    Args:
        request: 包含策略名称和参数
        
    Returns:
        策略实例信息
    """
    strategy_name = request.get("name")
    params = request.get("params", {})
    
    try:
        strategy_map = {
            "SimpleMA": SimpleMAStrategy,
            "RSI": RSIStrategy,
            "MACD": MACDStrategy,
            "Bollinger": BollingerStrategy,
            "EMA": EMAStrategy,
            "Momentum": MomentumStrategy
        }
        
        if strategy_name not in strategy_map:
            raise HTTPException(status_code=400, detail=f"不支持的策略: {strategy_name}")
        
        strategy_class = strategy_map[strategy_name]
        strategy = strategy_class(params=params)
        return {
            "success": True,
            "strategy": {
                "name": strategy.name,
                "params": strategy.get_params()
            }
        }
    except Exception as e:
        logger.error(f"创建策略失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

