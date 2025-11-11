# 加密货币量化交易机器人

专业的加密货币量化交易回测与分析平台

## 项目结构

```
cryptocurrency_trader/
├── core/                    # 核心量化交易模块（可独立运行）
│   ├── backtest/           # 回测引擎
│   ├── data/               # 数据获取
│   ├── exchange/           # 交易所接口
│   ├── indicators/         # 技术指标
│   ├── order/              # 订单管理
│   ├── risk/               # 风险管理
│   ├── strategy/           # 交易策略
│   └── utils/              # 工具函数
├── backend/                 # Web 后端（基于 FastAPI）
│   └── api/                # API 路由
├── frontend/                # Web 前端（基于 Vue 3）
│   ├── src/                # 源代码
│   │   ├── components/     # Vue 组件
│   │   ├── views/          # 页面视图
│   │   ├── stores/         # 状态管理
│   │   ├── services/       # API 服务
│   │   └── router/         # 路由配置
│   └── dist/               # 构建产物（生产环境）
└── start.py                # 一键启动脚本
```

## 快速开始

### 1. 安装依赖

#### 后端依赖
```bash
pip install -r requirements.txt
```

#### 前端依赖
```bash
cd frontend
npm install
```

### 2. 启动服务

#### 方式一：一键启动（推荐）

```bash
python start.py
```

这个脚本会：
- 自动检查依赖
- 如果前端未构建，启动前端开发服务器（http://localhost:3000）
- 启动后端API服务器（http://localhost:8000）
- 前端开发服务器会自动代理API请求到后端

#### 方式二：分别启动

**启动后端：**
```bash
python start.py
# 或者
cd backend
uvicorn main:app --reload
```

**启动前端（开发模式）：**
```bash
cd frontend
npm run dev
```

**构建前端（生产模式）：**
```bash
cd frontend
npm run build
```

构建后，前端将通过后端服务器提供（http://localhost:8000）

### 3. 访问应用

- **开发模式**：
  - 前端：http://localhost:3000
  - 后端API：http://localhost:8000
  - API文档：http://localhost:8000/docs

- **生产模式**（构建后）：
  - Web界面：http://localhost:8000
  - API文档：http://localhost:8000/docs

## 功能特性

### 核心功能
- ✅ 多种量化交易策略（MA、EMA、RSI、MACD、Bollinger、Momentum）
- ✅ 完整的回测系统
- ✅ 实时行情数据
- ✅ 策略参数配置
- ✅ 风险管理（止损、止盈）

### 前端功能
- ✅ 现代化 Vue 3 界面
- ✅ 实时数据可视化
- ✅ TradingView 专业图表
- ✅ 交易点位标记
- ✅ 响应式设计

### 后端功能
- ✅ RESTful API
- ✅ 实时数据获取
- ✅ 配置管理
- ✅ 系统监控

## 技术栈

### 后端
- Python 3.8+
- FastAPI
- ccxt（交易所接口）
- pandas（数据处理）

### 前端
- Vue 3
- Vite
- Vue Router
- Pinia
- Chart.js
- TradingView Lightweight Charts

## 开发指南

### 添加新策略

1. 在 `core/strategy/` 创建策略文件
2. 继承 `BaseStrategy` 类
3. 实现 `generate_signal()` 和 `prepare_data()` 方法
4. 在 `backend/api/strategy.py` 注册策略
5. 在 `backend/api/backtest.py` 添加策略映射

### 添加新API

1. 在 `backend/api/` 创建新的路由文件
2. 在 `backend/main.py` 注册路由
3. 在 `frontend/src/services/api.js` 添加API调用

### 添加新页面

1. 在 `frontend/src/views/` 创建视图组件
2. 在 `frontend/src/router/index.js` 添加路由
3. 在 `frontend/src/components/layout/AppTabs.vue` 添加标签页

## 配置说明

配置文件位于 `core/config/config.yaml`

主要配置项：
- 交易所配置
- 交易参数
- 策略参数
- 风险参数
- 回测参数

## 许可证

MIT License
