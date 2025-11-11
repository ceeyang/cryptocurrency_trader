"""
止损止盈管理模块
"""
from typing import Optional
import logging


class StopLossManager:
    """
    止损止盈管理器
    负责管理止损和止盈逻辑
    """
    
    def __init__(self, stop_loss_percent: float = 0.02, take_profit_percent: float = 0.05):
        """
        初始化止损止盈管理器
        
        Args:
            stop_loss_percent: 止损百分比（0.02 = 2%）
            take_profit_percent: 止盈百分比（0.05 = 5%）
        """
        self.stop_loss_percent: float = stop_loss_percent
        self.take_profit_percent: float = take_profit_percent
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def calculate_stop_loss(self, entry_price: float, is_long: bool = True) -> float:
        """
        计算止损价格
        
        Args:
            entry_price: 入场价格
            is_long: 是否做多（True为做多，False为做空）
            
        Returns:
            止损价格
        """
        if is_long:
            # 做多：止损价格 = 入场价格 * (1 - 止损百分比)
            stop_loss: float = entry_price * (1 - self.stop_loss_percent)
        else:
            # 做空：止损价格 = 入场价格 * (1 + 止损百分比)
            stop_loss = entry_price * (1 + self.stop_loss_percent)
        
        return stop_loss
    
    def calculate_take_profit(self, entry_price: float, is_long: bool = True) -> float:
        """
        计算止盈价格
        
        Args:
            entry_price: 入场价格
            is_long: 是否做多（True为做多，False为做空）
            
        Returns:
            止盈价格
        """
        if is_long:
            # 做多：止盈价格 = 入场价格 * (1 + 止盈百分比)
            take_profit: float = entry_price * (1 + self.take_profit_percent)
        else:
            # 做空：止盈价格 = 入场价格 * (1 - 止盈百分比)
            take_profit = entry_price * (1 - self.take_profit_percent)
        
        return take_profit
    
    def check_stop_loss(self, current_price: float, stop_loss_price: float, 
                       is_long: bool = True) -> bool:
        """
        检查是否触发止损
        
        Args:
            current_price: 当前价格
            stop_loss_price: 止损价格
            is_long: 是否做多
            
        Returns:
            是否触发止损
        """
        if is_long:
            # 做多：当前价格 <= 止损价格
            triggered: bool = current_price <= stop_loss_price
        else:
            # 做空：当前价格 >= 止损价格
            triggered = current_price >= stop_loss_price
        
        if triggered:
            self.logger.warning(f"触发止损: 当前价格 {current_price}, 止损价格 {stop_loss_price}")
        
        return triggered
    
    def check_take_profit(self, current_price: float, take_profit_price: float, 
                         is_long: bool = True) -> bool:
        """
        检查是否触发止盈
        
        Args:
            current_price: 当前价格
            take_profit_price: 止盈价格
            is_long: 是否做多
            
        Returns:
            是否触发止盈
        """
        if is_long:
            # 做多：当前价格 >= 止盈价格
            triggered: bool = current_price >= take_profit_price
        else:
            # 做空：当前价格 <= 止盈价格
            triggered = current_price <= take_profit_price
        
        if triggered:
            self.logger.info(f"触发止盈: 当前价格 {current_price}, 止盈价格 {take_profit_price}")
        
        return triggered

