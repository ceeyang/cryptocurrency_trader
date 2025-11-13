"""
数据获取器
负责从交易所获取市场数据
"""
import pandas as pd
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timedelta, date
import logging
from ..exchange.base import BaseExchange


class DataFetcher:
    """
    数据获取器
    封装数据获取逻辑，提供统一的数据接口
    """
    
    def __init__(self, exchange: BaseExchange):
        """
        初始化数据获取器
        
        Args:
            exchange: 交易所实例
        """
        self.exchange: BaseExchange = exchange
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """
        获取实时行情
        
        Args:
            symbol: 交易对
            
        Returns:
            行情信息字典
        """
        return self.exchange.get_ticker(symbol)
    
    def get_ohlcv(self, symbol: str, timeframe: str = '1h', 
                  since: Optional[int] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """
        获取K线数据并转换为DataFrame
        
        Args:
            symbol: 交易对
            timeframe: 时间周期
            since: 起始时间戳（毫秒）
            limit: 返回数量限制
            
        Returns:
            DataFrame，列: ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        """
        ohlcv: List[List] = self.exchange.get_ohlcv(symbol, timeframe, since, limit)
        
        # 转换为DataFrame
        df: pd.DataFrame = pd.DataFrame(
            ohlcv, 
            columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
        )
        
        # 转换时间戳为datetime
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('datetime', inplace=True)
        
        # 确保数据类型正确
        df['open'] = df['open'].astype(float)
        df['high'] = df['high'].astype(float)
        df['low'] = df['low'].astype(float)
        df['close'] = df['close'].astype(float)
        df['volume'] = df['volume'].astype(float)
        
        return df
    
    def get_historical_data(self, symbol: str, timeframe: str = '1h', 
                           start_date: Optional[Union[str, date, datetime]] = None, 
                           end_date: Optional[Union[str, date, datetime]] = None,
                           limit: int = 1000) -> pd.DataFrame:
        """
        获取历史数据
        
        Args:
            symbol: 交易对
            timeframe: 时间周期
            start_date: 开始日期，格式: 'YYYY-MM-DD' 或 datetime.date 或 datetime.datetime 对象
            end_date: 结束日期，格式: 'YYYY-MM-DD' 或 datetime.date 或 datetime.datetime 对象
            limit: 每次请求的数量限制
            
        Returns:
            DataFrame，包含历史K线数据
        """
        all_data: List[List] = []
        
        # 解析日期（支持字符串、date对象和datetime对象）
        if start_date:
            if isinstance(start_date, str):
                # 字符串格式：'YYYY-MM-DD'
                start_dt: datetime = datetime.strptime(start_date, '%Y-%m-%d')
            elif isinstance(start_date, date):
                # date对象：转换为datetime（使用当天的开始时间）
                start_dt = datetime.combine(start_date, datetime.min.time())
            elif isinstance(start_date, datetime):
                # datetime对象：直接使用
                start_dt = start_date
            else:
                raise ValueError(f"不支持的start_date类型: {type(start_date)}，支持的类型: str, date, datetime")
            since: int = int(start_dt.timestamp() * 1000)
        else:
            # 如果没有指定开始日期，默认获取最近的数据
            since = None
        
        # 获取数据
        self.logger.info(f"开始获取数据: symbol={symbol}, timeframe={timeframe}, since={since}")
        request_count: int = 0
        
        while True:
            try:
                request_count += 1
                self.logger.debug(f"第 {request_count} 次请求，since={since}")
                
                batch: List[List] = self.exchange.get_ohlcv(
                    symbol, 
                    timeframe, 
                    since=since, 
                    limit=limit
                )
                
                if not batch:
                    self.logger.warning(f"第 {request_count} 次请求返回空数据")
                    break
                
                self.logger.debug(f"获取到 {len(batch)} 条数据")
                all_data.extend(batch)
                
                # 更新since为最后一条数据的时间戳
                last_timestamp: int = batch[-1][0]
                self.logger.debug(f"最后一条数据时间戳: {last_timestamp}")
                
                # 如果指定了结束日期，检查是否超过
                if end_date:
                    if isinstance(end_date, str):
                        # 字符串格式：'YYYY-MM-DD'
                        end_dt: datetime = datetime.strptime(end_date, '%Y-%m-%d')
                        # 设置为当天的结束时间（23:59:59.999）
                        end_dt = end_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
                    elif isinstance(end_date, date):
                        # date对象：转换为datetime（使用当天的结束时间）
                        end_dt = datetime.combine(end_date, datetime.max.time())
                    elif isinstance(end_date, datetime):
                        # datetime对象：直接使用
                        end_dt = end_date
                    else:
                        raise ValueError(f"不支持的end_date类型: {type(end_date)}，支持的类型: str, date, datetime")
                    end_timestamp: int = int(end_dt.timestamp() * 1000)
                    if last_timestamp >= end_timestamp:
                        # 过滤掉超过结束日期的数据
                        all_data = [d for d in all_data if d[0] < end_timestamp]
                        self.logger.info(f"已达到结束日期，停止获取数据")
                        break
                
                # 如果返回的数据少于limit，说明已经获取完所有数据
                if len(batch) < limit:
                    self.logger.info(f"已获取完所有可用数据")
                    break
                
                # 更新since，继续获取下一批数据
                since = last_timestamp + 1
                
                # 避免请求过快
                import time
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"获取历史数据失败 (第 {request_count} 次请求): {e}", exc_info=True)
                break
        
        if not all_data:
            self.logger.warning("未获取到任何数据")
            return pd.DataFrame()
        
        # 转换为DataFrame
        df: pd.DataFrame = pd.DataFrame(
            all_data, 
            columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
        )
        
        # 去重（按时间戳）
        df = df.drop_duplicates(subset=['timestamp'])
        
        # 转换时间戳为datetime
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('datetime', inplace=True)
        df.sort_index(inplace=True)
        
        # 确保数据类型正确
        df['open'] = df['open'].astype(float)
        df['high'] = df['high'].astype(float)
        df['low'] = df['low'].astype(float)
        df['close'] = df['close'].astype(float)
        df['volume'] = df['volume'].astype(float)
        
        self.logger.info(f"成功获取 {len(df)} 条历史数据")
        
        return df
    
    def get_latest_price(self, symbol: str) -> float:
        """
        获取最新价格
        
        Args:
            symbol: 交易对
            
        Returns:
            最新价格
        """
        ticker: Dict[str, Any] = self.get_ticker(symbol)
        return float(ticker['last'])

