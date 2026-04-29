# 新闻热点 & A股资金流向排名 - 设计文档

**日期：** 2026-04-29
**状态：** 已确认

## 概述

Windows 本地桌面应用，按日/周/月展示新闻热点排名和A股资金板块流向排名。

## 技术栈

| 层 | 选型 | 说明 |
|---|------|------|
| 前端 | PySide6 (Qt for Python) | Windows 原生桌面体验，Widgets + QSS 样式 |
| 数据存储 | SQLite | 本地持久化历史排名数据，支持跨期对比 |
| 新闻数据 | NewsAPI / 聚合数据 | 免费API，覆盖国内+国际新闻 |
| A股数据 | Akshare / Tushare | 开源免费库，获取板块资金流向 |
| 数据更新 | 启动自动刷新 + 手动按钮 | 启动即更新，手动按钮随时刷新 |

## 项目结构

```
news-stock-ranker/
├── main.py                 # 应用入口
├── ui/
│   ├── dashboard.py        # 仪表盘首页（6卡片总览）
│   ├── detail_view.py      # 排名详情页（TOP 10 列表）
│   └── styles.qss          # 全局样式
├── data/
│   ├── news_collector.py   # 新闻数据采集
│   ├── stock_collector.py  # A股数据采集
│   ├── database.py         # SQLite CRUD 操作
│   └── models.py           # 数据模型定义
├── utils/
│   └── config.py           # API Key 配置、常量
└── requirements.txt
```

## 界面设计

### 仪表盘首页
- 标题栏显示"新闻热点 & A股资金流向"
- 6张概览卡片（2x3网格）：今日新闻/今日A股 | 本周新闻/本周A股 | 本月新闻/本月A股
- 每张卡片显示 TOP 3 预览
- 点击卡片进入对应排名详情页
- 底部状态栏：最后更新时间 + 刷新按钮

### 排名详情页
- TOP 10 排名列表，含排名序号、标题/板块名、热度/资金量
- 支持返回到仪表盘

## 数据流

```
启动应用 -> 自动拉取API数据 -> 写入SQLite -> 刷新UI
用户点击刷新 -> 重新拉取 -> 更新SQLite -> 刷新UI
用户点击卡片 -> 从SQLite读取对应维度数据 -> 展示详情页
```

## 数据库设计

```sql
CREATE TABLE news_ranking (
    id INTEGER PRIMARY KEY,
    date DATE NOT NULL,
    period TEXT NOT NULL,        -- 'daily', 'weekly', 'monthly'
    rank INTEGER NOT NULL,
    title TEXT NOT NULL,
    source TEXT,
    url TEXT,
    category TEXT,               -- 'domestic', 'international'
    heat_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE stock_sector_ranking (
    id INTEGER PRIMARY KEY,
    date DATE NOT NULL,
    period TEXT NOT NULL,        -- 'daily', 'weekly', 'monthly'
    rank INTEGER NOT NULL,
    sector_name TEXT NOT NULL,
    net_inflow REAL,             -- 净流入资金（亿）
    inflow REAL,
    outflow REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 模块职责

### NewsCollector
- 调用 NewsAPI 拉取国内+国际新闻
- 按热度得分排序，返回 TOP 10
- 按日/周/月生成聚合排名

### StockCollector
- 调用 Akshare 获取板块资金流向
- 按净流入金额排序，返回 TOP 10 板块
- 按日/周/月生成聚合排名

### Database
- 初始化建表
- 插入/更新排名数据
- 按时间维度查询
- 清理过期数据

### Dashboard
- 初始化6张概览卡片
- 加载SQLite最新数据显示TOP3预览
- 处理卡片点击事件，切换到详情页

### DetailView
- 接收时间维度+类型参数
- 加载完整TOP 10列表
- 显示排名序号、内容、热度/资金量
- 返回按钮

## 待后续细化
- API Key 申请流程和配置方式
- 具体 API 调用参数和限频处理
- QSS 样式主题
- 错误处理和网络异常提示
- 打包为 .exe（PyInstaller）
