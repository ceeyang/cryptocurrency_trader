"""
日志管理模块
提供统一的日志记录功能
"""
import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional
import colorlog


def _resolve_log_path(log_file: str) -> str:
    """
    解析日志文件路径
    如果是相对路径，则相对于core目录
    
    Args:
        log_file: 日志文件路径
        
    Returns:
        解析后的绝对路径
    """
    log_path: Path = Path(log_file)
    if log_path.is_absolute():
        return str(log_path)
    
    # 相对路径，相对于core目录
    core_dir: Path = Path(__file__).parent.parent
    return str(core_dir / log_file)


def get_logger(name: str = 'trader', log_level: str = 'INFO', 
               log_file: Optional[str] = None) -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR)
        log_file: 日志文件路径，如果为None则不写入文件
        
    Returns:
        配置好的日志记录器
    """
    logger: logging.Logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 控制台处理器（带颜色）
    console_handler: logging.StreamHandler = colorlog.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # 控制台格式（带颜色）
    console_formatter: colorlog.ColoredFormatter = colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器（如果指定了日志文件）
    if log_file:
        # 解析日志文件路径
        resolved_log_file: str = _resolve_log_path(log_file)
        log_path: Path = Path(resolved_log_file)
        # 确保日志目录存在
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 使用轮转文件处理器
        file_handler: RotatingFileHandler = RotatingFileHandler(
            resolved_log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
        
        # 文件格式（不带颜色）
        file_formatter: logging.Formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger

