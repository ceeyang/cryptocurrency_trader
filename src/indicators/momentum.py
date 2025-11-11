"""
动量指标
包括RSI, MACD, Stochastic等
"""
import pandas as pd
import pandas_ta as ta
from typing import Optional
from .base import Indicator


class RSI(Indicator):
    """
    相对强弱指标（Relative Strength Index）
    """
    
    def __init__(self, period: int = 14, column: str = 'close'):
        """
        初始化RSI指标
        
        Args:
            period: 周期，默认14
            column: 计算列，默认为'close'
        """
        self.period: int = period
        self.column: str = column
    
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算RSI值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            RSI值Series，范围0-100
        """
        self.validate_data(data, [self.column])
        return ta.rsi(data[self.column], length=self.period)


class MACD(Indicator):
    """
    移动平均收敛散度指标（Moving Average Convergence Divergence）
    """
    
    def __init__(self, fast_period: int = 12, slow_period: int = 26, 
                 signal_period: int = 9, column: str = 'close'):
        """
        初始化MACD指标
        
        Args:
            fast_period: 快速EMA周期，默认12
            slow_period: 慢速EMA周期，默认26
            signal_period: 信号线周期，默认9
            column: 计算列，默认为'close'
        """
        self.fast_period: int = fast_period
        self.slow_period: int = slow_period
        self.signal_period: int = signal_period
        self.column: str = column
    
    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        计算MACD值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            DataFrame，包含'macd', 'signal', 'histogram'三列
        """
        self.validate_data(data, [self.column])
        macd_data: pd.DataFrame = ta.macd(
            data[self.column],
            fast=self.fast_period,
            slow=self.slow_period,
            signal=self.signal_period
        )
        return macd_data


class Stochastic(Indicator):
    """
    随机指标（Stochastic Oscillator）
    """
    
    def __init__(self, k_period: int = 14, d_period: int = 3):
        """
        初始化Stochastic指标
        
        Args:
            k_period: %K周期，默认14
            d_period: %D周期，默认3
        """
        self.k_period: int = k_period
        self.d_period: int = d_period
    
    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        计算Stochastic值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            DataFrame，包含'stoch_k', 'stoch_d'两列
        """
        self.validate_data(data, ['high', 'low', 'close'])
        stoch_data: pd.DataFrame = ta.stoch(
            data['high'],
            data['low'],
            data['close'],
            k=self.k_period,
            d=self.d_period
        )
        return stoch_data

