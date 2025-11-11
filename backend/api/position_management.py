"""
仓位管理API接口
用于管理多币种资金分配、开仓比例、杠杆倍数等
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import sys
import json
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.logger import get_logger

router: APIRouter = APIRouter()
logger = get_logger('position_management_api')

# 仓位管理配置文件路径
POSITION_CONFIG_FILE: Path = project_root / 'core' / 'config' / 'position_management.json'


class SymbolAllocationRequest(BaseModel):
    """币种资金分配请求模型"""
    symbol: str  # 交易对，如 BTC/USDT
    allocation_percent: float  # 资金分配比例（0.2 = 20%）


class PositionManagementRequest(BaseModel):
    """仓位管理配置请求模型"""
    total_capital: float  # 总资金
    symbols: List[SymbolAllocationRequest]  # 币种分配列表
    default_position_size_percent: float = 0.2  # 默认开仓比例（0.2 = 20%）
    leverage: float = 1.0  # 杠杆倍数（1.0 = 无杠杆）


def load_position_config() -> Dict[str, Any]:
    """
    加载仓位管理配置
    
    Returns:
        仓位管理配置字典
    """
    if not POSITION_CONFIG_FILE.exists():
        # 返回默认配置
        return {
            "total_capital": 10000.0,
            "symbols": [],
            "default_position_size_percent": 0.2,
            "leverage": 1.0,
            "updated_at": datetime.now().isoformat()
        }
    
    try:
        with open(POSITION_CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
            return config
    except Exception as e:
        logger.error(f"加载仓位管理配置失败: {e}")
        return {
            "total_capital": 10000.0,
            "symbols": [],
            "default_position_size_percent": 0.2,
            "leverage": 1.0,
            "updated_at": datetime.now().isoformat()
        }


def save_position_config(config: Dict[str, Any]) -> bool:
    """
    保存仓位管理配置
    
    Args:
        config: 仓位管理配置字典
        
    Returns:
        是否保存成功
    """
    try:
        # 确保目录存在
        POSITION_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        # 添加更新时间
        config["updated_at"] = datetime.now().isoformat()
        
        with open(POSITION_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"保存仓位管理配置失败: {e}")
        return False


@router.get("/")
async def get_position_management() -> Dict[str, Any]:
    """
    获取仓位管理配置
    
    Returns:
        仓位管理配置
    """
    config = load_position_config()
    return {
        "success": True,
        "config": config
    }


@router.put("/")
async def update_position_management(request: PositionManagementRequest) -> Dict[str, Any]:
    """
    更新仓位管理配置
    
    Args:
        request: 仓位管理配置请求
        
    Returns:
        更新后的配置
    """
    # 验证总分配比例不超过100%
    total_allocation = sum(s.allocation_percent for s in request.symbols)
    if total_allocation > 1.0:
        raise HTTPException(
            status_code=400,
            detail=f"总分配比例不能超过100%，当前为 {total_allocation * 100:.2f}%"
        )
    
    # 验证开仓比例
    if request.default_position_size_percent <= 0 or request.default_position_size_percent > 1.0:
        raise HTTPException(
            status_code=400,
            detail="开仓比例必须在 0 到 1 之间"
        )
    
    # 验证杠杆倍数
    if request.leverage < 1.0 or request.leverage > 100.0:
        raise HTTPException(
            status_code=400,
            detail="杠杆倍数必须在 1.0 到 100.0 之间"
        )
    
    # 构建配置
    config = {
        "total_capital": request.total_capital,
        "symbols": [
            {
                "symbol": s.symbol,
                "allocation_percent": s.allocation_percent,
                "allocated_capital": request.total_capital * s.allocation_percent
            }
            for s in request.symbols
        ],
        "default_position_size_percent": request.default_position_size_percent,
        "leverage": request.leverage
    }
    
    if save_position_config(config):
        return {
            "success": True,
            "message": "仓位管理配置更新成功",
            "config": config
        }
    else:
        raise HTTPException(status_code=500, detail="保存仓位管理配置失败")


@router.get("/symbol/{symbol}")
async def get_symbol_allocation(symbol: str) -> Dict[str, Any]:
    """
    获取指定币种的资金分配信息
    
    Args:
        symbol: 交易对
        
    Returns:
        币种分配信息
    """
    config = load_position_config()
    symbol_info = next(
        (s for s in config.get("symbols", []) if s.get("symbol") == symbol),
        None
    )
    
    if not symbol_info:
        raise HTTPException(status_code=404, detail=f"币种 {symbol} 未配置")
    
    # 计算每笔开仓金额
    allocated_capital = symbol_info.get("allocated_capital", 0)
    position_size_percent = config.get("default_position_size_percent", 0.2)
    position_size = allocated_capital * position_size_percent
    leverage = config.get("leverage", 1.0)
    
    return {
        "success": True,
        "symbol": symbol,
        "allocation": {
            "allocation_percent": symbol_info.get("allocation_percent", 0),
            "allocated_capital": allocated_capital,
            "position_size_percent": position_size_percent,
            "position_size": position_size,
            "leverage": leverage,
            "position_size_with_leverage": position_size * leverage
        }
    }


@router.post("/symbol")
async def add_symbol(request: SymbolAllocationRequest) -> Dict[str, Any]:
    """
    添加币种分配
    
    Args:
        request: 币种分配请求
        
    Returns:
        更新后的配置
    """
    config = load_position_config()
    symbols = config.get("symbols", [])
    
    # 检查币种是否已存在
    existing_symbol = next(
        (s for s in symbols if s.get("symbol") == request.symbol),
        None
    )
    if existing_symbol:
        raise HTTPException(status_code=400, detail=f"币种 {request.symbol} 已存在")
    
    # 检查总分配比例
    current_total = sum(s.get("allocation_percent", 0) for s in symbols)
    if current_total + request.allocation_percent > 1.0:
        raise HTTPException(
            status_code=400,
            detail=f"添加后总分配比例将超过100% (当前: {current_total * 100:.2f}%, 新增: {request.allocation_percent * 100:.2f}%)"
        )
    
    # 添加币种
    total_capital = config.get("total_capital", 10000.0)
    symbols.append({
        "symbol": request.symbol,
        "allocation_percent": request.allocation_percent,
        "allocated_capital": total_capital * request.allocation_percent
    })
    
    config["symbols"] = symbols
    
    if save_position_config(config):
        return {
            "success": True,
            "message": f"币种 {request.symbol} 添加成功",
            "config": config
        }
    else:
        raise HTTPException(status_code=500, detail="保存配置失败")


@router.delete("/symbol/{symbol}")
async def remove_symbol(symbol: str) -> Dict[str, Any]:
    """
    删除币种分配
    
    Args:
        symbol: 交易对
        
    Returns:
        更新后的配置
    """
    config = load_position_config()
    symbols = config.get("symbols", [])
    
    # 查找并删除币种
    symbol_index = next(
        (i for i, s in enumerate(symbols) if s.get("symbol") == symbol),
        None
    )
    
    if symbol_index is None:
        raise HTTPException(status_code=404, detail=f"币种 {symbol} 不存在")
    
    removed_symbol = symbols.pop(symbol_index)
    config["symbols"] = symbols
    
    if save_position_config(config):
        return {
            "success": True,
            "message": f"币种 {symbol} 删除成功",
            "removed_symbol": removed_symbol,
            "config": config
        }
    else:
        raise HTTPException(status_code=500, detail="保存配置失败")


@router.put("/symbol/{symbol}")
async def update_symbol_allocation(symbol: str, request: SymbolAllocationRequest) -> Dict[str, Any]:
    """
    更新币种分配比例
    
    Args:
        symbol: 交易对
        request: 币种分配请求
        
    Returns:
        更新后的配置
    """
    config = load_position_config()
    symbols = config.get("symbols", [])
    
    # 查找币种
    symbol_index = next(
        (i for i, s in enumerate(symbols) if s.get("symbol") == symbol),
        None
    )
    
    if symbol_index is None:
        raise HTTPException(status_code=404, detail=f"币种 {symbol} 不存在")
    
    # 检查总分配比例
    current_total = sum(s.get("allocation_percent", 0) for s in symbols)
    current_symbol_allocation = symbols[symbol_index].get("allocation_percent", 0)
    new_total = current_total - current_symbol_allocation + request.allocation_percent
    
    if new_total > 1.0:
        raise HTTPException(
            status_code=400,
            detail=f"更新后总分配比例将超过100% (当前: {current_total * 100:.2f}%, 更新后: {new_total * 100:.2f}%)"
        )
    
    # 更新币种分配
    total_capital = config.get("total_capital", 10000.0)
    symbols[symbol_index].update({
        "allocation_percent": request.allocation_percent,
        "allocated_capital": total_capital * request.allocation_percent
    })
    
    config["symbols"] = symbols
    
    if save_position_config(config):
        return {
            "success": True,
            "message": f"币种 {symbol} 分配更新成功",
            "config": config
        }
    else:
        raise HTTPException(status_code=500, detail="保存配置失败")

