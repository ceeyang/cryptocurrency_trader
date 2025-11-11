"""
时间周期工具模块
定义和支持的时间周期
"""
from typing import List, Dict, Any


# 支持的时间周期列表
SUPPORTED_TIMEFRAMES: List[str] = [
    '1m',   # 1分钟
    '5m',   # 5分钟
    '15m',  # 15分钟
    '30m',  # 30分钟
    '1h',   # 1小时
    '4h',   # 4小时
    '1d',   # 1天
    '1w',   # 1周
]

# 时间周期显示名称映射
TIMEFRAME_DISPLAY_NAMES: Dict[str, str] = {
    '1m': '1分钟',
    '5m': '5分钟',
    '15m': '15分钟',
    '30m': '30分钟',
    '1h': '1小时',
    '4h': '4小时',
    '1d': '1天',
    '1w': '1周',
}

# 时间周期描述
TIMEFRAME_DESCRIPTIONS: Dict[str, str] = {
    '1m': '1分钟K线，适合高频交易和短期策略',
    '5m': '5分钟K线，适合短期交易策略',
    '15m': '15分钟K线，适合中短期交易策略',
    '30m': '30分钟K线，适合中短期交易策略',
    '1h': '1小时K线，适合中期交易策略（推荐）',
    '4h': '4小时K线，适合中长期交易策略',
    '1d': '1天K线，适合长期交易策略',
    '1w': '1周K线，适合超长期交易策略',
}


def is_valid_timeframe(timeframe: str) -> bool:
    """
    检查时间周期是否有效
    
    Args:
        timeframe: 时间周期字符串
        
    Returns:
        是否有效
    """
    return timeframe in SUPPORTED_TIMEFRAMES


def get_timeframe_display_name(timeframe: str) -> str:
    """
    获取时间周期的显示名称
    
    Args:
        timeframe: 时间周期字符串
        
    Returns:
        显示名称
    """
    return TIMEFRAME_DISPLAY_NAMES.get(timeframe, timeframe)


def get_timeframe_description(timeframe: str) -> str:
    """
    获取时间周期的描述
    
    Args:
        timeframe: 时间周期字符串
        
    Returns:
        描述信息
    """
    return TIMEFRAME_DESCRIPTIONS.get(timeframe, '')


def get_all_timeframes() -> List[Dict[str, str]]:
    """
    获取所有时间周期信息
    
    Returns:
        时间周期信息列表
    """
    return [
        {
            'value': tf,
            'display_name': get_timeframe_display_name(tf),
            'description': get_timeframe_description(tf)
        }
        for tf in SUPPORTED_TIMEFRAMES
    ]

