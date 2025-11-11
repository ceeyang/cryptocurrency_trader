"""
EMA双均线策略
基于快速和慢速指数移动平均线交叉的策略
"""
import pandas as pd
from typing import Dict, Any
from .base import BaseStrategy, Signal
from ..indicators.trend import EMA


class EMAStrategy(BaseStrategy):
    """
    EMA双均线策略
    
    策略逻辑:
    - 当快速EMA上穿慢速EMA时，产生买入信号
    - 当快速EMA下穿慢速EMA时，产生卖出信号
    - 其他情况持有
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化EMA策略
        
        Args:
            params: 策略参数，包含:
                - fast_period: 快速EMA周期，默认12
                - slow_period: 慢速EMA周期，默认26
        """
        default_params: Dict[str, Any] = {
            'fast_period': 12,
            'slow_period': 26
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
        
        # 初始化指标
        self.fast_ema: EMA = EMA(period=self.params['fast_period'])
        self.slow_ema: EMA = EMA(period=self.params['slow_period'])
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算EMA指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含EMA指标的DataFrame
        """
        df: pd.DataFrame = data.copy()
        
        # 计算快速和慢速EMA
        df['ema_fast'] = self.fast_ema.calculate(df)
        df['ema_slow'] = self.slow_ema.calculate(df)
        
        return df
    
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和EMA指标的DataFrame
            
        Returns:
            交易信号
        """
        # 确保数据包含必需的指标
        if 'ema_fast' not in data.columns or 'ema_slow' not in data.columns:
            data = self.prepare_data(data)
        
        # 获取最新的数据点
        if len(data) < 2:
            return Signal.HOLD
        
        # 获取最后两个数据点
        current: pd.Series = data.iloc[-1]
        previous: pd.Series = data.iloc[-2]
        
        # 检查是否有NaN值
        if pd.isna(current['ema_fast']) or pd.isna(current['ema_slow']) or \
           pd.isna(previous['ema_fast']) or pd.isna(previous['ema_slow']):
            return Signal.HOLD
        
        # 快速EMA上穿慢速EMA -> 买入信号
        if previous['ema_fast'] <= previous['ema_slow'] and \
           current['ema_fast'] > current['ema_slow']:
            self.logger.info(f"检测到买入信号: EMA{self.params['fast_period']}上穿EMA{self.params['slow_period']}")
            return Signal.BUY
        
        # 快速EMA下穿慢速EMA -> 卖出信号
        elif previous['ema_fast'] >= previous['ema_slow'] and \
             current['ema_fast'] < current['ema_slow']:
            self.logger.info(f"检测到卖出信号: EMA{self.params['fast_period']}下穿EMA{self.params['slow_period']}")
            return Signal.SELL
        
        # 其他情况持有
        return Signal.HOLD

