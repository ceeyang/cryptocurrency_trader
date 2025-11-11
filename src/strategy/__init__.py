"""
交易策略模块
"""
from .base import BaseStrategy, Signal
from .simple_ma import SimpleMAStrategy

__all__ = ['BaseStrategy', 'Signal', 'SimpleMAStrategy']

