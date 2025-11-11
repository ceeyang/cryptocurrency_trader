"""
配置管理模块
负责加载和管理配置文件
"""
import os
import yaml
from typing import Dict, Any, List
from pathlib import Path
from dotenv import load_dotenv


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径，如果为None则使用默认路径
        
    Returns:
        配置字典
    """
    # 加载环境变量
    project_root: Path = Path(__file__).parent.parent.parent
    # 配置文件现在在 core/config 目录
    env_path: Path = project_root / 'core' / 'config' / '.env'
    if env_path.exists():
        load_dotenv(env_path)
    
    # 确定配置文件路径
    if config_path is None:
        config_path = project_root / 'core' / 'config' / 'config.yaml'
    else:
        config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    # 读取YAML配置
    with open(config_path, 'r', encoding='utf-8') as f:
        config: Dict[str, Any] = yaml.safe_load(f)
    
    # 替换环境变量
    config = _replace_env_vars(config)
    
    return config


def _replace_env_vars(obj: Any) -> Any:
    """
    递归替换配置中的环境变量
    
    Args:
        obj: 配置对象
        
    Returns:
        替换后的配置对象
    """
    if isinstance(obj, dict):
        return {key: _replace_env_vars(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [_replace_env_vars(item) for item in obj]
    elif isinstance(obj, str) and obj.startswith('${') and obj.endswith('}'):
        # 提取环境变量名
        env_var: str = obj[2:-1]
        return os.getenv(env_var, obj)  # 如果环境变量不存在，返回原值
    else:
        return obj


def get_config_value(config: Dict[str, Any], key_path: str, default: Any = None) -> Any:
    """
    从配置中获取值，支持点号分隔的路径
    
    Args:
        config: 配置字典
        key_path: 键路径，如 'exchange.name'
        default: 默认值
        
    Returns:
        配置值
    """
    keys: List[str] = key_path.split('.')
    value: Any = config
    
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default
    
    return value

