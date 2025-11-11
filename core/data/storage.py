"""
数据存储模块
用于存储和读取历史数据
"""
import pandas as pd
from pathlib import Path
from typing import Optional
import logging


class DataStorage:
    """
    数据存储类
    用于将数据保存到文件或从文件读取
    """
    
    def __init__(self, data_dir: str = None):
        """
        初始化数据存储
        
        Args:
            data_dir: 数据目录路径，如果为None则使用默认路径（core/data_storage）
        """
        if data_dir is None:
            # 默认使用core/data_storage目录（相对于core目录）
            core_dir: Path = Path(__file__).parent.parent
            data_dir = str(core_dir / 'data_storage')
        self.data_dir: Path = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def save_data(self, df: pd.DataFrame, symbol: str, timeframe: str, 
                  filename: Optional[str] = None) -> str:
        """
        保存数据到CSV文件
        
        Args:
            df: 要保存的DataFrame
            symbol: 交易对
            timeframe: 时间周期
            filename: 文件名，如果为None则自动生成
            
        Returns:
            保存的文件路径
        """
        if filename is None:
            # 生成文件名: BTC_USDT_1h.csv
            symbol_clean: str = symbol.replace('/', '_')
            filename = f"{symbol_clean}_{timeframe}.csv"
        
        filepath: Path = self.data_dir / filename
        
        # 保存为CSV
        df.to_csv(filepath)
        self.logger.info(f"数据已保存到: {filepath}")
        
        return str(filepath)
    
    def load_data(self, filename: str) -> pd.DataFrame:
        """
        从CSV文件加载数据
        
        Args:
            filename: 文件名
            
        Returns:
            DataFrame
        """
        filepath: Path = self.data_dir / filename
        
        if not filepath.exists():
            raise FileNotFoundError(f"数据文件不存在: {filepath}")
        
        df: pd.DataFrame = pd.read_csv(filepath, index_col='datetime', parse_dates=True)
        self.logger.info(f"从 {filepath} 加载了 {len(df)} 条数据")
        
        return df
    
    def file_exists(self, filename: str) -> bool:
        """
        检查文件是否存在
        
        Args:
            filename: 文件名
            
        Returns:
            是否存在
        """
        filepath: Path = self.data_dir / filename
        return filepath.exists()

