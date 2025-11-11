"""
波动率指标
包括Bollinger Bands, ATR等
"""
import pandas as pd
import pandas_ta as ta
from typing import Optional
from .base import Indicator


class BollingerBands(Indicator):
    """
    布林带指标（Bollinger Bands）
    """
    
    def __init__(self, period: int = 20, std_dev: float = 2.0, column: str = 'close'):
        """
        初始化Bollinger Bands指标
        
        Args:
            period: 周期，默认20
            std_dev: 标准差倍数，默认2.0
            column: 计算列，默认为'close'
        """
        self.period: int = period
        self.std_dev: float = std_dev
        self.column: str = column
    
    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        计算Bollinger Bands值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            DataFrame，包含'bb_upper', 'bb_middle', 'bb_lower'三列
        """
        self.validate_data(data, [self.column])
        bb_data: pd.DataFrame = ta.bbands(
            data[self.column],
            length=self.period,
            std=self.std_dev
        )
        return bb_data


class ATR(Indicator):
    """
    平均真实波幅（Average True Range）
    """
    
    def __init__(self, period: int = 14):
        """
        初始化ATR指标
        
        Args:
            period: 周期，默认14
        """
        self.period: int = period
    
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算ATR值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            ATR值Series
        """
        self.validate_data(data, ['high', 'low', 'close'])
        atr_data: pd.Series = ta.atr(
            data['high'],
            data['low'],
            data['close'],
            length=self.period
        )
        return atr_data

