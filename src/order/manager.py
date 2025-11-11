"""
订单管理器
负责管理订单状态和跟踪
"""
from typing import Dict, List, Optional
import logging
from datetime import datetime
from .executor import OrderExecutor


class OrderManager:
    """
    订单管理器
    跟踪和管理所有订单
    """
    
    def __init__(self, executor: OrderExecutor):
        """
        初始化订单管理器
        
        Args:
            executor: 订单执行器
        """
        self.executor: OrderExecutor = executor
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.orders: Dict[str, Dict] = {}  # 订单字典，key为订单ID
    
    def execute_buy(self, symbol: str, amount: float, order_type: str = 'market', 
                    price: Optional[float] = None) -> Dict[str, Any]:
        """
        执行买入并记录订单
        
        Args:
            symbol: 交易对
            amount: 数量
            order_type: 订单类型
            price: 价格
            
        Returns:
            订单信息字典
        """
        order: Dict[str, Any] = self.executor.buy(symbol, amount, order_type, price)
        self._record_order(order, 'buy', symbol)
        return order
    
    def execute_sell(self, symbol: str, amount: float, order_type: str = 'market', 
                     price: Optional[float] = None) -> Dict[str, Any]:
        """
        执行卖出并记录订单
        
        Args:
            symbol: 交易对
            amount: 数量
            order_type: 订单类型
            price: 价格
            
        Returns:
            订单信息字典
        """
        order: Dict[str, Any] = self.executor.sell(symbol, amount, order_type, price)
        self._record_order(order, 'sell', symbol)
        return order
    
    def _record_order(self, order: Dict[str, Any], side: str, symbol: str) -> None:
        """
        记录订单
        
        Args:
            order: 订单信息
            side: 方向（buy/sell）
            symbol: 交易对
        """
        order_id: str = str(order.get('id', ''))
        if order_id:
            self.orders[order_id] = {
                'id': order_id,
                'symbol': symbol,
                'side': side,
                'type': order.get('type', 'unknown'),
                'amount': order.get('amount', 0),
                'price': order.get('price', 0),
                'status': order.get('status', 'unknown'),
                'timestamp': datetime.now().isoformat(),
                'raw_order': order
            }
            self.logger.info(f"订单已记录: {order_id}")
    
    def get_order(self, order_id: str) -> Optional[Dict]:
        """
        获取订单信息
        
        Args:
            order_id: 订单ID
            
        Returns:
            订单信息字典，如果不存在则返回None
        """
        return self.orders.get(order_id)
    
    def get_all_orders(self) -> List[Dict]:
        """
        获取所有订单
        
        Returns:
            订单列表
        """
        return list(self.orders.values())
    
    def get_orders_by_symbol(self, symbol: str) -> List[Dict]:
        """
        获取指定交易对的所有订单
        
        Args:
            symbol: 交易对
            
        Returns:
            订单列表
        """
        return [order for order in self.orders.values() if order['symbol'] == symbol]
    
    def update_order_status(self, order_id: str, symbol: str) -> None:
        """
        更新订单状态（从交易所查询）
        
        Args:
            order_id: 订单ID
            symbol: 交易对
        """
        try:
            order_info: Dict[str, Any] = self.executor.get_order_status(order_id, symbol)
            if order_id in self.orders:
                self.orders[order_id]['status'] = order_info.get('status', 'unknown')
                self.orders[order_id]['raw_order'] = order_info
                self.logger.debug(f"订单状态已更新: {order_id} -> {self.orders[order_id]['status']}")
        except Exception as e:
            self.logger.error(f"更新订单状态失败: {e}")

