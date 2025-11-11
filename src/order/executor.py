"""
订单执行器
负责执行交易订单
"""
from typing import Dict, Optional, Any
import logging
from ..exchange.base import BaseExchange
from ..utils.helpers import format_price, format_amount


class OrderExecutor:
    """
    订单执行器
    封装订单执行逻辑
    """
    
    def __init__(self, exchange: BaseExchange):
        """
        初始化订单执行器
        
        Args:
            exchange: 交易所实例
        """
        self.exchange: BaseExchange = exchange
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def buy(self, symbol: str, amount: float, order_type: str = 'market', 
           price: Optional[float] = None) -> Dict[str, Any]:
        """
        买入订单
        
        Args:
            symbol: 交易对
            amount: 数量
            order_type: 订单类型，'market' 或 'limit'
            price: 价格（限价单必需）
            
        Returns:
            订单信息字典
        """
        try:
            # 格式化数量和价格
            amount_str: str = format_amount(amount)
            price_str: Optional[str] = format_price(price) if price else None
            
            self.logger.info(f"执行买入订单: {symbol}, 数量: {amount_str}, 类型: {order_type}, 价格: {price_str}")
            
            order: Dict[str, Any] = self.exchange.create_order(
                symbol=symbol,
                side='buy',
                order_type=order_type,
                amount=float(amount_str),
                price=float(price_str) if price_str else None
            )
            
            self.logger.info(f"买入订单成功: 订单ID {order.get('id')}")
            return order
            
        except Exception as e:
            self.logger.error(f"买入订单失败: {e}")
            raise
    
    def sell(self, symbol: str, amount: float, order_type: str = 'market', 
            price: Optional[float] = None) -> Dict[str, Any]:
        """
        卖出订单
        
        Args:
            symbol: 交易对
            amount: 数量
            order_type: 订单类型，'market' 或 'limit'
            price: 价格（限价单必需）
            
        Returns:
            订单信息字典
        """
        try:
            # 格式化数量和价格
            amount_str: str = format_amount(amount)
            price_str: Optional[str] = format_price(price) if price else None
            
            self.logger.info(f"执行卖出订单: {symbol}, 数量: {amount_str}, 类型: {order_type}, 价格: {price_str}")
            
            order: Dict[str, Any] = self.exchange.create_order(
                symbol=symbol,
                side='sell',
                order_type=order_type,
                amount=float(amount_str),
                price=float(price_str) if price_str else None
            )
            
            self.logger.info(f"卖出订单成功: 订单ID {order.get('id')}")
            return order
            
        except Exception as e:
            self.logger.error(f"卖出订单失败: {e}")
            raise
    
    def cancel_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """
        取消订单
        
        Args:
            order_id: 订单ID
            symbol: 交易对
            
        Returns:
            取消结果字典
        """
        try:
            self.logger.info(f"取消订单: {order_id}")
            result: Dict[str, Any] = self.exchange.cancel_order(order_id, symbol)
            self.logger.info(f"取消订单成功: {order_id}")
            return result
        except Exception as e:
            self.logger.error(f"取消订单失败: {e}")
            raise
    
    def get_order_status(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """
        查询订单状态
        
        Args:
            order_id: 订单ID
            symbol: 交易对
            
        Returns:
            订单信息字典
        """
        try:
            order: Dict[str, Any] = self.exchange.get_order(order_id, symbol)
            return order
        except Exception as e:
            self.logger.error(f"查询订单状态失败: {e}")
            raise

