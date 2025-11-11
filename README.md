# 加密货币量化交易机器人

一个功能完整的加密货币量化交易机器人，支持多交易所、多策略、风险管理和回测功能。现已支持Web界面，提供直观的可视化回测系统。

## 功能特性

- 🔄 **多交易所支持**: 支持 Binance、OKX 等多个主流交易所
- 📊 **技术指标**: 内置多种常用技术指标（MA、RSI、MACD、Bollinger Bands等）
- 🎯 **策略框架**: 灵活的策略框架，易于扩展新策略
- 🛡️ **风险管理**: 完善的仓位管理、止损止盈机制
- 📈 **回测系统**: 历史数据回测，评估策略性能
- 🌐 **Web界面**: 前后端分离的Web界面，可视化回测结果
- 📝 **日志监控**: 详细的交易日志和性能监控

## 项目结构

```
cryptocurrency_trader/
├── core/                    # 核心量化机器人代码（可独立运行）
│   ├── exchange/           # 交易所接口
│   ├── data/               # 数据获取
│   ├── indicators/         # 技术指标
│   ├── strategy/           # 交易策略
│   ├── risk/               # 风险管理
│   ├── order/              # 订单执行
│   ├── backtest/           # 回测系统
│   ├── utils/              # 工具模块
│   ├── config/             # 配置文件
│   ├── data_storage/       # 数据存储目录
│   ├── logs/               # 日志目录
│   ├── tests/              # 测试目录
│   ├── examples/           # 示例代码
│   └── main.py             # 核心程序入口
├── backend/                # Web后端代码（基于core构建）
│   ├── api/                # API路由
│   └── main.py             # FastAPI主程序
├── frontend/               # 前端代码
│   ├── templates/          # HTML模板
│   └── static/             # 静态资源
└── start.py                # 一键启动脚本
```

详细结构说明请参考 [STRUCTURE.md](STRUCTURE.md)

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

编辑 `config/config.yaml` 文件，设置交易参数。

### 3. 使用方式

#### 方式1：命令行回测（核心模块）

```bash
python core/main.py --mode backtest
```

#### 方式2：Web界面（推荐）

```bash
# 一键启动所有服务
python start.py

# 打开浏览器访问
# http://localhost:8000/
```

## Web界面功能

### 回测系统
- 📊 可视化参数设置
- 📈 实时资金曲线图表
- 📋 详细交易记录表格
- 📊 关键指标统计卡片

### 配置管理
- ⚙️ 可视化配置编辑
- 💾 实时保存配置
- 🔄 动态加载配置

详细使用说明请参考 [WEB_GUIDE.md](WEB_GUIDE.md)

## API文档

启动Web服务器后，访问 http://localhost:8000/docs 查看完整的API文档。

## 配置说明

主要配置项在 `config/config.yaml` 中：

- **exchange**: 交易所配置（API密钥、测试/实盘环境）
- **trading**: 交易配置（交易对、时间周期、初始资金）
- **strategy**: 策略配置（策略名称、参数）
- **risk**: 风险管理配置（止损、止盈、最大回撤）
- **backtest**: 回测配置（日期范围、手续费率）
- **logging**: 日志配置（级别、文件路径）

## 安全提示

⚠️ **重要**: 
- 首次使用请在测试环境（sandbox）中测试
- 不要将API密钥提交到代码仓库
- 设置合理的止损和仓位大小
- 实盘交易前请充分测试

## 开发计划

详细的项目大纲和实现步骤请参考 `PROJECT_OUTLINE.md`。

## 许可证

MIT License
