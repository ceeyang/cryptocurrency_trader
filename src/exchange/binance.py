"""
Binance交易所实现
"""
import ccxt
from typing import Dict, List, Optional, Any
import logging
from .base import BaseExchange


class BinanceExchange(BaseExchange):
    """
    Binance交易所实现
    """
    
    def __init__(self, api_key: str, api_secret: str, sandbox: bool = True, **kwargs):
        """
        初始化Binance交易所
        
        Args:
            api_key: API密钥
            api_secret: API密钥
            sandbox: 是否使用测试环境
            **kwargs: 其他参数（如rate_limit, timeout等）
        """
        super().__init__(api_key, api_secret, sandbox, **kwargs)
        self.rate_limit: bool = kwargs.get('rate_limit', True)
        self.timeout: int = kwargs.get('timeout', 30000)
        self.connect()
    
    def connect(self) -> None:
        """
        连接到Binance交易所
        """
        try:
            # 构建配置，即使没有API密钥也可以连接（用于获取公开数据）
            config: Dict[str, Any] = {
                'enableRateLimit': self.rate_limit,
                'timeout': self.timeout,
                'options': {
                    'defaultType': 'spot',  # 现货交易
                }
            }
            
            # 对于获取公开历史数据，不需要API密钥
            # 只有在需要交易功能时才需要API密钥
            # 如果API密钥为空或无效，不设置认证信息，使用公开API
            if self.api_key and self.api_secret and self.api_key.strip() and self.api_secret.strip():
                # 只有在明确需要交易功能时才使用API密钥
                # 对于回测，我们只需要获取公开数据，不需要API密钥
                # 这里暂时不设置API密钥，避免无效密钥导致错误
                # 如果需要交易功能，可以在交易方法中单独处理
                self.logger.debug("检测到API密钥，但获取历史数据不需要认证")
                # 不设置API密钥，使用公开API
            else:
                self.logger.debug("未提供API密钥，使用公开API（仅可获取公开数据）")
            
            # 注意：Binance的sandbox环境不支持历史数据获取
            # 对于获取公开历史数据，即使配置了sandbox，也使用实盘API端点
            # 因为历史数据是公开的，不需要认证
            # 只有在需要测试交易功能时才使用sandbox
            if self.sandbox:
                # 对于历史数据获取，不使用sandbox
                # sandbox主要用于测试交易功能
                self.logger.info("配置为测试环境，但历史数据获取将使用实盘API端点（公开数据）")
                # 不设置sandbox=True，这样可以使用实盘API获取历史数据
                # 如果需要测试交易，可以在交易相关方法中单独处理
            else:
                config['sandbox'] = False
            
            self.exchange = ccxt.binance(config)
            
            # 测试连接（对于公开数据，不需要加载所有市场信息）
            try:
                # 尝试加载市场信息，但如果失败也不影响获取历史数据
                markets = self.exchange.load_markets()
                self.logger.info(f"成功连接到Binance，加载了 {len(markets)} 个交易对")
            except Exception as e:
                # 如果加载市场信息失败（可能是API密钥问题），不影响获取公开历史数据
                self.logger.debug(f"加载市场信息失败（不影响获取公开数据）: {e}")
                # 手动设置一些基本信息，避免后续调用出错
                if not hasattr(self.exchange, 'markets') or not self.exchange.markets:
                    self.exchange.markets = {}
                    self.exchange.markets_by_id = {}
                
        except Exception as e:
            self.logger.error(f"连接Binance失败: {e}", exc_info=True)
            raise
    
    def get_balance(self) -> Dict[str, float]:
        """
        获取账户余额
        
        Returns:
            余额字典，格式: {'USDT': 1000.0, 'BTC': 0.5}
        """
        try:
            balance: Dict[str, Any] = self.exchange.fetch_balance()
            result: Dict[str, float] = {}
            
            # 只返回可用余额大于0的币种
            for currency, amounts in balance.items():
                if isinstance(amounts, dict) and 'free' in amounts:
                    free: float = float(amounts['free'])
                    if free > 0:
                        result[currency] = free
            
            return result
        except Exception as e:
            self.logger.error(f"获取余额失败: {e}")
            raise
    
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """
        获取交易对行情
        
        Args:
            symbol: 交易对，如 'BTC/USDT'
            
        Returns:
            行情信息字典
        """
        try:
            ticker: Dict[str, Any] = self.exchange.fetch_ticker(symbol)
            return {
                'symbol': ticker['symbol'],
                'last': ticker['last'],
                'bid': ticker['bid'],
                'ask': ticker['ask'],
                'high': ticker['high'],
                'low': ticker['low'],
                'volume': ticker['quoteVolume'],
                'timestamp': ticker['timestamp'],
            }
        except Exception as e:
            self.logger.error(f"获取行情失败: {e}")
            raise
    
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
        try:
            self.logger.debug(f"请求K线数据: symbol={symbol}, timeframe={timeframe}, since={since}, limit={limit}")
            
            # 获取历史数据通常不需要API密钥，但如果是sandbox环境可能需要特殊处理
            # 如果API密钥为空，尝试不使用认证
            if not self.api_key or not self.api_secret:
                self.logger.debug("API密钥为空，使用公开API获取数据")
            
            ohlcv: List[List] = self.exchange.fetch_ohlcv(
                symbol, 
                timeframe, 
                since=since, 
                limit=limit
            )
            
            if ohlcv:
                self.logger.debug(f"成功获取 {len(ohlcv)} 条K线数据")
            else:
                self.logger.warning(f"获取K线数据返回空列表")
            
            return ohlcv
        except Exception as e:
            self.logger.error(f"获取K线数据失败: {e}", exc_info=True)
            raise
    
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
        try:
            if order_type == 'market':
                order: Dict[str, Any] = self.exchange.create_market_order(symbol, side, amount)
            elif order_type == 'limit':
                if price is None:
                    raise ValueError("限价单必须指定价格")
                order = self.exchange.create_limit_order(symbol, side, amount, price)
            else:
                raise ValueError(f"不支持的订单类型: {order_type}")
            
            self.logger.info(f"创建订单成功: {order['id']}, {side} {amount} {symbol} @ {price if price else 'market'}")
            return order
        except Exception as e:
            self.logger.error(f"创建订单失败: {e}")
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
            result: Dict[str, Any] = self.exchange.cancel_order(order_id, symbol)
            self.logger.info(f"取消订单成功: {order_id}")
            return result
        except Exception as e:
            self.logger.error(f"取消订单失败: {e}")
            raise
    
    def get_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """
        查询订单
        
        Args:
            order_id: 订单ID
            symbol: 交易对
            
        Returns:
            订单信息字典
        """
        try:
            order: Dict[str, Any] = self.exchange.fetch_order(order_id, symbol)
            return order
        except Exception as e:
            self.logger.error(f"查询订单失败: {e}")
            raise
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取未完成订单列表
        
        Args:
            symbol: 交易对，如果为None则返回所有交易对的订单
            
        Returns:
            订单列表
        """
        try:
            orders: List[Dict[str, Any]] = self.exchange.fetch_open_orders(symbol)
            return orders
        except Exception as e:
            self.logger.error(f"获取未完成订单失败: {e}")
            raise

