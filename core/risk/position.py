"""
仓位管理模块
"""
from typing import Dict, Optional
import logging


class PositionManager:
    """
    仓位管理器
    负责管理交易仓位
    """
    
    def __init__(self, max_position_size: float = 0.1, max_positions: int = 3):
        """
        初始化仓位管理器
        
        Args:
            max_position_size: 最大单仓位比例（0.1 = 10%）
            max_positions: 最大持仓数量
        """
        self.max_position_size: float = max_position_size
        self.max_positions: int = max_positions
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.positions: Dict[str, Dict] = {}  # 当前持仓，格式: {symbol: {amount, entry_price, ...}}
    
    def can_open_position(self, symbol: str) -> bool:
        """
        检查是否可以开仓
        
        Args:
            symbol: 交易对
            
        Returns:
            是否可以开仓
        """
        # 检查是否已经持有该交易对
        if symbol in self.positions:
            self.logger.warning(f"已经持有 {symbol}，不能重复开仓")
            return False
        
        # 检查是否超过最大持仓数量
        if len(self.positions) >= self.max_positions:
            self.logger.warning(f"已达到最大持仓数量 {self.max_positions}")
            return False
        
        return True
    
    def open_position(self, symbol: str, amount: float, entry_price: float, 
                     stop_loss: Optional[float] = None, 
                     take_profit: Optional[float] = None) -> bool:
        """
        开仓
        
        Args:
            symbol: 交易对
            amount: 数量
            entry_price: 入场价格
            stop_loss: 止损价格
            take_profit: 止盈价格
            
        Returns:
            是否成功开仓
        """
        if not self.can_open_position(symbol):
            return False
        
        self.positions[symbol] = {
            'amount': amount,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'unrealized_pnl': 0.0,
            'unrealized_pnl_percent': 0.0
        }
        
        self.logger.info(f"开仓成功: {symbol}, 数量: {amount}, 价格: {entry_price}")
        return True
    
    def close_position(self, symbol: str, exit_price: float) -> Optional[Dict]:
        """
        平仓
        
        Args:
            symbol: 交易对
            exit_price: 出场价格
            
        Returns:
            平仓信息字典，如果未持有该仓位则返回None
        """
        if symbol not in self.positions:
            self.logger.warning(f"未持有 {symbol}，无法平仓")
            return None
        
        position: Dict = self.positions.pop(symbol)
        entry_price: float = position['entry_price']
        amount: float = position['amount']
        
        # 计算盈亏
        pnl: float = (exit_price - entry_price) * amount
        pnl_percent: float = ((exit_price - entry_price) / entry_price) * 100.0
        
        result: Dict = {
            'symbol': symbol,
            'amount': amount,
            'entry_price': entry_price,
            'exit_price': exit_price,
            'pnl': pnl,
            'pnl_percent': pnl_percent
        }
        
        self.logger.info(f"平仓成功: {symbol}, 盈亏: {pnl:.2f} ({pnl_percent:.2f}%)")
        return result
    
    def update_position(self, symbol: str, current_price: float) -> None:
        """
        更新仓位信息（计算未实现盈亏）
        
        Args:
            symbol: 交易对
            current_price: 当前价格
        """
        if symbol not in self.positions:
            return
        
        position: Dict = self.positions[symbol]
        entry_price: float = position['entry_price']
        amount: float = position['amount']
        
        # 计算未实现盈亏
        position['unrealized_pnl'] = (current_price - entry_price) * amount
        position['unrealized_pnl_percent'] = ((current_price - entry_price) / entry_price) * 100.0
    
    def get_position(self, symbol: str) -> Optional[Dict]:
        """
        获取仓位信息
        
        Args:
            symbol: 交易对
            
        Returns:
            仓位信息字典，如果未持有则返回None
        """
        return self.positions.get(symbol)
    
    def get_all_positions(self) -> Dict[str, Dict]:
        """
        获取所有仓位
        
        Returns:
            所有仓位字典
        """
        return self.positions.copy()
    
    def has_position(self, symbol: str) -> bool:
        """
        检查是否持有仓位
        
        Args:
            symbol: 交易对
            
        Returns:
            是否持有
        """
        return symbol in self.positions

