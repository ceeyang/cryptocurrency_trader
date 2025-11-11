"""
动量策略
基于价格动量和RSI的组合策略
"""
import pandas as pd
from typing import Dict, Any
from .base import BaseStrategy, Signal
from ..indicators.momentum import RSI
from ..indicators.trend import EMA


class MomentumStrategy(BaseStrategy):
    """
    动量策略
    
    策略逻辑:
    - 当价格动量向上且RSI未超买时，产生买入信号
    - 当价格动量向下且RSI未超卖时，产生卖出信号
    - 其他情况持有
    """
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化动量策略
        
        Args:
            params: 策略参数，包含:
                - rsi_period: RSI周期，默认14
                - ema_period: EMA周期，默认20
                - rsi_oversold: RSI超卖阈值，默认40
                - rsi_overbought: RSI超买阈值，默认60
        """
        default_params: Dict[str, Any] = {
            'rsi_period': 14,
            'ema_period': 20,
            'rsi_oversold': 40,
            'rsi_overbought': 60
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
        
        # 初始化指标
        self.rsi: RSI = RSI(period=self.params['rsi_period'])
        self.ema: EMA = EMA(period=self.params['ema_period'])
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        准备数据，计算RSI和EMA指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含RSI和EMA指标的DataFrame
        """
        df: pd.DataFrame = data.copy()
        
        # 计算RSI和EMA
        df['rsi'] = self.rsi.calculate(df)
        df['ema'] = self.ema.calculate(df)
        
        return df
    
    def generate_signal(self, data: pd.DataFrame) -> Signal:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV和指标的DataFrame
            
        Returns:
            交易信号
        """
        # 确保数据包含必需的指标
        if 'rsi' not in data.columns or 'ema' not in data.columns:
            data = self.prepare_data(data)
        
        # 获取最新的数据点
        if len(data) < 2:
            return Signal.HOLD
        
        # 获取最后两个数据点
        current: pd.Series = data.iloc[-1]
        previous: pd.Series = data.iloc[-2]
        
        # 检查是否有NaN值
        if pd.isna(current['rsi']) or pd.isna(current['ema']) or \
           pd.isna(current['close']) or pd.isna(previous['close']):
            return Signal.HOLD
        
        current_price: float = current['close']
        previous_price: float = previous['close']
        rsi_value: float = current['rsi']
        ema_value: float = current['ema']
        
        # 价格动量向上（价格 > EMA 且 价格上涨）且RSI未超买 -> 买入信号
        if current_price > ema_value and current_price > previous_price and \
           rsi_value < self.params['rsi_overbought']:
            self.logger.info(f"检测到买入信号: 价格动量向上，RSI={rsi_value:.2f}")
            return Signal.BUY
        
        # 价格动量向下（价格 < EMA 且 价格下跌）且RSI未超卖 -> 卖出信号
        elif current_price < ema_value and current_price < previous_price and \
             rsi_value > self.params['rsi_oversold']:
            self.logger.info(f"检测到卖出信号: 价格动量向下，RSI={rsi_value:.2f}")
            return Signal.SELL
        
        # 其他情况持有
        return Signal.HOLD

