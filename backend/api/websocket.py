"""
WebSocket API
提供实时行情数据的 WebSocket 连接
"""
import asyncio
import json
import logging
from typing import Dict, Set, Any, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from collections import defaultdict
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.logger import get_logger

router: APIRouter = APIRouter()
logger: logging.Logger = get_logger('websocket_api')

# 管理 WebSocket 连接
class ConnectionManager:
    """WebSocket 连接管理器"""
    
    def __init__(self):
        # 存储每个订阅的连接
        self.active_connections: Dict[str, Set[WebSocket]] = defaultdict(set)
        # 存储每个连接的订阅信息
        self.connection_subscriptions: Dict[WebSocket, Set[str]] = defaultdict(set)
        # Binance WebSocket 连接
        self.binance_ws: Optional[asyncio.Task] = None
        self.binance_ws_connection = None
        # 实时数据缓存
        self.data_cache: Dict[str, Any] = {}
        # 需要订阅的交易对集合
        self.subscribed_symbols: Set[str] = set()
    
    async def connect(self, websocket: WebSocket, symbol: str):
        """连接 WebSocket 并订阅交易对"""
        await websocket.accept()
        self.active_connections[symbol].add(websocket)
        self.connection_subscriptions[websocket].add(symbol)
        logger.info(f"WebSocket 连接已建立，订阅: {symbol}")
    
    def disconnect(self, websocket: WebSocket):
        """断开 WebSocket 连接"""
        # 从所有订阅中移除
        subscriptions = self.connection_subscriptions.pop(websocket, set())
        for symbol in subscriptions:
            self.active_connections[symbol].discard(websocket)
            if not self.active_connections[symbol]:
                del self.active_connections[symbol]
        logger.info(f"WebSocket 连接已断开")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """发送个人消息"""
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, symbol: str, message: Dict[str, Any]):
        """向订阅了指定交易对的所有连接广播消息"""
        if symbol not in self.active_connections:
            return
        
        message_str: str = json.dumps(message)
        disconnected: Set[WebSocket] = set()
        
        for connection in self.active_connections[symbol]:
            try:
                await connection.send_text(message_str)
            except Exception as e:
                logger.error(f"广播消息失败: {e}")
                disconnected.add(connection)
        
        # 清理断开的连接
        for conn in disconnected:
            self.disconnect(conn)
    
    async def subscribe_symbol(self, websocket: WebSocket, symbol: str):
        """订阅新的交易对"""
        if symbol not in self.connection_subscriptions[websocket]:
            self.active_connections[symbol].add(websocket)
            self.connection_subscriptions[websocket].add(symbol)
            binance_symbol: str = convert_binance_symbol(symbol)
            self.subscribed_symbols.add(binance_symbol)
            logger.info(f"新增订阅: {symbol}")
            # 触发重新连接 Binance WebSocket
            await self.restart_binance_websocket()
    
    async def unsubscribe_symbol(self, websocket: WebSocket, symbol: str):
        """取消订阅交易对"""
        if symbol in self.connection_subscriptions[websocket]:
            self.active_connections[symbol].discard(websocket)
            self.connection_subscriptions[websocket].discard(symbol)
            if not self.active_connections[symbol]:
                del self.active_connections[symbol]
                binance_symbol: str = convert_binance_symbol(symbol)
                self.subscribed_symbols.discard(binance_symbol)
            logger.info(f"取消订阅: {symbol}")
            # 触发重新连接 Binance WebSocket
            await self.restart_binance_websocket()
    
    async def restart_binance_websocket(self):
        """重启 Binance WebSocket 连接（当订阅变化时）"""
        # 停止旧的连接
        if self.binance_ws and not self.binance_ws.done():
            self.binance_ws.cancel()
        if self.binance_ws_connection:
            try:
                await self.binance_ws_connection.close()
            except:
                pass
            self.binance_ws_connection = None
        
        # 如果有订阅，启动新的连接
        if self.subscribed_symbols:
            self.binance_ws = asyncio.create_task(connect_binance_websocket())


# 全局连接管理器
manager: ConnectionManager = ConnectionManager()


def convert_binance_symbol(symbol: str) -> str:
    """
    转换交易对格式：BTC/USDT -> btcusdt
    
    Args:
        symbol: 标准格式的交易对，如 'BTC/USDT'
        
    Returns:
        Binance 格式的交易对，如 'btcusdt'
    """
    return symbol.replace('/', '').lower()


def convert_timeframe_to_binance(timeframe: str) -> str:
    """
    转换时间周期格式：1h -> 1h
    
    Args:
        timeframe: 时间周期，如 '1h', '5m', '1d'
        
    Returns:
        Binance 格式的时间周期
    """
    return timeframe.lower()


async def connect_binance_websocket():
    """
    连接 Binance WebSocket 并订阅实时数据
    
    参考: https://binance-docs.github.io/apidocs/spot/cn/#websocket
    """
    import websockets
    
    # 获取所有需要订阅的交易对
    symbols: Set[str] = manager.subscribed_symbols.copy()
    
    if not symbols:
        logger.info("没有需要订阅的交易对，跳过 Binance WebSocket 连接")
        return
    
    # Binance WebSocket 端点
    ws_url: str = "wss://stream.binance.com:9443/stream"
    
    # 构建订阅流（每个交易对需要订阅 ticker 和 kline）
    streams: list[str] = []
    for symbol in symbols:
        # 订阅 ticker 流
        streams.append(f"{symbol}@ticker")
        # 订阅 1m kline 流（用于实时更新）
        streams.append(f"{symbol}@kline_1m")
    
    # Binance 组合流格式（使用 stream 端点，需要发送订阅消息）
    try:
        logger.info(f"连接 Binance WebSocket，订阅 {len(symbols)} 个交易对")
        ws = await websockets.connect(ws_url)
        manager.binance_ws_connection = ws
        
        # 发送订阅消息
        subscribe_msg: Dict[str, Any] = {
            "method": "SUBSCRIBE",
            "params": streams,
            "id": 1
        }
        await ws.send(json.dumps(subscribe_msg))
        logger.info(f"Binance WebSocket 连接成功，已订阅 {len(streams)} 个流")
        
        async for message in ws:
            try:
                data: Dict[str, Any] = json.loads(message)
                
                # 跳过订阅确认消息
                if 'result' in data or (data.get('id') is not None and 'e' not in data):
                    continue
                
                # 处理 ticker 数据
                if 'e' in data and data['e'] == '24hrTicker':
                    symbol: str = data['s']  # 例如: 'BTCUSDT'
                    # 转换为标准格式
                    if symbol.endswith('USDT'):
                        base: str = symbol[:-4]
                        standard_symbol: str = f"{base}/USDT"
                        
                        ticker_data: Dict[str, Any] = {
                            'type': 'ticker',
                            'symbol': standard_symbol,
                            'last': float(data.get('c', 0)),  # 最新价格
                            'bid': float(data.get('b', 0)),  # 买一价
                            'ask': float(data.get('a', 0)),  # 卖一价
                            'high': float(data.get('h', 0)),  # 24h最高
                            'low': float(data.get('l', 0)),   # 24h最低
                            'volume': float(data.get('v', 0)),  # 24h成交量
                            'timestamp': data.get('E', 0)  # 事件时间
                        }
                        
                        # 广播 ticker 数据
                        await manager.broadcast(standard_symbol, ticker_data)
                        # 更新缓存
                        manager.data_cache[f"{standard_symbol}_ticker"] = ticker_data
                
                # 处理 kline 数据
                elif 'e' in data and data['e'] == 'kline':
                    kline_data: Dict[str, Any] = data.get('k', {})
                    symbol: str = kline_data.get('s', '')  # 例如: 'BTCUSDT'
                    
                    if symbol.endswith('USDT'):
                        base: str = symbol[:-4]
                        standard_symbol: str = f"{base}/USDT"
                        
                        # 检查是否是完成的K线（is_closed）
                        is_closed: bool = kline_data.get('x', False)
                        
                        kline_msg: Dict[str, Any] = {
                            'type': 'kline',
                            'symbol': standard_symbol,
                            'timeframe': '1m',
                            'timestamp': kline_data.get('t', 0),  # K线开始时间
                            'open': float(kline_data.get('o', 0)),
                            'high': float(kline_data.get('h', 0)),
                            'low': float(kline_data.get('l', 0)),
                            'close': float(kline_data.get('c', 0)),
                            'volume': float(kline_data.get('v', 0)),
                            'is_closed': is_closed
                        }
                        
                        # 广播 kline 数据
                        await manager.broadcast(standard_symbol, kline_msg)
                        # 更新缓存
                        manager.data_cache[f"{standard_symbol}_kline"] = kline_msg
            
            except json.JSONDecodeError as e:
                logger.error(f"解析 Binance WebSocket 消息失败: {e}")
            except Exception as e:
                logger.error(f"处理 Binance WebSocket 消息失败: {e}", exc_info=True)
    
    except asyncio.CancelledError:
        logger.info("Binance WebSocket 连接已取消")
        raise
    except Exception as e:
        logger.error(f"Binance WebSocket 连接失败: {e}", exc_info=True)
        # 重连逻辑
        await asyncio.sleep(5)
        if manager.subscribed_symbols:
            manager.binance_ws = asyncio.create_task(connect_binance_websocket())


async def start_binance_websocket():
    """启动 Binance WebSocket 连接（如果还没有启动）"""
    if manager.subscribed_symbols and (manager.binance_ws is None or manager.binance_ws.done()):
        manager.binance_ws = asyncio.create_task(connect_binance_websocket())


@router.websocket("/ws/market")
async def websocket_market(websocket: WebSocket):
    """
    WebSocket 端点：实时行情数据
    
    客户端连接后需要发送订阅消息：
    {
        "action": "subscribe",
        "symbol": "BTC/USDT"
    }
    
    取消订阅：
    {
        "action": "unsubscribe",
        "symbol": "BTC/USDT"
    }
    """
    await websocket.accept()
    logger.info("新的 WebSocket 连接")
    
    try:
        while True:
            # 接收客户端消息
            data: str = await websocket.receive_text()
            
            try:
                message: Dict[str, Any] = json.loads(data)
                action: str = message.get('action', '')
                symbol: str = message.get('symbol', '')
                
                if action == 'subscribe':
                    if symbol:
                        await manager.subscribe_symbol(websocket, symbol)
                        # 发送确认消息
                        await manager.send_personal_message(
                            json.dumps({
                                'type': 'subscribed',
                                'symbol': symbol
                            }),
                            websocket
                        )
                        # 发送缓存的数据（如果有）
                        ticker_key: str = f"{symbol}_ticker"
                        kline_key: str = f"{symbol}_kline"
                        if ticker_key in manager.data_cache:
                            await manager.send_personal_message(
                                json.dumps(manager.data_cache[ticker_key]),
                                websocket
                            )
                        if kline_key in manager.data_cache:
                            await manager.send_personal_message(
                                json.dumps(manager.data_cache[kline_key]),
                                websocket
                            )
                
                elif action == 'unsubscribe':
                    if symbol:
                        await manager.unsubscribe_symbol(websocket, symbol)
                        await manager.send_personal_message(
                            json.dumps({
                                'type': 'unsubscribed',
                                'symbol': symbol
                            }),
                            websocket
                        )
                
                else:
                    await manager.send_personal_message(
                        json.dumps({
                            'type': 'error',
                            'message': f'未知的操作: {action}'
                        }),
                        websocket
                    )
            
            except json.JSONDecodeError:
                await manager.send_personal_message(
                    json.dumps({
                        'type': 'error',
                        'message': '无效的 JSON 格式'
                    }),
                    websocket
                )
            except Exception as e:
                logger.error(f"处理 WebSocket 消息失败: {e}", exc_info=True)
                await manager.send_personal_message(
                    json.dumps({
                        'type': 'error',
                        'message': str(e)
                    }),
                    websocket
                )
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket 客户端断开连接")
    except Exception as e:
        logger.error(f"WebSocket 连接错误: {e}", exc_info=True)
        manager.disconnect(websocket)

