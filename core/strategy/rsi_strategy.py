"""
RSI策略
基于相对强弱指标的超买超卖策略
"""
import pandas as pd
from typing import Dict, Any
from .base import BaseStrategy, Signal
from ..indicators.momentum import RSI


class RSIStrategy(BaseStrategy):
    """
    RSI策略
    
    策略逻辑:
    - 当RSI < 超卖阈值（默认30）时，产生买入信号
    - 当RSI > 超买阈值（默认70）时，产生卖出信号
    - 其他情况持有
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化RSI策略
        
        Args:
            params: 策略参数，包含:
                - period: RSI周期，默认14
                - oversold: 超卖阈值，默认30
                - overbought: 超买阈值，默认70
        """
        default_params: Dict[str, Any] = {
            'period': 14,
            'oversold': 30,
            'overbought': 70
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
        
        # 初始化指标
        self.rsi: RSI = RSI(period=self.params['period'])
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算RSI指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含RSI指标的DataFrame
        """
        df: pd.DataFrame = data.copy()
        
        # 计算RSI
        df['rsi'] = self.rsi.calculate(df)
        
        return df
    
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和RSI指标的DataFrame
            
        Returns:
            交易信号
        """
        # 确保数据包含必需的指标
        if 'rsi' not in data.columns:
            data = self.prepare_data(data)
        
        # 获取最新的数据点
        if len(data) == 0:
            return Signal.HOLD
        
        current: pd.Series = data.iloc[-1]
        
        # 检查是否有NaN值
        if pd.isna(current['rsi']):
            return Signal.HOLD
        
        rsi_value: float = current['rsi']
        
        # RSI < 超卖阈值 -> 买入信号
        if rsi_value < self.params['oversold']:
            self.logger.info(f"检测到买入信号: RSI={rsi_value:.2f} < {self.params['oversold']}")
            return Signal.BUY
        
        # RSI > 超买阈值 -> 卖出信号
        elif rsi_value > self.params['overbought']:
            self.logger.info(f"检测到卖出信号: RSI={rsi_value:.2f} > {self.params['overbought']}")
            return Signal.SELL
        
        # 其他情况持有
        return Signal.HOLD

