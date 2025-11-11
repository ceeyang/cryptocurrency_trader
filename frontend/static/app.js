// 前端JavaScript代码
const API_BASE = 'http://localhost:8000/api';

let equityChart = null;
let marketChart = null;
let dashboardInterval = null;
let marketInterval = null;

// 切换标签页
function switchTab(tabName) {
    // 清除所有定时器
    if (dashboardInterval) {
        clearInterval(dashboardInterval);
        dashboardInterval = null;
    }
    if (marketInterval) {
        clearInterval(marketInterval);
        marketInterval = null;
    }
    
    // 隐藏所有内容
    document.querySelectorAll('.content').forEach(content => {
        content.classList.remove('active');
    });
    
    // 移除所有标签的active类
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // 显示选中的内容
    document.getElementById(tabName).classList.add('active');
    
    // 激活选中的标签
    event.target.classList.add('active');
    
    // 根据标签页加载相应数据
    if (tabName === 'dashboard') {
        loadDashboard();
        dashboardInterval = setInterval(loadDashboard, 5000); // 每5秒更新
    } else if (tabName === 'market') {
        loadMarketData();
        marketInterval = setInterval(loadMarketData, 10000); // 每10秒更新
    } else if (tabName === 'strategy') {
        loadStrategies();
    }
}

// 运行回测
document.getElementById('backtestForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const btn = document.getElementById('runBacktestBtn');
    btn.disabled = true;
    btn.textContent = '运行中...';
    
    const formData = {
        symbol: document.getElementById('symbol').value,
        timeframe: document.getElementById('timeframe').value,
        start_date: document.getElementById('startDate').value,
        end_date: document.getElementById('endDate').value,
        initial_capital: parseFloat(document.getElementById('initialCapital').value),
        commission: parseFloat(document.getElementById('commission').value),
        stop_loss: parseFloat(document.getElementById('stopLoss').value),
        take_profit: parseFloat(document.getElementById('takeProfit').value),
        strategy_name: document.getElementById('strategyName').value,
        strategy_params: {
            fast_period: parseInt(document.getElementById('fastPeriod').value),
            slow_period: parseInt(document.getElementById('slowPeriod').value)
        }
    };
    
    try {
        const response = await fetch(`${API_BASE}/backtest/run`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result.results);
        } else {
            alert('回测失败: ' + (result.error || result.message));
        }
    } catch (error) {
        alert('请求失败: ' + error.message);
    } finally {
        btn.disabled = false;
        btn.textContent = '运行回测';
    }
});

// 显示回测结果
function displayResults(results) {
    document.getElementById('results').style.display = 'block';
    
    // 显示统计信息
    const summary = results.summary;
    const statsGrid = document.getElementById('statsGrid');
    statsGrid.innerHTML = `
        <div class="stat-card">
            <h3>初始资金</h3>
            <div class="value">${summary.initial_capital.toFixed(2)}</div>
        </div>
        <div class="stat-card">
            <h3>最终资金</h3>
            <div class="value">${summary.final_capital.toFixed(2)}</div>
        </div>
        <div class="stat-card">
            <h3>总收益率</h3>
            <div class="value ${summary.total_return >= 0 ? 'positive' : 'negative'}">
                ${summary.total_return.toFixed(2)}%
            </div>
        </div>
        <div class="stat-card">
            <h3>总盈亏</h3>
            <div class="value ${summary.total_pnl >= 0 ? 'positive' : 'negative'}">
                ${summary.total_pnl.toFixed(2)}
            </div>
        </div>
        <div class="stat-card">
            <h3>交易次数</h3>
            <div class="value">${summary.total_trades}</div>
        </div>
        <div class="stat-card">
            <h3>胜率</h3>
            <div class="value">${summary.win_rate.toFixed(2)}%</div>
        </div>
        <div class="stat-card">
            <h3>最大回撤</h3>
            <div class="value negative">${summary.max_drawdown.toFixed(2)}%</div>
        </div>
        <div class="stat-card">
            <h3>总手续费</h3>
            <div class="value">${summary.total_commission.toFixed(2)}</div>
        </div>
    `;
    
    // 绘制资金曲线
    drawEquityChart(results.equity_curve);
    
    // 显示交易记录
    displayTrades(results.trades);
}

// 绘制资金曲线
function drawEquityChart(equityCurve) {
    const ctx = document.getElementById('equityChart').getContext('2d');
    
    // 销毁旧图表
    if (equityChart) {
        equityChart.destroy();
    }
    
    const labels = equityCurve.map(e => {
        const date = new Date(e.timestamp);
        return date.toLocaleDateString('zh-CN');
    });
    
    const equityData = equityCurve.map(e => e.equity);
    const priceData = equityCurve.map(e => e.price);
    
    equityChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: '资金曲线',
                    data: equityData,
                    borderColor: 'rgb(102, 126, 234)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    yAxisID: 'y',
                    tension: 0.1
                },
                {
                    label: '价格',
                    data: priceData,
                    borderColor: 'rgb(118, 75, 162)',
                    backgroundColor: 'rgba(118, 75, 162, 0.1)',
                    yAxisID: 'y1',
                    tension: 0.1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: '时间'
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: '资金 (USDT)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: '价格 (USDT)'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            }
        }
    });
}

// 显示交易记录
function displayTrades(trades) {
    const tbody = document.getElementById('tradesBody');
    tbody.innerHTML = '';
    
    // 只显示卖出交易（包含盈亏信息）
    const sellTrades = trades.filter(t => t.side === 'sell');
    
    sellTrades.forEach(trade => {
        const row = document.createElement('tr');
        const date = new Date(trade.timestamp);
        const pnl = trade.pnl || 0;
        const pnlPercent = trade.pnl_percent || 0;
        
        row.innerHTML = `
            <td>${date.toLocaleString('zh-CN')}</td>
            <td><span style="color: ${trade.side === 'buy' ? '#10b981' : '#ef4444'}">
                ${trade.side === 'buy' ? '买入' : '卖出'}
            </span></td>
            <td>${trade.price.toFixed(2)}</td>
            <td>${trade.amount.toFixed(6)}</td>
            <td class="${pnl >= 0 ? 'positive' : 'negative'}">
                ${pnl >= 0 ? '+' : ''}${pnl.toFixed(2)}
            </td>
            <td class="${pnlPercent >= 0 ? 'positive' : 'negative'}">
                ${pnlPercent >= 0 ? '+' : ''}${pnlPercent.toFixed(2)}%
            </td>
        `;
        tbody.appendChild(row);
    });
}

// 加载配置
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE}/config/`);
        const result = await response.json();
        
        if (result.success) {
            const editor = document.getElementById('configEditor');
            editor.value = JSON.stringify(result.config, null, 2);
        } else {
            alert('加载配置失败');
        }
    } catch (error) {
        alert('请求失败: ' + error.message);
    }
}

// 保存配置
async function saveConfig() {
    try {
        const editor = document.getElementById('configEditor');
        const config = JSON.parse(editor.value);
        
        const response = await fetch(`${API_BASE}/config/`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ config: config })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('配置已保存');
        } else {
            alert('保存配置失败');
        }
    } catch (error) {
        alert('保存失败: ' + error.message);
    }
}

// 加载仪表板数据
async function loadDashboard() {
    try {
        const response = await fetch(`${API_BASE}/monitor/dashboard`);
        const result = await response.json();
        
        if (result.success) {
            const content = document.getElementById('dashboardContent');
            content.innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>交易所</h3>
                        <div class="value">${result.exchange.name.toUpperCase()}</div>
                        <div style="font-size: 12px; margin-top: 5px;">
                            ${result.exchange.sandbox ? '测试环境' : '实盘环境'}
                        </div>
                    </div>
                    <div class="stat-card">
                        <h3>交易对</h3>
                        <div class="value">${result.trading.symbol}</div>
                    </div>
                    <div class="stat-card">
                        <h3>时间周期</h3>
                        <div class="value">${result.trading.timeframe}</div>
                    </div>
                    <div class="stat-card">
                        <h3>初始资金</h3>
                        <div class="value">${result.trading.initial_capital.toFixed(2)}</div>
                    </div>
                    <div class="stat-card">
                        <h3>当前策略</h3>
                        <div class="value">${result.strategy.name}</div>
                    </div>
                    <div class="stat-card">
                        <h3>止损比例</h3>
                        <div class="value">${(result.risk.stop_loss * 100).toFixed(1)}%</div>
                    </div>
                    <div class="stat-card">
                        <h3>止盈比例</h3>
                        <div class="value">${(result.risk.take_profit * 100).toFixed(1)}%</div>
                    </div>
                    <div class="stat-card">
                        <h3>最大回撤</h3>
                        <div class="value">${(result.risk.max_drawdown * 100).toFixed(1)}%</div>
                    </div>
                </div>
                <div style="margin-top: 20px; padding: 15px; background: #f5f5f5; border-radius: 5px;">
                    <h3 style="margin-bottom: 10px;">策略参数</h3>
                    <pre style="background: white; padding: 10px; border-radius: 5px; overflow-x: auto;">${JSON.stringify(result.strategy.params, null, 2)}</pre>
                </div>
            `;
        } else {
            document.getElementById('dashboardContent').innerHTML = '<p style="color: red;">加载失败: ' + (result.error || '未知错误') + '</p>';
        }
    } catch (error) {
        document.getElementById('dashboardContent').innerHTML = '<p style="color: red;">请求失败: ' + error.message + '</p>';
    }
}

// 加载实时行情数据
async function loadMarketData() {
    const symbol = document.getElementById('marketSymbol').value;
    const timeframe = document.getElementById('marketTimeframe').value;
    
    try {
        // 获取行情
        const tickerResponse = await fetch(`${API_BASE}/exchange/ticker/${symbol}`);
        const tickerResult = await tickerResponse.json();
        
        if (tickerResult.success) {
            const ticker = tickerResult.ticker;
            const tickerInfo = document.getElementById('tickerInfo');
            tickerInfo.innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>最新价格</h3>
                        <div class="value">${ticker.last.toFixed(2)}</div>
                    </div>
                    <div class="stat-card">
                        <h3>买一价</h3>
                        <div class="value">${ticker.bid.toFixed(2)}</div>
                    </div>
                    <div class="stat-card">
                        <h3>卖一价</h3>
                        <div class="value">${ticker.ask.toFixed(2)}</div>
                    </div>
                    <div class="stat-card">
                        <h3>24h最高</h3>
                        <div class="value">${ticker.high.toFixed(2)}</div>
                    </div>
                    <div class="stat-card">
                        <h3>24h最低</h3>
                        <div class="value">${ticker.low.toFixed(2)}</div>
                    </div>
                    <div class="stat-card">
                        <h3>24h成交量</h3>
                        <div class="value">${ticker.volume.toFixed(2)}</div>
                    </div>
                </div>
            `;
        }
        
        // 获取K线数据
        const ohlcvResponse = await fetch(`${API_BASE}/exchange/ohlcv/${symbol}?timeframe=${timeframe}&limit=100`);
        const ohlcvResult = await ohlcvResponse.json();
        
        if (ohlcvResult.success) {
            drawMarketChart(ohlcvResult.data, symbol, timeframe);
        }
    } catch (error) {
        console.error('加载行情数据失败:', error);
    }
}

// 绘制市场K线图
function drawMarketChart(data, symbol, timeframe) {
    const ctx = document.getElementById('marketChart').getContext('2d');
    
    // 销毁旧图表
    if (marketChart) {
        marketChart.destroy();
    }
    
    const labels = data.map(d => {
        const date = new Date(d.timestamp);
        return date.toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit' });
    });
    
    marketChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: '收盘价',
                    data: data.map(d => d.close),
                    borderColor: 'rgb(102, 126, 234)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.1
                },
                {
                    label: '最高价',
                    data: data.map(d => d.high),
                    borderColor: 'rgb(118, 75, 162)',
                    backgroundColor: 'rgba(118, 75, 162, 0.1)',
                    tension: 0.1,
                    borderDash: [5, 5]
                },
                {
                    label: '最低价',
                    data: data.map(d => d.low),
                    borderColor: 'rgb(239, 68, 68)',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.1,
                    borderDash: [5, 5]
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: '时间'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: '价格 (USDT)'
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                title: {
                    display: true,
                    text: `${symbol} - ${timeframe}`
                }
            }
        }
    });
}

// 加载策略列表
async function loadStrategies() {
    try {
        const response = await fetch(`${API_BASE}/strategy/list`);
        const result = await response.json();
        
        if (result.success) {
            const strategiesList = document.getElementById('strategiesList');
            const strategySelect = document.getElementById('strategySelect');
            
            // 显示策略列表
            strategiesList.innerHTML = result.strategies.map(s => `
                <div style="padding: 15px; margin-bottom: 10px; background: #f5f5f5; border-radius: 5px;">
                    <h3 style="margin-bottom: 5px;">${s.display_name}</h3>
                    <p style="color: #666; margin-bottom: 10px;">${s.description}</p>
                    <div style="font-size: 12px; color: #999;">
                        <strong>参数:</strong> ${Object.keys(s.params).join(', ')}
                    </div>
                </div>
            `).join('');
            
            // 填充策略选择下拉框
            strategySelect.innerHTML = '<option value="">请选择策略</option>' +
                result.strategies.map(s => 
                    `<option value="${s.name}">${s.display_name}</option>`
                ).join('');
        }
    } catch (error) {
        console.error('加载策略列表失败:', error);
    }
}

// 加载策略参数
async function loadStrategyParams() {
    const strategyName = document.getElementById('strategySelect').value;
    
    if (!strategyName) {
        document.getElementById('strategyParams').innerHTML = '';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/strategy/${strategyName}`);
        const result = await response.json();
        
        if (result.success) {
            const strategy = result.strategy;
            const paramsDiv = document.getElementById('strategyParams');
            
            paramsDiv.innerHTML = Object.entries(strategy.params).map(([key, param]) => `
                <div class="form-group">
                    <label>${param.description} (${key})</label>
                    <input type="number" 
                           id="param_${key}" 
                           value="${param.default}" 
                           min="${param.min || 0}" 
                           max="${param.max || 1000}"
                           step="${param.type === 'number' ? '1' : '0.01'}">
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('加载策略参数失败:', error);
    }
}

// 保存策略配置
async function saveStrategyConfig() {
    const strategyName = document.getElementById('strategySelect').value;
    
    if (!strategyName) {
        alert('请先选择策略');
        return;
    }
    
    try {
        // 获取所有参数值
        const params = {};
        document.querySelectorAll('#strategyParams input').forEach(input => {
            const key = input.id.replace('param_', '');
            params[key] = parseFloat(input.value) || parseInt(input.value);
        });
        
        // 更新配置
        const configResponse = await fetch(`${API_BASE}/config/`);
        const configResult = await configResponse.json();
        
        if (configResult.success) {
            const config = configResult.config;
            config.strategy = {
                name: strategyName,
                params: params
            };
            
            const saveResponse = await fetch(`${API_BASE}/config/`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ config: config })
            });
            
            const saveResult = await saveResponse.json();
            
            if (saveResult.success) {
                alert('策略配置已保存');
            } else {
                alert('保存失败');
            }
        }
    } catch (error) {
        alert('保存失败: ' + error.message);
    }
}

// 页面加载时初始化
window.addEventListener('load', () => {
    loadConfig();
    loadDashboard();
    dashboardInterval = setInterval(loadDashboard, 5000);
});

