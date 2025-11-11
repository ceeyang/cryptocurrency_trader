"""
技术指标基类
"""
from abc import ABC, abstractmethod
import pandas as pd
from typing import Optional, List


class Indicator(ABC):
    """
    技术指标基类
    所有技术指标都应该继承此类
    """
    
    @abstractmethod
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算指标值
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            指标值Series
        """
        pass
    
    def validate_data(self, data: pd.DataFrame, required_columns: List[str]) -> None:
        """
        验证数据格式
        
        Args:
            data: 数据DataFrame
            required_columns: 必需的列名列表
            
        Raises:
            ValueError: 如果数据格式不正确
        """
        if not isinstance(data, pd.DataFrame):
            raise ValueError("数据必须是DataFrame类型")
        
        for col in required_columns:
            if col not in data.columns:
                raise ValueError(f"数据缺少必需的列: {col}")

