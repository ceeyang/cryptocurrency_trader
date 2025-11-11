"""
主程序入口
"""
import argparse
import sys
from pathlib import Path
from typing import Dict, Any

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config, get_config_value
from core.utils.logger import get_logger
from core.exchange.binance import BinanceExchange
from core.data.fetcher import DataFetcher
from core.strategy.simple_ma import SimpleMAStrategy
from core.backtest.engine import BacktestEngine
from core.backtest.analyzer import BacktestAnalyzer


def run_backtest(config: Dict[str, Any]) -> None:
    """
    运行回测
    
    Args:
        config: 配置字典
    """
    logger = get_logger('backtest')
    logger.info("="*50)
    logger.info("开始回测模式")
    logger.info("="*50)
    
    # 获取配置
    symbol: str = get_config_value(config, 'trading.symbol', 'BTC/USDT')
    timeframe: str = get_config_value(config, 'trading.timeframe', '1h')
    initial_capital: float = float(get_config_value(config, 'trading.initial_capital', 10000))
    commission: float = float(get_config_value(config, 'backtest.commission', 0.001))
    stop_loss: float = float(get_config_value(config, 'risk.stop_loss', 0.02))
    take_profit: float = float(get_config_value(config, 'risk.take_profit', 0.05))
    
    # 策略参数
    strategy_params: Dict[str, Any] = get_config_value(config, 'strategy.params', {})
    
    # 回测日期
    start_date: str = get_config_value(config, 'backtest.start_date', '2024-01-01')
    end_date: str = get_config_value(config, 'backtest.end_date', '2024-12-31')
    
    # 初始化交易所（用于获取数据）
    exchange_config: Dict[str, Any] = get_config_value(config, 'exchange', {})
    exchange = BinanceExchange(
        api_key=exchange_config.get('api_key', ''),
        api_secret=exchange_config.get('api_secret', ''),
        sandbox=exchange_config.get('sandbox', True),
        rate_limit=exchange_config.get('rate_limit', True),
        timeout=exchange_config.get('timeout', 30000)
    )
    
    # 获取历史数据
    logger.info(f"获取历史数据: {symbol}, {timeframe}, {start_date} 至 {end_date}")
    data_fetcher = DataFetcher(exchange)
    data = data_fetcher.get_historical_data(
        symbol=symbol,
        timeframe=timeframe,
        start_date=start_date,
        end_date=end_date
    )
    
    if data.empty:
        logger.error("未获取到历史数据，请检查配置和网络连接")
        return
    
    logger.info(f"成功获取 {len(data)} 条历史数据")
    
    # 初始化策略
    strategy = SimpleMAStrategy(params=strategy_params)
    logger.info(f"使用策略: {strategy.name}, 参数: {strategy.get_params()}")
    
    # 运行回测
    backtest_engine = BacktestEngine(
        strategy=strategy,
        initial_capital=initial_capital,
        commission=commission,
        stop_loss_percent=stop_loss,
        take_profit_percent=take_profit
    )
    
    results = backtest_engine.run(data, symbol)
    
    # 分析结果
    analyzer = BacktestAnalyzer()
    analyzer.print_report(results)
    
    logger.info("回测完成")


def run_live_trading(config: Dict[str, Any]) -> None:
    """
    运行实盘交易（谨慎使用）
    
    Args:
        config: 配置字典
    """
    logger = get_logger('live_trading')
    logger.warning("="*50)
    logger.warning("实盘交易模式 - 请确保已充分测试！")
    logger.warning("="*50)
    
    # 获取配置
    exchange_config: Dict[str, Any] = get_config_value(config, 'exchange', {})
    sandbox: bool = exchange_config.get('sandbox', True)
    
    if not sandbox:
        logger.error("实盘交易需要在配置中设置 sandbox: false，并确保已充分测试！")
        logger.error("为了安全，当前代码不支持实盘交易，请手动启用。")
        return
    
    logger.info("实盘交易功能待实现...")


def main():
    """
    主函数
    """
    parser = argparse.ArgumentParser(description='加密货币量化交易机器人')
    parser.add_argument(
        '--mode',
        type=str,
        choices=['backtest', 'live'],
        default='backtest',
        help='运行模式: backtest(回测) 或 live(实盘)'
    )
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='配置文件路径（可选）'
    )
    
    args = parser.parse_args()
    
    # 加载配置
    try:
        config = load_config(args.config)
    except Exception as e:
        print(f"加载配置失败: {e}")
        sys.exit(1)
    
    # 获取日志配置
    log_config: Dict[str, Any] = get_config_value(config, 'logging', {})
    log_level: str = log_config.get('level', 'INFO')
    # 日志文件路径，如果是相对路径则相对于core目录
    log_file: str = log_config.get('file', 'logs/trader.log')
    if not Path(log_file).is_absolute():
        # 转换为绝对路径（相对于core目录）
        core_dir: Path = Path(__file__).parent
        log_file = str(core_dir / log_file)
    
    # 初始化日志
    logger = get_logger('main', log_level=log_level, log_file=log_file)
    
    try:
        if args.mode == 'backtest':
            run_backtest(config)
        elif args.mode == 'live':
            run_live_trading(config)
        else:
            logger.error(f"未知的运行模式: {args.mode}")
            sys.exit(1)
    except KeyboardInterrupt:
        logger.info("用户中断程序")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"程序运行出错: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

