"""
交易所基类
定义统一的交易所接口
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging


class BaseExchange(ABC):
    """
    交易所基类
    所有交易所实现都应该继承此类
    """
    
    def __init__(self, api_key: str, api_secret: str, sandbox: bool = True, **kwargs):
        """
        初始化交易所
        
        Args:
            api_key: API密钥
            api_secret: API密钥
            sandbox: 是否使用测试环境
            **kwargs: 其他参数
        """
        self.api_key: str = api_key
        self.api_secret: str = api_secret
        self.sandbox: bool = sandbox
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.exchange = None  # ccxt交易所实例
        
    @abstractmethod
    def connect(self) -> None:
        """
        连接到交易所
        """
        pass
    
    @abstractmethod
    def get_balance(self) -> Dict[str, float]:
        """
        获取账户余额
        
        Returns:
            余额字典，格式: {'USDT': 1000.0, 'BTC': 0.5}
        """
        pass
    
    @abstractmethod
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """
        获取交易对行情
        
        Args:
            symbol: 交易对，如 'BTC/USDT'
            
        Returns:
            行情信息字典
        """
        pass
    
    @abstractmethod
    def get_ohlcv(self, symbol: str, timeframe: str = '1h', 
                  since: Optional[int] = None, limit: Optional[int] = None) -> List[List]:
        """
        获取K线数据
        
        Args:
            symbol: 交易对
            timeframe: 时间周期，如 '1h', '1d'
            since: 起始时间戳（毫秒）
            limit: 返回数量限制
            
        Returns:
            K线数据列表，格式: [[timestamp, open, high, low, close, volume], ...]
        """
        pass
    
    @abstractmethod
    def create_order(self, symbol: str, side: str, order_type: str, 
                    amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        """
        创建订单
        
        Args:
            symbol: 交易对
            side: 方向，'buy' 或 'sell'
            order_type: 订单类型，'market' 或 'limit'
            amount: 数量
            price: 价格（限价单必需）
            
        Returns:
            订单信息字典
        """
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """
        取消订单
        
        Args:
            order_id: 订单ID
            symbol: 交易对
            
        Returns:
            取消结果字典
        """
        pass
    
    @abstractmethod
    def get_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """
        查询订单
        
        Args:
            order_id: 订单ID
            symbol: 交易对
            
        Returns:
            订单信息字典
        """
        pass
    
    @abstractmethod
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取未完成订单列表
        
        Args:
            symbol: 交易对，如果为None则返回所有交易对的订单
            
        Returns:
            订单列表
        """
        pass
    
    def get_timestamp(self) -> int:
        """
        获取当前时间戳（毫秒）
        
        Returns:
            时间戳
        """
        return int(datetime.now().timestamp() * 1000)

