"""
简单移动平均策略
当快速均线上穿慢速均线时买入，下穿时卖出
"""
import pandas as pd
from typing import Dict, Any
from .base import BaseStrategy, Signal
from ..indicators import MA


class SimpleMAStrategy(BaseStrategy):
    """
    简单移动平均策略
    
    策略逻辑:
    - 当快速MA上穿慢速MA时，产生买入信号
    - 当快速MA下穿慢速MA时，产生卖出信号
    - 其他情况持有
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化简单MA策略
        
        Args:
            params: 策略参数，包含:
                - fast_period: 快速均线周期，默认10
                - slow_period: 慢速均线周期，默认30
        """
        default_params: Dict[str, Any] = {
            'fast_period': 10,
            'slow_period': 30
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
        
        # 初始化指标
        self.fast_ma: MA = MA(period=self.params['fast_period'])
        self.slow_ma: MA = MA(period=self.params['slow_period'])
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算MA指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含MA指标的DataFrame
        """
        df: pd.DataFrame = data.copy()
        
        # 计算快速和慢速MA
        df['ma_fast'] = self.fast_ma.calculate(df)
        df['ma_slow'] = self.slow_ma.calculate(df)
        
        return df
    
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和MA指标的DataFrame
            
        Returns:
            交易信号
        """
        # 确保数据包含必需的指标
        if 'ma_fast' not in data.columns or 'ma_slow' not in data.columns:
            data = self.prepare_data(data)
        
        # 获取最新的数据点
        if len(data) < 2:
            return Signal.HOLD
        
        # 获取最后两个数据点
        current: pd.Series = data.iloc[-1]
        previous: pd.Series = data.iloc[-2]
        
        # 检查是否有NaN值
        if pd.isna(current['ma_fast']) or pd.isna(current['ma_slow']) or \
           pd.isna(previous['ma_fast']) or pd.isna(previous['ma_slow']):
            return Signal.HOLD
        
        # 判断均线交叉
        # 快速MA上穿慢速MA -> 买入信号
        if previous['ma_fast'] <= previous['ma_slow'] and \
           current['ma_fast'] > current['ma_slow']:
            self.logger.info(f"检测到买入信号: MA{self.params['fast_period']}上穿MA{self.params['slow_period']}")
            return Signal.BUY
        
        # 快速MA下穿慢速MA -> 卖出信号
        elif previous['ma_fast'] >= previous['ma_slow'] and \
             current['ma_fast'] < current['ma_slow']:
            self.logger.info(f"检测到卖出信号: MA{self.params['fast_period']}下穿MA{self.params['slow_period']}")
            return Signal.SELL
        
        # 其他情况持有
        return Signal.HOLD

