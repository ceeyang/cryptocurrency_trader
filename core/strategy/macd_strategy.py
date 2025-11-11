"""
MACD策略
基于MACD指标的金叉死叉策略
"""
import pandas as pd
from typing import Dict, Any
from .base import BaseStrategy, Signal
from ..indicators.momentum import MACD


class MACDStrategy(BaseStrategy):
    """
    MACD策略
    
    策略逻辑:
    - 当MACD线上穿信号线时，产生买入信号
    - 当MACD线下穿信号线时，产生卖出信号
    - 其他情况持有
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化MACD策略
        
        Args:
            params: 策略参数，包含:
                - fast_period: 快速EMA周期，默认12
                - slow_period: 慢速EMA周期，默认26
                - signal_period: 信号线周期，默认9
        """
        default_params: Dict[str, Any] = {
            'fast_period': 12,
            'slow_period': 26,
            'signal_period': 9
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
        
        # 初始化指标
        self.macd: MACD = MACD(
            fast_period=self.params['fast_period'],
            slow_period=self.params['slow_period'],
            signal_period=self.params['signal_period']
        )
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算MACD指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含MACD指标的DataFrame
        """
        df: pd.DataFrame = data.copy()
        
        # 计算MACD
        macd_data: pd.DataFrame = self.macd.calculate(df)
        df = pd.concat([df, macd_data], axis=1)
        
        return df
    
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和MACD指标的DataFrame
            
        Returns:
            交易信号
        """
        # 确保数据包含必需的指标
        if 'MACD_12_26_9' not in data.columns or 'MACDs_12_26_9' not in data.columns:
            data = self.prepare_data(data)
        
        # 获取最新的数据点
        if len(data) < 2:
            return Signal.HOLD
        
        # 获取最后两个数据点
        current: pd.Series = data.iloc[-1]
        previous: pd.Series = data.iloc[-2]
        
        # 检查是否有NaN值
        macd_col = 'MACD_12_26_9'
        signal_col = 'MACDs_12_26_9'
        
        if pd.isna(current[macd_col]) or pd.isna(current[signal_col]) or \
           pd.isna(previous[macd_col]) or pd.isna(previous[signal_col]):
            return Signal.HOLD
        
        # MACD线上穿信号线 -> 买入信号
        if previous[macd_col] <= previous[signal_col] and \
           current[macd_col] > current[signal_col]:
            self.logger.info(f"检测到买入信号: MACD上穿信号线")
            return Signal.BUY
        
        # MACD线下穿信号线 -> 卖出信号
        elif previous[macd_col] >= previous[signal_col] and \
             current[macd_col] < current[signal_col]:
            self.logger.info(f"检测到卖出信号: MACD下穿信号线")
            return Signal.SELL
        
        # 其他情况持有
        return Signal.HOLD

