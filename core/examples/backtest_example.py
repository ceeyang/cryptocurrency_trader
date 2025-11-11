"""
回测示例
演示如何使用回测系统
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config
from core.utils.logger import get_logger
from core.exchange.binance import BinanceExchange
from core.data.fetcher import DataFetcher
from core.strategy.simple_ma import SimpleMAStrategy
from core.backtest.engine import BacktestEngine
from core.backtest.analyzer import BacktestAnalyzer


def main():
    """
    运行回测示例
    """
    # 初始化日志
    logger = get_logger('example')
    
    # 加载配置
    try:
        config = load_config()
    except Exception as e:
        logger.error(f"加载配置失败: {e}")
        return
    
    # 获取配置参数
    symbol = config['trading']['symbol']
    timeframe = config['trading']['timeframe']
    initial_capital = config['trading']['initial_capital']
    
    # 初始化交易所（用于获取数据）
    exchange_config = config['exchange']
    exchange = BinanceExchange(
        api_key=exchange_config.get('api_key', ''),
        api_secret=exchange_config.get('api_secret', ''),
        sandbox=exchange_config.get('sandbox', True)
    )
    
    # 获取历史数据
    logger.info(f"获取历史数据: {symbol}, {timeframe}")
    data_fetcher = DataFetcher(exchange)
    data = data_fetcher.get_historical_data(
        symbol=symbol,
        timeframe=timeframe,
        start_date='2024-01-01',
        end_date='2024-12-31'
    )
    
    if data.empty:
        logger.error("未获取到历史数据")
        return
    
    logger.info(f"成功获取 {len(data)} 条历史数据")
    
    # 初始化策略
    strategy_params = config['strategy']['params']
    strategy = SimpleMAStrategy(params=strategy_params)
    
    # 运行回测
    backtest_engine = BacktestEngine(
        strategy=strategy,
        initial_capital=initial_capital,
        commission=config['backtest']['commission'],
        stop_loss_percent=config['risk']['stop_loss'],
        take_profit_percent=config['risk']['take_profit']
    )
    
    results = backtest_engine.run(data, symbol)
    
    # 分析并打印结果
    analyzer = BacktestAnalyzer()
    analyzer.print_report(results)


if __name__ == '__main__':
    main()

