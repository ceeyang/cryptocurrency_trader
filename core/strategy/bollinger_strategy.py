"""
布林带策略
基于布林带的价格突破策略
"""
import pandas as pd
from typing import Dict, Any
from .base import BaseStrategy, Signal
from ..indicators.volatility import BollingerBands


class BollingerStrategy(BaseStrategy):
    """
    布林带策略
    
    策略逻辑:
    - 当价格触及或跌破下轨时，产生买入信号
    - 当价格触及或突破上轨时，产生卖出信号
    - 其他情况持有
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化布林带策略
        
        Args:
            params: 策略参数，包含:
                - period: 布林带周期，默认20
                - std_dev: 标准差倍数，默认2.0
        """
        default_params: Dict[str, Any] = {
            'period': 20,
            'std_dev': 2.0
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
        
        # 初始化指标
        self.bb: BollingerBands = BollingerBands(
            period=self.params['period'],
            std_dev=self.params['std_dev']
        )
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算布林带指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含布林带指标的DataFrame
        """
        df: pd.DataFrame = data.copy()
        
        # 计算布林带
        bb_data: pd.DataFrame = self.bb.calculate(df)
        df = pd.concat([df, bb_data], axis=1)
        
        return df
    
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和布林带指标的DataFrame
            
        Returns:
            交易信号
        """
        # 确保数据包含必需的指标
        if 'BBL_20_2.0' not in data.columns or 'BBU_20_2.0' not in data.columns:
            data = self.prepare_data(data)
        
        # 获取最新的数据点
        if len(data) == 0:
            return Signal.HOLD
        
        current: pd.Series = data.iloc[-1]
        
        # 检查是否有NaN值
        lower_col = 'BBL_20_2.0'
        upper_col = 'BBU_20_2.0'
        
        if pd.isna(current[lower_col]) or pd.isna(current[upper_col]) or \
           pd.isna(current['close']):
            return Signal.HOLD
        
        current_price: float = current['close']
        lower_band: float = current[lower_col]
        upper_band: float = current[upper_col]
        
        # 价格触及或跌破下轨 -> 买入信号
        if current_price <= lower_band:
            self.logger.info(f"检测到买入信号: 价格{current_price:.2f}触及下轨{lower_band:.2f}")
            return Signal.BUY
        
        # 价格触及或突破上轨 -> 卖出信号
        elif current_price >= upper_band:
            self.logger.info(f"检测到卖出信号: 价格{current_price:.2f}触及上轨{upper_band:.2f}")
            return Signal.SELL
        
        # 其他情况持有
        return Signal.HOLD

