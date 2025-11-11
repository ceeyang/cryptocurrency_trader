"""
策略配置管理API接口
用于保存、加载、删除用户自定义的策略配置
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import sys
import json
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root: Path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.utils.logger import get_logger

router: APIRouter = APIRouter()
logger = get_logger('strategy_config_api')

# 策略配置文件路径
STRATEGIES_CONFIG_FILE: Path = project_root / 'core' / 'config' / 'strategies.json'


class StrategyConfigRequest(BaseModel):
    """策略配置请求模型"""
    name: str  # 配置名称（用户自定义）
    strategy_name: str  # 策略类型名称（如 SimpleMA, RSI 等）
    params: Dict[str, Any]  # 策略参数
    description: Optional[str] = None  # 配置描述


def load_strategies_config() -> List[Dict[str, Any]]:
    """
    加载策略配置列表
    
    Returns:
        策略配置列表
    """
    if not STRATEGIES_CONFIG_FILE.exists():
        return []
    
    try:
        with open(STRATEGIES_CONFIG_FILE, 'r', encoding='utf-8') as f:
            configs = json.load(f)
            return configs if isinstance(configs, list) else []
    except Exception as e:
        logger.error(f"加载策略配置失败: {e}")
        return []


def save_strategies_config(configs: List[Dict[str, Any]]) -> bool:
    """
    保存策略配置列表
    
    Args:
        configs: 策略配置列表
        
    Returns:
        是否保存成功
    """
    try:
        # 确保目录存在
        STRATEGIES_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        with open(STRATEGIES_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(configs, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"保存策略配置失败: {e}")
        return False


@router.get("/list")
async def get_strategy_configs() -> Dict[str, Any]:
    """
    获取所有策略配置列表
    
    Returns:
        策略配置列表
    """
    configs = load_strategies_config()
    return {
        "success": True,
        "configs": configs
    }


@router.get("/{config_id}")
async def get_strategy_config(config_id: str) -> Dict[str, Any]:
    """
    获取指定策略配置
    
    Args:
        config_id: 配置ID（配置名称）
        
    Returns:
        策略配置信息
    """
    configs = load_strategies_config()
    config = next((c for c in configs if c.get('id') == config_id), None)
    
    if not config:
        raise HTTPException(status_code=404, detail=f"策略配置 {config_id} 不存在")
    
    return {
        "success": True,
        "config": config
    }


@router.post("/")
async def create_strategy_config(request: StrategyConfigRequest) -> Dict[str, Any]:
    """
    创建新的策略配置
    
    Args:
        request: 策略配置请求
        
    Returns:
        创建的策略配置信息
    """
    configs = load_strategies_config()
    
    # 检查配置名称是否已存在
    if any(c.get('name') == request.name for c in configs):
        raise HTTPException(status_code=400, detail=f"策略配置名称 '{request.name}' 已存在")
    
    # 生成配置ID（使用时间戳确保唯一性）
    config_id = f"{request.strategy_name}_{int(datetime.now().timestamp())}"
    
    new_config = {
        "id": config_id,
        "name": request.name,
        "strategy_name": request.strategy_name,
        "params": request.params,
        "description": request.description or "",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    configs.append(new_config)
    
    if save_strategies_config(configs):
        return {
            "success": True,
            "message": "策略配置创建成功",
            "config": new_config
        }
    else:
        raise HTTPException(status_code=500, detail="保存策略配置失败")


@router.put("/{config_id}")
async def update_strategy_config(config_id: str, request: StrategyConfigRequest) -> Dict[str, Any]:
    """
    更新策略配置
    
    Args:
        config_id: 配置ID
        request: 策略配置请求
        
    Returns:
        更新后的策略配置信息
    """
    configs = load_strategies_config()
    config_index = next((i for i, c in enumerate(configs) if c.get('id') == config_id), None)
    
    if config_index is None:
        raise HTTPException(status_code=404, detail=f"策略配置 {config_id} 不存在")
    
    # 检查新名称是否与其他配置冲突
    if request.name != configs[config_index].get('name'):
        if any(c.get('name') == request.name for i, c in enumerate(configs) if i != config_index):
            raise HTTPException(status_code=400, detail=f"策略配置名称 '{request.name}' 已存在")
    
    # 更新配置
    configs[config_index].update({
        "name": request.name,
        "strategy_name": request.strategy_name,
        "params": request.params,
        "description": request.description or configs[config_index].get('description', ''),
        "updated_at": datetime.now().isoformat()
    })
    
    if save_strategies_config(configs):
        return {
            "success": True,
            "message": "策略配置更新成功",
            "config": configs[config_index]
        }
    else:
        raise HTTPException(status_code=500, detail="保存策略配置失败")


@router.delete("/{config_id}")
async def delete_strategy_config(config_id: str) -> Dict[str, Any]:
    """
    删除策略配置
    
    Args:
        config_id: 配置ID
        
    Returns:
        删除结果
    """
    configs = load_strategies_config()
    config_index = next((i for i, c in enumerate(configs) if c.get('id') == config_id), None)
    
    if config_index is None:
        raise HTTPException(status_code=404, detail=f"策略配置 {config_id} 不存在")
    
    deleted_config = configs.pop(config_index)
    
    if save_strategies_config(configs):
        return {
            "success": True,
            "message": "策略配置删除成功",
            "config": deleted_config
        }
    else:
        raise HTTPException(status_code=500, detail="保存策略配置失败")

