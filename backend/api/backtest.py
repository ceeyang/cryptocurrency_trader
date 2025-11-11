"""
回测API接口
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config, get_config_value
from core.utils.logger import get_logger
from core.utils.timeframes import is_valid_timeframe
from core.exchange.binance import BinanceExchange
from core.data.fetcher import DataFetcher
from core.strategy.simple_ma import SimpleMAStrategy
from core.strategy.rsi_strategy import RSIStrategy
from core.strategy.macd_strategy import MACDStrategy
from core.strategy.bollinger_strategy import BollingerStrategy
from core.strategy.ema_strategy import EMAStrategy
from core.strategy.momentum_strategy import MomentumStrategy
from core.backtest.engine import BacktestEngine
from core.backtest.analyzer import BacktestAnalyzer

router: APIRouter = APIRouter()
logger = get_logger('backtest_api')


class BacktestRequest(BaseModel):
    """回测请求模型"""
    symbol: str = "BTC/USDT"
    timeframe: str = "1h"  # 支持: 1m, 5m, 15m, 30m, 1h, 4h, 1d, 1w
    start_date: str = "2024-01-01"
    end_date: str = "2024-12-31"
    initial_capital: float = 10000.0  # 回测使用的资金（与仓位管理无关）
    commission: float = 0.001
    stop_loss: float = 0.02
    take_profit: float = 0.05
    strategy_name: str = "SimpleMA"
    strategy_params: Dict[str, Any] = {}
    position_size_percent: Optional[float] = None  # 开仓比例（0.2 = 20%），如果为None则从配置读取
    leverage: Optional[float] = None  # 杠杆倍数（1.0 = 无杠杆），如果为None则从配置读取


class BacktestResponse(BaseModel):
    """回测响应模型"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@router.post("/run", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest) -> BacktestResponse:
    """
    运行回测
    
    Args:
        request: 回测请求参数
        
    Returns:
        回测结果
    """
    try:
        logger.info(f"收到回测请求: {request.dict()}")
        
        # 验证时间周期
        if not is_valid_timeframe(request.timeframe):
            raise HTTPException(
                status_code=400, 
                detail=f"不支持的时间周期: {request.timeframe}。支持的时间周期: 1m, 5m, 15m, 30m, 1h, 4h, 1d, 1w"
            )
        
        # 初始化交易所
        exchange = BinanceExchange(
            api_key='',
            api_secret='',
            sandbox=True,
            rate_limit=True,
            timeout=30000
        )
        
        # 获取历史数据
        logger.info(f"获取历史数据: {request.symbol}, {request.timeframe}")
        data_fetcher = DataFetcher(exchange)
        data = data_fetcher.get_historical_data(
            symbol=request.symbol,
            timeframe=request.timeframe,
            start_date=request.start_date,
            end_date=request.end_date
        )
        
        if data.empty:
            raise HTTPException(status_code=400, detail="未获取到历史数据")
        
        logger.info(f"成功获取 {len(data)} 条历史数据")
        
        # 创建策略实例
        strategy_map = {
            "SimpleMA": SimpleMAStrategy,
            "RSI": RSIStrategy,
            "MACD": MACDStrategy,
            "Bollinger": BollingerStrategy,
            "EMA": EMAStrategy,
            "Momentum": MomentumStrategy
        }
        
        if request.strategy_name not in strategy_map:
            raise HTTPException(status_code=400, detail=f"不支持的策略: {request.strategy_name}")
        
        strategy_class = strategy_map[request.strategy_name]
        strategy = strategy_class(params=request.strategy_params)
        
        # 从配置管理加载回测默认配置
        config = load_config()
        backtest_config = config.get("backtest", {})
        
        # 确定开仓比例和杠杆倍数（优先使用请求中的值，否则使用配置中的默认值）
        position_size_percent = request.position_size_percent
        if position_size_percent is None:
            position_size_percent = backtest_config.get("position_size_percent", 0.2)
        
        leverage = request.leverage
        if leverage is None:
            leverage = backtest_config.get("leverage", 1.0)
        
        logger.info(f"回测配置: 初始资金={request.initial_capital}, 开仓比例={position_size_percent}, 杠杆={leverage}")
        
        # 运行回测（使用请求中的初始资金，与仓位管理无关）
        backtest_engine = BacktestEngine(
            strategy=strategy,
            initial_capital=request.initial_capital,  # 使用表单中填写的资金
            commission=request.commission,
            stop_loss_percent=request.stop_loss,
            take_profit_percent=request.take_profit,
            position_size_percent=position_size_percent,
            leverage=leverage
        )
        
        results = backtest_engine.run(data, request.symbol)
        
        # 分析结果
        analyzer = BacktestAnalyzer()
        analysis = analyzer.analyze(results)
        
        # 格式化原始数据为OHLCV格式（用于TradingView图表）
        ohlcv_data = []
        for _, row in data.iterrows():
            timestamp = row.name if hasattr(row, 'name') else datetime.now()
            ohlcv_data.append({
                "timestamp": timestamp.isoformat() if isinstance(timestamp, datetime) else str(timestamp),
                "open": float(row['open']),
                "high": float(row['high']),
                "low": float(row['low']),
                "close": float(row['close']),
                "volume": float(row['volume']) if 'volume' in row else 0.0
            })
        
        # 格式化结果，便于前端展示
        formatted_results = {
            "summary": results,
            "analysis": analysis,
            "equity_curve": [
                {
                    "timestamp": e["timestamp"].isoformat() if isinstance(e["timestamp"], datetime) else str(e["timestamp"]),
                    "equity": e["equity"],
                    "price": e["price"]
                }
                for e in results.get("equity_curve", [])
            ],
            "trades": [
                {
                    "timestamp": t["timestamp"].isoformat() if isinstance(t["timestamp"], datetime) else str(t["timestamp"]),
                    "symbol": t["symbol"],
                    "side": t["side"],
                    "price": t["price"],
                    "amount": t["amount"],
                    "value": t["value"],
                    "pnl": t.get("pnl", 0),
                    "pnl_percent": t.get("pnl_percent", 0)
                }
                for t in results.get("trades", [])
            ],
            "ohlcv_data": ohlcv_data
        }
        
        logger.info("回测完成")
        
        return BacktestResponse(
            success=True,
            message="回测完成",
            results=formatted_results
        )
        
    except Exception as e:
        logger.error(f"回测失败: {e}", exc_info=True)
        return BacktestResponse(
            success=False,
            message="回测失败",
            error=str(e)
        )


@router.get("/strategies")
async def get_strategies() -> Dict[str, Any]:
    """
    获取可用策略列表
    
    Returns:
        策略列表
    """
    return {
        "strategies": [
            {
                "name": "SimpleMA",
                "display_name": "简单移动平均策略",
                "description": "基于快速和慢速移动平均线交叉的策略",
                "params": {
                    "fast_period": {
                        "type": "number",
                        "default": 10,
                        "description": "快速均线周期"
                    },
                    "slow_period": {
                        "type": "number",
                        "default": 30,
                        "description": "慢速均线周期"
                    }
                }
            }
        ]
    }


@router.get("/timeframes")
async def get_timeframes() -> Dict[str, Any]:
    """
    获取支持的时间周期列表
    
    Returns:
        时间周期列表
    """
    from core.utils.timeframes import get_all_timeframes
    
    return {
        "success": True,
        "timeframes": get_all_timeframes()
    }

