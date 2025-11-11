"""
趋势指标
包括移动平均线（MA, EMA, SMA等）
"""
import pandas as pd
import pandas_ta as ta
from typing import Optional
from .base import Indicator


class MA(Indicator):
    """
    简单移动平均线（Simple Moving Average）
    """
    
    def __init__(self, period: int = 20, column: str = 'close'):
        """
        初始化MA指标
        
        Args:
            period: 周期
            column: 计算列，默认为'close'
        """
        self.period: int = period
        self.column: str = column
    
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算MA值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            MA值Series
        """
        self.validate_data(data, [self.column])
        return data[self.column].rolling(window=self.period).mean()


class EMA(Indicator):
    """
    指数移动平均线（Exponential Moving Average）
    """
    
    def __init__(self, period: int = 20, column: str = 'close'):
        """
        初始化EMA指标
        
        Args:
            period: 周期
            column: 计算列，默认为'close'
        """
        self.period: int = period
        self.column: str = column
    
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算EMA值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            EMA值Series
        """
        self.validate_data(data, [self.column])
        return data[self.column].ewm(span=self.period, adjust=False).mean()


class SMA(Indicator):
    """
    简单移动平均线（Simple Moving Average）
    与MA相同，提供别名
    """
    
    def __init__(self, period: int = 20, column: str = 'close'):
        """
        初始化SMA指标
        
        Args:
            period: 周期
            column: 计算列，默认为'close'
        """
        self.period: int = period
        self.column: str = column
    
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算SMA值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            SMA值Series
        """
        self.validate_data(data, [self.column])
        return data[self.column].rolling(window=self.period).mean()

