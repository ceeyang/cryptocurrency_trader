# 加密货币量化交易机器人 - 前端

基于 Vue 3 + Vite 的现代化前端应用

## 技术栈

- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 下一代前端构建工具
- **Vue Router** - 官方路由管理器
- **Pinia** - Vue 官方状态管理库
- **Chart.js** - 图表库
- **TradingView Lightweight Charts** - 专业金融图表库
- **Axios** - HTTP 客户端

## 项目结构

```
frontend/
├── src/
│   ├── assets/          # 静态资源
│   │   └── styles/     # 全局样式
│   ├── components/      # Vue 组件
│   │   ├── backtest/   # 回测相关组件
│   │   ├── charts/     # 图表组件
│   │   ├── layout/     # 布局组件
│   │   └── strategy/   # 策略相关组件
│   ├── router/         # 路由配置
│   ├── services/       # API 服务层
│   ├── stores/         # Pinia 状态管理
│   ├── utils/          # 工具函数
│   ├── views/          # 页面视图
│   ├── App.vue         # 根组件
│   └── main.js         # 入口文件
├── index.html          # HTML 模板
├── package.json        # 依赖配置
└── vite.config.js      # Vite 配置
```

## 安装依赖

```bash
cd frontend
npm install
```

## 开发

```bash
npm run dev
```

应用将在 http://localhost:3000 启动

## 构建

```bash
npm run build
```

构建产物将输出到 `dist/` 目录

## 环境变量

复制 `.env.example` 为 `.env` 并配置：

```
VITE_API_BASE=http://localhost:8000/api
```

## 功能模块

### 1. 仪表盘 (Dashboard)
- 系统监控信息
- 实时数据更新

### 2. 实时行情 (Market)
- 实时价格显示
- K线图表
- 多交易对支持

### 3. 策略管理 (Strategy)
- 策略列表
- 策略参数配置
- 策略详情查看

### 4. 回测系统 (Backtest)
- 回测参数设置
- 回测结果展示
- 多图表可视化
- TradingView 专业图表

### 5. 配置管理 (Config)
- 配置文件编辑
- 配置保存和加载

## 扩展性设计

### 组件化
- 所有功能模块都封装为独立组件
- 组件可复用，易于维护

### 状态管理
- 使用 Pinia 进行状态管理
- 按功能模块划分 store

### API 服务层
- 统一的 API 请求管理
- 易于添加新的 API 接口

### 路由管理
- 使用 Vue Router 进行路由管理
- 支持路由守卫和懒加载

## 开发规范

1. 组件命名使用 PascalCase
2. 文件命名使用 PascalCase（组件）或 camelCase（工具函数）
3. 使用 Composition API
4. 遵循 Vue 3 最佳实践

