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
            "description": "基于快速和慢速移动平均线交叉的策略。当快速均线上穿慢速均线时买入，下穿时卖出。",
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
        if strategy_name == "SimpleMA":
            strategy = SimpleMAStrategy(params=params)
            return {
                "success": True,
                "strategy": {
                    "name": strategy.name,
                    "params": strategy.get_params()
                }
            }
        else:
            raise HTTPException(status_code=400, detail=f"不支持的策略: {strategy_name}")
    except Exception as e:
        logger.error(f"创建策略失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

