# 前端迁移指南

## 从旧版本迁移到 Vue 3

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 开发模式

```bash
npm run dev
```

前端将在 http://localhost:3000 运行，通过代理访问后端 API (http://localhost:8000)

### 3. 生产构建

```bash
npm run build
```

构建产物将输出到 `frontend/dist/` 目录

### 4. 后端配置

后端已更新，会自动检测并使用 Vue 构建后的 `dist` 目录。

如果 `dist` 目录存在，将使用 Vue 应用；否则回退到旧的模板系统。

## 主要变化

### 架构变化
- **从原生 JS 迁移到 Vue 3**
- **使用 Vite 作为构建工具**
- **使用 Vue Router 进行路由管理**
- **使用 Pinia 进行状态管理**

### 目录结构
- 旧版本：`templates/` 和 `static/`
- 新版本：`src/` 模块化结构

### API 调用
- 统一使用 `services/api.js` 管理所有 API 请求
- 使用 Axios 作为 HTTP 客户端

### 组件化
- 所有功能模块都封装为 Vue 组件
- 图表组件独立封装，易于复用

## 兼容性

- 后端 API 保持不变，完全兼容
- 旧的前端文件保留在 `templates/` 和 `static/` 目录
- 可以逐步迁移，不影响现有功能

