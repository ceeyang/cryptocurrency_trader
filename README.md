# 加密货币量化交易机器人

一个功能完整的加密货币量化交易机器人，支持多交易所、多策略、风险管理和回测功能。

## 功能特性

- 🔄 **多交易所支持**: 支持 Binance、OKX 等多个主流交易所
- 📊 **技术指标**: 内置多种常用技术指标（MA、RSI、MACD、Bollinger Bands等）
- 🎯 **策略框架**: 灵活的策略框架，易于扩展新策略
- 🛡️ **风险管理**: 完善的仓位管理、止损止盈机制
- 📈 **回测系统**: 历史数据回测，评估策略性能
- 📝 **日志监控**: 详细的交易日志和性能监控

## 项目结构

```
cryptocurrency_trader/
├── config/          # 配置文件
├── src/             # 源代码
│   ├── exchange/    # 交易所接口
│   ├── data/        # 数据获取
│   ├── indicators/  # 技术指标
│   ├── strategy/    # 交易策略
│   ├── risk/        # 风险管理
│   ├── order/       # 订单执行
│   ├── backtest/    # 回测系统
│   └── utils/       # 工具模块
├── tests/           # 测试
├── data/            # 数据存储
└── logs/            # 日志文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 到 `.env` 并填入你的API密钥：

```bash
cp config/.env.example config/.env
```

编辑 `config/.env` 文件，填入你的交易所API密钥。

### 3. 配置交易参数

编辑 `config/config.yaml` 文件，设置交易对、策略参数等。

### 4. 运行回测

```bash
python src/main.py --mode backtest
```

### 5. 运行实盘交易（谨慎使用）

```bash
python src/main.py --mode live
```

## 配置说明

详细配置说明请参考 `PROJECT_OUTLINE.md` 文件。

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

