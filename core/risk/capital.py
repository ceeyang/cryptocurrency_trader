"""
资金管理模块
"""
from typing import Optional
import logging


class CapitalManager:
    """
    资金管理器
    负责管理交易资金和计算仓位大小
    """
    
    def __init__(self, initial_capital: float = 10000.0, max_position_size: float = 0.1):
        """
        初始化资金管理器
        
        Args:
            initial_capital: 初始资金
            max_position_size: 最大单仓位比例（0.1 = 10%）
        """
        self.initial_capital: float = initial_capital
        self.current_capital: float = initial_capital
        self.max_position_size: float = max_position_size
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def calculate_position_size(self, price: float, risk_percent: Optional[float] = None) -> float:
        """
        计算仓位大小
        
        Args:
            price: 当前价格
            risk_percent: 风险比例，如果为None则使用max_position_size
            
        Returns:
            仓位大小（数量）
        """
        if risk_percent is None:
            risk_percent = self.max_position_size
        
        # 计算可用资金
        available_capital: float = self.current_capital * risk_percent
        
        # 计算可以购买的数量
        position_size: float = available_capital / price
        
        self.logger.debug(f"计算仓位大小: 可用资金 {available_capital:.2f}, 价格 {price:.2f}, 数量 {position_size:.6f}")
        
        return position_size
    
    def calculate_position_value(self, amount: float, price: float) -> float:
        """
        计算仓位价值
        
        Args:
            amount: 数量
            price: 价格
            
        Returns:
            仓位价值
        """
        return amount * price
    
    def update_capital(self, pnl: float) -> None:
        """
        更新资金（根据盈亏）
        
        Args:
            pnl: 盈亏金额（正数为盈利，负数为亏损）
        """
        self.current_capital += pnl
        self.logger.info(f"资金更新: {self.current_capital:.2f} (变化: {pnl:+.2f})")
    
    def get_capital(self) -> float:
        """
        获取当前资金
        
        Returns:
            当前资金
        """
        return self.current_capital
    
    def get_total_return(self) -> float:
        """
        获取总收益率
        
        Returns:
            总收益率（百分比）
        """
        if self.initial_capital == 0:
            return 0.0
        return ((self.current_capital - self.initial_capital) / self.initial_capital) * 100.0
    
    def reset(self, new_capital: Optional[float] = None) -> None:
        """
        重置资金管理器
        
        Args:
            new_capital: 新的初始资金，如果为None则使用原初始资金
        """
        if new_capital is not None:
            self.initial_capital = new_capital
        self.current_capital = self.initial_capital
        self.logger.info(f"资金管理器已重置: 初始资金 {self.initial_capital:.2f}")

