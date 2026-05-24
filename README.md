# 同花顺股票热点分析系统

基于 Vue 3 + FastAPI 的股票热点分析平台，提供实时行情、板块分析、AI智能分析等功能。

## 技术栈

- **前端**: Vue 3 + Element Plus + ECharts + Vite
- **后端**: FastAPI + Python
- **数据源**: 东方财富API

## 项目结构

```
同花顺股票分析/
├── backend/               # 后端
│   ├── main.py           # API入口
│   ├── data_source.py    # 数据源（东方财富）
│   ├── stock_service.py  # 股票业务服务
│   ├── ai_service.py     # AI分析服务
│   ├── logging_config.py # 日志配置
│   └── requirements.txt  # 依赖
├── frontend/             # 前端
│   ├── src/
│   │   ├── views/       # 页面组件
│   │   ├── components/  # 公共组件
│   │   └── router/      # 路由配置
│   └── package.json
└── 开发日志.md            # 开发日志
```

## 快速启动

### 1. 启动后端

```bash
cd backend
python main.py
```

后端服务启动在 http://localhost:8000

### 2. 启动前端

```bash
cd frontend
npm run dev
```

前端服务启动在 http://localhost:5173

## 功能说明

- **首页**: 市场概览、热门板块、涨跌幅榜、资金流向
- **股票详情**: 股票信息、AI智能分析
- **AI分析**: 股票/板块AI分析、市场报告生成

## AI分析配置

如需使用GPT分析功能，请设置环境变量：

```bash
export OPENAI_API_KEY=your_api_key
```

未设置时使用内置模板分析。

## 开发日志

详见 [开发日志.md](./开发日志.md)