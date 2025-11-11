"""
交易所API接口
提供交易所连接、行情数据等功能
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config, get_config_value
from core.utils.logger import get_logger
from core.exchange.binance import BinanceExchange
from core.data.fetcher import DataFetcher

router: APIRouter = APIRouter()
logger = get_logger('exchange_api')

# 全局交易所实例（可以改为连接池）
_exchange_instance: Optional[BinanceExchange] = None
_data_fetcher: Optional[DataFetcher] = None


def get_exchange() -> BinanceExchange:
    """获取交易所实例"""
    global _exchange_instance, _data_fetcher
    
    if _exchange_instance is None:
        try:
            config = load_config()
            exchange_config = get_config_value(config, 'exchange', {})
            
            _exchange_instance = BinanceExchange(
                api_key=exchange_config.get('api_key', ''),
                api_secret=exchange_config.get('api_secret', ''),
                sandbox=exchange_config.get('sandbox', True),
                rate_limit=exchange_config.get('rate_limit', True),
                timeout=exchange_config.get('timeout', 30000)
            )
            
            _data_fetcher = DataFetcher(_exchange_instance)
        except Exception as e:
            logger.error(f"初始化交易所失败: {e}")
            raise HTTPException(status_code=500, detail=f"初始化交易所失败: {str(e)}")
    
    return _exchange_instance


@router.get("/status")
async def get_exchange_status() -> Dict[str, Any]:
    """
    获取交易所连接状态
    
    Returns:
        连接状态信息
    """
    try:
        exchange = get_exchange()
        return {
            "success": True,
            "connected": exchange.exchange is not None,
            "sandbox": exchange.sandbox,
            "exchange_name": "Binance"
        }
    except Exception as e:
        logger.error(f"获取交易所状态失败: {e}")
        return {
            "success": False,
            "connected": False,
            "error": str(e)
        }


@router.get("/ticker/{symbol}")
async def get_ticker(symbol: str) -> Dict[str, Any]:
    """
    获取交易对行情
    
    Args:
        symbol: 交易对，如 BTC/USDT
        
    Returns:
        行情信息
    """
    try:
        data_fetcher = _data_fetcher or DataFetcher(get_exchange())
        ticker = data_fetcher.get_ticker(symbol)
        return {
            "success": True,
            "ticker": ticker
        }
    except Exception as e:
        logger.error(f"获取行情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/balance")
async def get_balance() -> Dict[str, Any]:
    """
    获取账户余额
    
    Returns:
        余额信息
    """
    try:
        exchange = get_exchange()
        balance = exchange.get_balance()
        return {
            "success": True,
            "balance": balance
        }
    except Exception as e:
        logger.error(f"获取余额失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ohlcv/{symbol}")
async def get_ohlcv(
    symbol: str,
    timeframe: str = "1h",
    limit: int = 100
) -> Dict[str, Any]:
    """
    获取K线数据
    
    Args:
        symbol: 交易对
        timeframe: 时间周期
        limit: 返回数量
        
    Returns:
        K线数据
    """
    try:
        data_fetcher = _data_fetcher or DataFetcher(get_exchange())
        df = data_fetcher.get_ohlcv(symbol, timeframe, limit=limit)
        
        # 转换为列表格式
        ohlcv_data = []
        for idx, row in df.iterrows():
            ohlcv_data.append({
                "timestamp": idx.isoformat() if hasattr(idx, 'isoformat') else str(idx),
                "open": float(row['open']),
                "high": float(row['high']),
                "low": float(row['low']),
                "close": float(row['close']),
                "volume": float(row['volume'])
            })
        
        return {
            "success": True,
            "symbol": symbol,
            "timeframe": timeframe,
            "data": ohlcv_data
        }
    except Exception as e:
        logger.error(f"获取K线数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

