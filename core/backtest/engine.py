"""
回测引擎
负责执行策略回测
"""
import pandas as pd
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from ..strategy.base import BaseStrategy, Signal
from ..risk.position import PositionManager
from ..risk.capital import CapitalManager
from ..risk.stop_loss import StopLossManager
from ..utils.helpers import safe_divide


class BacktestEngine:
    """
    回测引擎
    使用历史数据回测交易策略
    """
    
    def __init__(self, strategy: BaseStrategy, initial_capital: float = 10000.0,
                 commission: float = 0.001, stop_loss_percent: float = 0.02,
                 take_profit_percent: float = 0.05, position_size_percent: float = 0.2,
                 leverage: float = 1.0):
        """
        初始化回测引擎
        
        Args:
            strategy: 交易策略
            initial_capital: 初始资金（或分配给该币种的资金）
            commission: 手续费率（0.001 = 0.1%）
            stop_loss_percent: 止损百分比
            take_profit_percent: 止盈百分比
            position_size_percent: 开仓比例（0.2 = 20%，使用分配资金的比例）
            leverage: 杠杆倍数（1.0 = 无杠杆）
        """
        self.strategy: BaseStrategy = strategy
        self.initial_capital: float = initial_capital
        self.commission: float = commission
        self.position_size_percent: float = position_size_percent
        self.leverage: float = leverage
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        
        # 初始化管理器
        self.capital_manager: CapitalManager = CapitalManager(initial_capital)
        self.position_manager: PositionManager = PositionManager()
        self.stop_loss_manager: StopLossManager = StopLossManager(
            stop_loss_percent, take_profit_percent
        )
        
        # 回测记录
        self.trades: List[Dict[str, Any]] = []  # 交易记录
        self.equity_curve: List[Dict[str, Any]] = []  # 资金曲线
    
    def run(self, data: pd.DataFrame, symbol: str = 'BTC/USDT') -> Dict[str, Any]:
        """
        运行回测
        
        Args:
            data: 历史数据DataFrame
            symbol: 交易对
            
        Returns:
            回测结果字典
        """
        self.logger.info(f"开始回测: 策略={self.strategy.name}, 数据量={len(data)}")
        
        # 准备数据（计算技术指标）
        data = self.strategy.prepare_data(data)
        
        # 重置管理器
        self.capital_manager.reset()
        self.position_manager = PositionManager()
        self.trades = []
        self.equity_curve = []
        
        # 遍历数据，执行回测
        for i in range(1, len(data)):
            current_data: pd.DataFrame = data.iloc[:i+1]
            current_row: pd.Series = data.iloc[i]
            previous_row: pd.Series = data.iloc[i-1]
            
            current_price: float = float(current_row['close'])
            current_time: datetime = current_row.name if hasattr(current_row, 'name') else datetime.now()
            
            # 检查止损止盈
            self._check_stop_loss_take_profit(symbol, current_price, current_time)
            
            # 生成交易信号
            signal: Signal = self.strategy.generate_signal(current_data)
            
            # 处理交易信号
            if signal == Signal.BUY:
                self._handle_buy_signal(symbol, current_price, current_time)
            elif signal == Signal.SELL:
                self._handle_sell_signal(symbol, current_price, current_time)
            
            # 更新仓位信息
            if self.position_manager.has_position(symbol):
                self.position_manager.update_position(symbol, current_price)
            
            # 记录资金曲线
            self._record_equity(current_time, current_price)
        
        # 平掉所有剩余仓位
        if self.position_manager.has_position(symbol):
            final_price: float = float(data.iloc[-1]['close'])
            final_time: datetime = data.iloc[-1].name if hasattr(data.iloc[-1], 'name') else datetime.now()
            self._handle_sell_signal(symbol, final_price, final_time)
        
        # 生成回测报告
        results: Dict[str, Any] = self._generate_results(data, symbol)
        
        self.logger.info(f"回测完成: 总收益率={results['total_return']:.2f}%")
        
        return results
    
    def _get_total_equity(self, current_price: float) -> float:
        """
        获取当前账户总资金（现金 + 持仓市值）
        
        Args:
            current_price: 当前价格（用于计算持仓市值）
            
        Returns:
            账户总资金
        """
        # 获取当前现金
        cash: float = self.capital_manager.get_capital()
        
        # 计算持仓市值
        positions: Dict[str, Dict] = self.position_manager.get_all_positions()
        position_value: float = 0.0
        for pos_symbol, position in positions.items():
            # 更新持仓信息
            self.position_manager.update_position(pos_symbol, current_price)
            # 持仓市值 = 当前价格 * 数量
            position_value += position.get('amount', 0) * current_price
        
        # 总资金 = 现金 + 持仓市值
        total_equity: float = cash + position_value
        
        return total_equity
    
    def _handle_buy_signal(self, symbol: str, price: float, timestamp: datetime) -> None:
        """
        处理买入信号
        
        Args:
            symbol: 交易对
            price: 当前价格
            timestamp: 时间戳
        """
        # 如果已经持有仓位，不重复买入
        if self.position_manager.has_position(symbol):
            return
        
        # 获取当前账户总资金（现金 + 持仓市值）
        # 这样每次开仓都基于最新的账户总资金计算
        total_equity: float = self._get_total_equity(price)
        
        # 计算仓位大小（使用账户总资金的开仓比例）
        # 可用资金 = 账户总资金 * 开仓比例
        available_capital: float = total_equity * self.position_size_percent
        
        # 考虑杠杆倍数
        position_capital: float = available_capital * self.leverage
        
        # 计算可以购买的数量
        position_size: float = position_capital / price
        
        # 实际需要支付的资金（不考虑杠杆，因为杠杆是借来的）
        position_value: float = available_capital
        
        # 检查现金是否足够（需要检查现金，因为持仓市值不能直接用于支付）
        current_cash: float = self.capital_manager.get_capital()
        if position_value > current_cash:
            self.logger.warning(
                f"现金不足，无法买入: 需要 {position_value:.2f}, 可用现金 {current_cash:.2f}, "
                f"账户总资金 {total_equity:.2f}"
            )
            return
        
        # 计算手续费（基于实际仓位价值，考虑杠杆）
        commission_cost: float = (position_capital * self.commission)
        
        # 开仓
        stop_loss: float = self.stop_loss_manager.calculate_stop_loss(price, is_long=True)
        take_profit: float = self.stop_loss_manager.calculate_take_profit(price, is_long=True)
        
        if self.position_manager.open_position(symbol, position_size, price, stop_loss, take_profit):
            # 扣除资金和手续费
            total_cost: float = position_value + commission_cost
            self.capital_manager.update_capital(-total_cost)
            
            self.logger.info(
                f"开仓: 账户总资金={total_equity:.2f}, 开仓比例={self.position_size_percent*100:.1f}%, "
                f"开仓金额={position_value:.2f}, 杠杆={self.leverage}x, 仓位价值={position_capital:.2f}"
            )
            
            # 记录交易
            self.trades.append({
                'timestamp': timestamp,
                'symbol': symbol,
                'side': 'buy',
                'price': price,
                'amount': position_size,
                'value': position_value,
                'commission': commission_cost,
                'total_equity': total_equity  # 记录开仓时的账户总资金
            })
    
    def _handle_sell_signal(self, symbol: str, price: float, timestamp: datetime) -> None:
        """
        处理卖出信号
        
        Args:
            symbol: 交易对
            price: 当前价格
            timestamp: 时间戳
        """
        # 如果没有持仓，不执行卖出
        if not self.position_manager.has_position(symbol):
            return
        
        # 平仓
        position_info: Optional[Dict] = self.position_manager.close_position(symbol, price)
        if position_info:
            # 计算收益
            position_value: float = position_info['amount'] * price
            commission_cost: float = position_value * self.commission
            net_pnl: float = position_info['pnl'] - commission_cost
            
            # 更新资金（平仓后资金会增加）
            self.capital_manager.update_capital(position_value - commission_cost)
            
            # 获取平仓后的账户总资金（用于下次开仓计算）
            total_equity_after: float = self._get_total_equity(price)
            
            self.logger.info(
                f"平仓: 盈亏={net_pnl:.2f}, 平仓后账户总资金={total_equity_after:.2f}"
            )
            
            # 记录交易
            self.trades.append({
                'timestamp': timestamp,
                'symbol': symbol,
                'side': 'sell',
                'price': price,
                'amount': position_info['amount'],
                'value': position_value,
                'commission': commission_cost,
                'pnl': net_pnl,
                'pnl_percent': position_info['pnl_percent'],
                'total_equity_after': total_equity_after  # 记录平仓后的账户总资金
            })
    
    def _check_stop_loss_take_profit(self, symbol: str, current_price: float, timestamp: datetime) -> None:
        """
        检查止损止盈
        
        Args:
            symbol: 交易对
            current_price: 当前价格
            timestamp: 时间戳
        """
        if not self.position_manager.has_position(symbol):
            return
        
        position: Dict = self.position_manager.get_position(symbol)
        entry_price: float = position['entry_price']
        stop_loss: Optional[float] = position.get('stop_loss')
        take_profit: Optional[float] = position.get('take_profit')
        
        # 检查止损
        if stop_loss and self.stop_loss_manager.check_stop_loss(current_price, stop_loss, is_long=True):
            self._handle_sell_signal(symbol, current_price, timestamp)
            return
        
        # 检查止盈
        if take_profit and self.stop_loss_manager.check_take_profit(current_price, take_profit, is_long=True):
            self._handle_sell_signal(symbol, current_price, timestamp)
    
    def _record_equity(self, timestamp: datetime, price: float) -> None:
        """
        记录资金曲线
        
        Args:
            timestamp: 时间戳
            price: 当前价格
        """
        # 获取当前现金（已扣除买入成本）
        cash: float = self.capital_manager.get_capital()
        
        # 计算持仓市值
        positions: Dict[str, Dict] = self.position_manager.get_all_positions()
        position_value: float = 0.0
        for symbol, position in positions.items():
            self.position_manager.update_position(symbol, price)
            # 持仓市值 = 当前价格 * 数量
            position_value += position.get('amount', 0) * price
        
        # 总资金 = 现金 + 持仓市值
        equity: float = cash + position_value
        
        self.equity_curve.append({
            'timestamp': timestamp,
            'equity': equity,
            'price': price
        })
    
    def _generate_results(self, data: pd.DataFrame, symbol: str) -> Dict[str, Any]:
        """
        生成回测结果
        
        Args:
            data: 历史数据
            symbol: 交易对
            
        Returns:
            回测结果字典
        """
        # 获取最终账户总资金（现金 + 持仓市值）
        final_price: float = float(data.iloc[-1]['close'])
        final_total_equity: float = self._get_total_equity(final_price)
        final_cash: float = self.capital_manager.get_capital()
        
        # 计算总收益率（基于初始资金）
        total_return: float = ((final_total_equity - self.initial_capital) / self.initial_capital) * 100.0
        
        # 计算交易统计
        buy_trades: List[Dict] = [t for t in self.trades if t['side'] == 'buy']
        sell_trades: List[Dict] = [t for t in self.trades if t['side'] == 'sell']
        
        # 计算盈亏统计
        profitable_trades: List[Dict] = [t for t in sell_trades if t.get('pnl', 0) > 0]
        losing_trades: List[Dict] = [t for t in sell_trades if t.get('pnl', 0) <= 0]
        
        total_pnl: float = sum(t.get('pnl', 0) for t in sell_trades)
        total_commission: float = sum(t.get('commission', 0) for t in self.trades)
        
        # 计算最大回撤
        max_drawdown: float = self._calculate_max_drawdown()
        
        # 计算胜率
        win_rate: float = safe_divide(len(profitable_trades), len(sell_trades), 0.0) * 100.0
        
        results: Dict[str, Any] = {
            'initial_capital': self.initial_capital,
            'final_capital': final_total_equity,  # 使用最终账户总资金
            'final_cash': final_cash,  # 最终现金
            'total_return': total_return,
            'total_pnl': total_pnl,
            'total_commission': total_commission,
            'total_trades': len(sell_trades),
            'buy_trades': len(buy_trades),
            'sell_trades': len(sell_trades),
            'profitable_trades': len(profitable_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'max_drawdown': max_drawdown,
            'trades': self.trades,
            'equity_curve': self.equity_curve
        }
        
        return results
    
    def _calculate_max_drawdown(self) -> float:
        """
        计算最大回撤
        
        Returns:
            最大回撤百分比
        """
        if not self.equity_curve:
            return 0.0
        
        equities: List[float] = [e['equity'] for e in self.equity_curve]
        peak: float = equities[0]
        max_dd: float = 0.0
        
        for equity in equities:
            if equity > peak:
                peak = equity
            dd: float = ((peak - equity) / peak) * 100.0
            if dd > max_dd:
                max_dd = dd
        
        return max_dd

