"""
辅助函数模块
提供各种工具函数
"""
from typing import Optional, Union
from decimal import Decimal, ROUND_DOWN


def format_price(price: Union[float, Decimal, str], precision: int = 8) -> str:
    """
    格式化价格
    
    Args:
        price: 价格
        precision: 小数位数
        
    Returns:
        格式化后的价格字符串
    """
    if isinstance(price, str):
        price = Decimal(price)
    elif isinstance(price, float):
        price = Decimal(str(price))
    
    return str(price.quantize(Decimal('0.1') ** precision, rounding=ROUND_DOWN))


def format_amount(amount: Union[float, Decimal, str], precision: int = 8) -> str:
    """
    格式化数量
    
    Args:
        amount: 数量
        precision: 小数位数
        
    Returns:
        格式化后的数量字符串
    """
    return format_price(amount, precision)


def calculate_percentage(value1: float, value2: float) -> float:
    """
    计算百分比
    
    Args:
        value1: 第一个值
        value2: 第二个值
        
    Returns:
        百分比值
    """
    if value2 == 0:
        return 0.0
    return ((value1 - value2) / value2) * 100.0


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    安全除法，避免除零错误
    
    Args:
        numerator: 分子
        denominator: 分母
        default: 默认值（当分母为0时返回）
        
    Returns:
        除法结果
    """
    if denominator == 0:
        return default
    return numerator / denominator

