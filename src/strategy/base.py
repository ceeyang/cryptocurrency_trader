"""
交易策略基类
"""
from abc import ABC, abstractmethod
from enum import Enum
import pandas as pd
from typing import Dict, Any, Optional
import logging


class Signal(Enum):
    """
    交易信号枚举
    """
    BUY = "buy"  # 买入信号
    SELL = "sell"  # 卖出信号
    HOLD = "hold"  # 持有信号（不操作）


class BaseStrategy(ABC):
    """
    交易策略基类
    所有交易策略都应该继承此类
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化策略
        
        Args:
            params: 策略参数字典
        """
        self.params: Dict[str, Any] = params or {}
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.name: str = self.__class__.__name__
    
    @abstractmethod
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和技术指标的DataFrame
            
        Returns:
            交易信号（BUY, SELL, 或 HOLD）
        """
        pass
    
    @abstractmethod
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算所需的技术指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含技术指标的DataFrame
        """
        pass
    
    def get_params(self) -> Dict[str, Any]:
        """
        获取策略参数
        
        Returns:
            参数字典
        """
        return self.params
    
    def set_params(self, params: Dict[str, Any]) -> None:
        """
        设置策略参数
        
        Args:
            params: 参数字典
        """
        self.params.update(params)
        self.logger.info(f"策略参数已更新: {params}")

