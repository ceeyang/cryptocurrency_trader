"""
配置管理API接口
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import sys
from pathlib import Path
import yaml

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.config import load_config, get_config_value
from core.utils.logger import get_logger

router: APIRouter = APIRouter()
logger = get_logger('config_api')


@router.get("/")
async def get_config() -> Dict[str, Any]:
    """
    获取当前配置
    
    Returns:
        配置字典
    """
    try:
        config = load_config()
        return {"success": True, "config": config}
    except Exception as e:
        logger.error(f"获取配置失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{key_path:path}")
async def get_config_value_api(key_path: str) -> Dict[str, Any]:
    """
    获取配置值（支持点号分隔的路径）
    
    Args:
        key_path: 配置键路径，如 'trading.symbol'
        
    Returns:
        配置值
    """
    try:
        config = load_config()
        value = get_config_value(config, key_path)
        return {"success": True, "key": key_path, "value": value}
    except Exception as e:
        logger.error(f"获取配置值失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class UpdateConfigRequest(BaseModel):
    """更新配置请求模型"""
    config: Dict[str, Any]


@router.put("/")
async def update_config(request: UpdateConfigRequest) -> Dict[str, Any]:
    """
    更新配置
    
    Args:
        request: 配置更新请求
        
    Returns:
        更新结果
    """
    try:
        config_path: Path = project_root / "core" / "config" / "config.yaml"
        
        # 读取现有配置
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                existing_config: Dict[str, Any] = yaml.safe_load(f) or {}
        else:
            existing_config = {}
        
        # 合并配置
        def deep_merge(base: Dict[str, Any], update: Dict[str, Any]) -> Dict[str, Any]:
            """深度合并字典"""
            result: Dict[str, Any] = base.copy()
            for key, value in update.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result
        
        merged_config = deep_merge(existing_config, request.config)
        
        # 保存配置
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(merged_config, f, allow_unicode=True, default_flow_style=False)
        
        logger.info("配置已更新")
        
        return {"success": True, "message": "配置已更新", "config": merged_config}
        
    except Exception as e:
        logger.error(f"更新配置失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

