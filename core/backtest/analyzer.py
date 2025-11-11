"""
回测分析器
分析回测结果并生成报告
"""
from typing import Dict, Any
import pandas as pd
import logging


class BacktestAnalyzer:
    """
    回测分析器
    分析回测结果，生成统计报告
    """
    
    def __init__(self):
        """
        初始化回测分析器
        """
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def analyze(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析回测结果
        
        Args:
            results: 回测结果字典
            
        Returns:
            分析结果字典
        """
        analysis: Dict[str, Any] = {
            'summary': self._generate_summary(results),
            'trade_analysis': self._analyze_trades(results),
            'equity_analysis': self._analyze_equity(results)
        }
        
        return analysis
    
    def _generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成摘要统计
        
        Args:
            results: 回测结果
            
        Returns:
            摘要统计字典
        """
        return {
            '初始资金': f"{results['initial_capital']:.2f}",
            '最终资金': f"{results['final_capital']:.2f}",
            '总收益率': f"{results['total_return']:.2f}%",
            '总盈亏': f"{results['total_pnl']:.2f}",
            '总手续费': f"{results['total_commission']:.2f}",
            '交易次数': results['total_trades'],
            '盈利次数': results['profitable_trades'],
            '亏损次数': results['losing_trades'],
            '胜率': f"{results['win_rate']:.2f}%",
            '最大回撤': f"{results['max_drawdown']:.2f}%"
        }
    
    def _analyze_trades(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析交易
        
        Args:
            results: 回测结果
            
        Returns:
            交易分析字典
        """
        trades: List[Dict] = results.get('trades', [])
        sell_trades: List[Dict] = [t for t in trades if t['side'] == 'sell']
        
        if not sell_trades:
            return {'message': '没有交易记录'}
        
        pnls: List[float] = [t.get('pnl', 0) for t in sell_trades]
        
        return {
            '平均盈亏': f"{sum(pnls) / len(pnls):.2f}" if pnls else "0.00",
            '最大盈利': f"{max(pnls):.2f}" if pnls else "0.00",
            '最大亏损': f"{min(pnls):.2f}" if pnls else "0.00",
            '平均盈利': f"{sum([p for p in pnls if p > 0]) / len([p for p in pnls if p > 0]):.2f}" if any(p > 0 for p in pnls) else "0.00",
            '平均亏损': f"{sum([p for p in pnls if p <= 0]) / len([p for p in pnls if p <= 0]):.2f}" if any(p <= 0 for p in pnls) else "0.00"
        }
    
    def _analyze_equity(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析资金曲线
        
        Args:
            results: 回测结果
            
        Returns:
            资金曲线分析字典
        """
        equity_curve: List[Dict] = results.get('equity_curve', [])
        
        if not equity_curve:
            return {'message': '没有资金曲线数据'}
        
        equities: List[float] = [e['equity'] for e in equity_curve]
        
        return {
            '最高资金': f"{max(equities):.2f}",
            '最低资金': f"{min(equities):.2f}",
            '最终资金': f"{equities[-1]:.2f}"
        }
    
    def print_report(self, results: Dict[str, Any]) -> None:
        """
        打印回测报告
        
        Args:
            results: 回测结果
        """
        analysis: Dict[str, Any] = self.analyze(results)
        
        print("\n" + "="*50)
        print("回测报告")
        print("="*50)
        
        print("\n【摘要统计】")
        for key, value in analysis['summary'].items():
            print(f"  {key}: {value}")
        
        print("\n【交易分析】")
        for key, value in analysis['trade_analysis'].items():
            print(f"  {key}: {value}")
        
        print("\n【资金曲线分析】")
        for key, value in analysis['equity_analysis'].items():
            print(f"  {key}: {value}")
        
        print("\n" + "="*50)

