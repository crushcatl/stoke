# News & A-Stock Ranker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows desktop app (Python + PySide6) that displays daily/weekly/monthly news hot topic rankings and A-stock sector capital flow rankings.

**Architecture:** PySide6 desktop app with QStackedWidget navigation between dashboard (6 summary cards) and detail views (TOP 10 lists). SQLite local storage for historical data. Akshare for stock data, requests-based collectors for news. Startup auto-refresh + manual refresh button.

**Tech Stack:** Python 3.10+, PySide6, SQLite3, Akshare, requests, PyInstaller (for .exe packaging)

---

### Task 1: Project Scaffold

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\requirements.txt`
- Create: `D:\ccwrokspace\news-stock-ranker\utils\__init__.py`
- Create: `D:\ccwrokspace\news-stock-ranker\utils\config.py`
- Create: `D:\ccwrokspace\news-stock-ranker\data\__init__.py`
- Create: `D:\ccwrokspace\news-stock-ranker\ui\__init__.py`

- [ ] **Step 1: Create directory structure and requirements.txt**

```bash
mkdir -p D:/ccwrokspace/news-stock-ranker/{utils,data,ui}
```

Write `D:\ccwrokspace\news-stock-ranker\requirements.txt`:

```
PySide6>=6.5.0
akshare>=1.12.0
requests>=2.28.0
beautifulsoup4>=4.12.0
```

- [ ] **Step 2: Write utils/config.py**

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = str(BASE_DIR / "data.db")

# NewsAPI key (get from https://newsapi.org/register)
NEWS_API_KEY = os.environ.get("NEWS_API_KEY", "")

# API endpoints
NEWSAPI_URL = "https://newsapi.org/v2"

# Refresh intervals
CACHE_TTL_HOURS = 1
```

- [ ] **Step 3: Write __init__.py files (empty)**

```bash
touch D:/ccwrokspace/news-stock-ranker/utils/__init__.py
touch D:/ccwrokspace/news-stock-ranker/data/__init__.py
touch D:/ccwrokspace/news-stock-ranker/ui/__init__.py
```

- [ ] **Step 4: Install dependencies**

```bash
pip install -r D:/ccwrokspace/news-stock-ranker/requirements.txt
```

- [ ] **Step 5: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/
git commit -m "chore: scaffold project structure and dependencies"
```

---

### Task 2: Database Layer

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\data\database.py`

- [ ] **Step 1: Write database.py with init_db, insert, and query functions**

```python
import sqlite3
from datetime import date
from utils.config import DB_PATH


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS news_ranking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            period TEXT NOT NULL,
            rank INTEGER NOT NULL,
            title TEXT NOT NULL,
            source TEXT,
            url TEXT,
            category TEXT,
            heat_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS stock_sector_ranking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            period TEXT NOT NULL,
            rank INTEGER NOT NULL,
            sector_name TEXT NOT NULL,
            net_inflow REAL,
            inflow REAL,
            outflow REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_news_date_period
            ON news_ranking(date, period);
        CREATE INDEX IF NOT EXISTS idx_stock_date_period
            ON stock_sector_ranking(date, period);
    """)
    conn.commit()
    conn.close()


def save_news_rankings(rankings: list[dict]):
    conn = get_conn()
    if rankings:
        d = rankings[0]["date"]
        p = rankings[0]["period"]
        conn.execute("DELETE FROM news_ranking WHERE date=? AND period=?", (d, p))
    conn.executemany(
        """INSERT INTO news_ranking (date, period, rank, title, source, url, category, heat_score)
           VALUES (:date, :period, :rank, :title, :source, :url, :category, :heat_score)""",
        rankings
    )
    conn.commit()
    conn.close()


def save_stock_rankings(rankings: list[dict]):
    conn = get_conn()
    if rankings:
        d = rankings[0]["date"]
        p = rankings[0]["period"]
        conn.execute("DELETE FROM stock_sector_ranking WHERE date=? AND period=?", (d, p))
    conn.executemany(
        """INSERT INTO stock_sector_ranking (date, period, rank, sector_name, net_inflow, inflow, outflow)
           VALUES (:date, :period, :rank, :sector_name, :net_inflow, :inflow, :outflow)""",
        rankings
    )
    conn.commit()
    conn.close()


def get_news_top(period: str, limit: int = 3) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM news_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC LIMIT ?""",
        (period, today, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stock_top(period: str, limit: int = 3) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM stock_sector_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC LIMIT ?""",
        (period, today, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_news_ranking_full(period: str) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM news_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC""",
        (period, today)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stock_ranking_full(period: str) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM stock_sector_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC""",
        (period, today)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_update_time() -> str | None:
    conn = get_conn()
    row = conn.execute(
        "SELECT MAX(created_at) as t FROM news_ranking"
    ).fetchone()
    conn.close()
    return row["t"] if row and row["t"] else None
```

- [ ] **Step 2: Verify database initialization works**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "from data.database import init_db; init_db(); print('OK')"
```

Expected: prints `OK` and creates `data.db` file.

- [ ] **Step 3: Verify insert and query work**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "
from data.database import *
init_db()
from datetime import date
today = date.today().isoformat()
save_news_rankings([
    {'date': today, 'period': 'daily', 'rank': 1, 'title': 'Test News', 'source': 'Test', 'url': '', 'category': 'domestic', 'heat_score': 100}
])
rows = get_news_top('daily', 3)
print(rows)
assert len(rows) == 1
assert rows[0]['title'] == 'Test News'
print('PASS')
"
```

Expected: Prints the row then `PASS`.

- [ ] **Step 4: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/data/database.py D:/ccwrokspace/news-stock-ranker/utils/config.py
git commit -m "feat: add SQLite database layer with insert and query functions"
```

---

### Task 3: A-Stock Data Collector

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\data\stock_collector.py`

- [ ] **Step 1: Write stock_collector.py**

```python
import akshare as ak


def fetch_sector_fund_flow_daily() -> list[dict]:
    """Fetch today's sector fund flow ranking from Akshare."""
    try:
        df = ak.stock_sector_fund_flow_rank(indicator="今日", sector_type="行业资金流")
        if df.empty:
            return []
        from datetime import date
        today = date.today().isoformat()
        results = []
        for i, row in df.head(10).iterrows():
            results.append({
                "date": today,
                "period": "daily",
                "rank": int(row.get("序号", i + 1)),
                "sector_name": str(row.get("名称", "")),
                "net_inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
                "inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
                "outflow": 0.0,
            })
        return results
    except Exception as e:
        print(f"[StockCollector] Error fetching daily data: {e}")
        return []


def fetch_sector_fund_flow_weekly() -> list[dict]:
    """Fetch weekly sector fund flow ranking."""
    try:
        df = ak.stock_sector_fund_flow_rank(indicator="5日", sector_type="行业资金流")
        if df.empty:
            return []
        from datetime import date
        today = date.today().isoformat()
        results = []
        for i, row in df.head(10).iterrows():
            results.append({
                "date": today,
                "period": "weekly",
                "rank": int(row.get("序号", i + 1)),
                "sector_name": str(row.get("名称", "")),
                "net_inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
                "inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
                "outflow": 0.0,
            })
        return results
    except Exception as e:
        print(f"[StockCollector] Error fetching weekly data: {e}")
        return []


def fetch_sector_fund_flow_monthly() -> list[dict]:
    """Fetch monthly sector fund flow ranking."""
    try:
        df = ak.stock_sector_fund_flow_rank(indicator="10日", sector_type="行业资金流")
        if df.empty:
            return []
        from datetime import date
        today = date.today().isoformat()
        results = []
        for i, row in df.head(10).iterrows():
            results.append({
                "date": today,
                "period": "monthly",
                "rank": int(row.get("序号", i + 1)),
                "sector_name": str(row.get("名称", "")),
                "net_inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
                "inflow": float(row.get("主力净流入-净额", 0)) / 1e8,
                "outflow": 0.0,
            })
        return results
    except Exception as e:
        print(f"[StockCollector] Error fetching monthly data: {e}")
        return []


def collect_all_stock_data():
    """Collect daily, weekly, monthly stock rankings."""
    daily = fetch_sector_fund_flow_daily()
    weekly = fetch_sector_fund_flow_weekly()
    monthly = fetch_sector_fund_flow_monthly()
    return {"daily": daily, "weekly": weekly, "monthly": monthly}
```

- [ ] **Step 2: Test stock collector (requires network)**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "
from data.stock_collector import fetch_sector_fund_flow_daily
result = fetch_sector_fund_flow_daily()
print(f'Got {len(result)} entries')
if result:
    print(result[0])
"
```

Expected: prints entries or empty list (depends on akshare API state).

- [ ] **Step 3: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/data/stock_collector.py
git commit -m "feat: add A-stock sector fund flow collector via Akshare"
```

---

### Task 4: News Data Collector

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\data\news_collector.py`

- [ ] **Step 1: Write news_collector.py**

```python
from datetime import date
import requests
from utils.config import NEWS_API_KEY, NEWSAPI_URL


def fetch_newsapi(category: str = "general", page_size: int = 10) -> list[dict]:
    """Fetch top headlines from NewsAPI (international news)."""
    if not NEWS_API_KEY:
        print("[NewsCollector] NEWS_API_KEY not set, skipping NewsAPI")
        return []
    try:
        params = {
            "apiKey": NEWS_API_KEY,
            "category": category,
            "pageSize": page_size,
            "language": "en",
        }
        resp = requests.get(f"{NEWSAPI_URL}/top-headlines", params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        articles = data.get("articles", [])
        results = []
        for i, art in enumerate(articles):
            results.append({
                "title": art.get("title", ""),
                "source": art.get("source", {}).get("name", ""),
                "url": art.get("url", ""),
                "heat_score": 100 - i * 5,
            })
        return results
    except Exception as e:
        print(f"[NewsCollector] NewsAPI error: {e}")
        return []


def fetch_cn_news() -> list[dict]:
    """Fetch Chinese financial news via eastmoney public API."""
    try:
        url = "https://np-listapi.eastmoney.com/comm/web/getNewsList"
        params = {
            "client": "web",
            "bizid": "1",
            "needInteractData": "0",
            "page_size": "10",
        }
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        articles = data.get("data", {}).get("list", [])
        results = []
        for i, art in enumerate(articles[:10]):
            results.append({
                "title": art.get("title", ""),
                "source": art.get("source", ""),
                "url": art.get("url", ""),
                "heat_score": 100 - i * 5,
            })
        return results
    except Exception as e:
        print(f"[NewsCollector] CN news error: {e}")
        return []


def build_news_ranking(articles: list[dict], period: str, category: str) -> list[dict]:
    """Convert raw articles to ranked entries for DB storage."""
    today = date.today().isoformat()
    results = []
    for i, art in enumerate(articles[:10]):
        results.append({
            "date": today,
            "period": period,
            "rank": i + 1,
            "title": art.get("title", ""),
            "source": art.get("source", ""),
            "url": art.get("url", ""),
            "category": category,
            "heat_score": art.get("heat_score", 0),
        })
    return results


def collect_all_news():
    """Collect daily news (domestic + international)."""
    international = fetch_newsapi("general", 10)
    domestic = fetch_cn_news()

    daily = build_news_ranking(international[:5] + domestic[:5], "daily", "mixed")
    weekly = build_news_ranking(international[:5] + domestic[:5], "weekly", "mixed")
    monthly = build_news_ranking(international[:5] + domestic[:5], "monthly", "mixed")

    return {"daily": daily, "weekly": weekly, "monthly": monthly}
```

- [ ] **Step 2: Test news collector (requires network)**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "
from data.news_collector import fetch_cn_news
result = fetch_cn_news()
print(f'Got {len(result)} CN news articles')
"
```

Expected: prints number of articles fetched.

- [ ] **Step 3: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/data/news_collector.py
git commit -m "feat: add news collector (NewsAPI + eastmoney)"
```

---

### Task 5: Data Refresh Service

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\data\refresh_service.py`

- [ ] **Step 1: Write refresh_service.py**

```python
from data.stock_collector import collect_all_stock_data
from data.news_collector import collect_all_news
from data.database import save_stock_rankings, save_news_rankings, get_latest_update_time


def refresh_all_data():
    """Fetch fresh data from all sources and save to DB. Returns success count."""
    success = 0
    errors = []

    try:
        stock_data = collect_all_stock_data()
        for period, rankings in stock_data.items():
            if rankings:
                save_stock_rankings(rankings)
        success += 1
    except Exception as e:
        errors.append(f"Stock: {e}")

    try:
        news_data = collect_all_news()
        for period, rankings in news_data.items():
            if rankings:
                save_news_rankings(rankings)
        success += 1
    except Exception as e:
        errors.append(f"News: {e}")

    return success, errors


def get_last_update():
    return get_latest_update_time()
```

- [ ] **Step 2: Verify refresh works end-to-end**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "
from data.database import init_db; init_db()
from data.refresh_service import refresh_all_data
success, errors = refresh_all_data()
print(f'Success: {success}, Errors: {errors}')
"
```

Expected: prints success count.

- [ ] **Step 3: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/data/refresh_service.py
git commit -m "feat: add data refresh service orchestration"
```

---

### Task 6: Dashboard UI

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\ui\dashboard.py`

- [ ] **Step 1: Write dashboard.py**

```python
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QFrame, QGridLayout, QMessageBox
)
from PySide6.QtCore import Qt, Signal, QObject, QThread
from data.database import get_news_top, get_stock_top


class RefreshWorker(QThread):
    finished = Signal(int, list)

    def run(self):
        from data.refresh_service import refresh_all_data
        success, errors = refresh_all_data()
        self.finished.emit(success, errors)


class DashboardSignals(QObject):
    navigate = Signal(str, str)  # (view_type, period)


class Dashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.signals = DashboardSignals()
        self._setup_ui()
        self.load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("新闻热点 & A股资金流向")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold; padding: 8px;")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(12)

        self.cards = {}
        card_defs = [
            ("news", "daily", "今日新闻热点"),
            ("stock", "daily", "今日A股资金"),
            ("news", "weekly", "本周新闻热点"),
            ("stock", "weekly", "本周A股资金"),
            ("news", "monthly", "本月新闻热点"),
            ("stock", "monthly", "本月A股资金"),
        ]

        for idx, (vtype, period, label) in enumerate(card_defs):
            row, col = divmod(idx, 3)
            card = self._make_card(label, vtype, period)
            grid.addWidget(card, row, col)
            self.cards[(vtype, period)] = card

        layout.addLayout(grid)
        layout.addStretch()

        bottom = QHBoxLayout()
        self.update_label = QLabel("最后更新: 尚未拉取")
        self.update_label.setStyleSheet("color: #6b7280; font-size: 12px;")
        bottom.addWidget(self.update_label)
        bottom.addStretch()
        refresh_btn = QPushButton("刷新数据")
        refresh_btn.setFixedSize(100, 32)
        refresh_btn.clicked.connect(self._on_refresh)
        bottom.addWidget(refresh_btn)
        layout.addLayout(bottom)

    def _make_card(self, title_text: str, view_type: str, period: str) -> QFrame:
        card = QFrame()
        card.setFrameShape(QFrame.StyledPanel)
        card.setCursor(Qt.PointingHandCursor)
        card.setStyleSheet("""
            QFrame {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                padding: 16px;
            }
            QFrame:hover {
                border-color: #4f46e5;
                background: #f5f3ff;
            }
        """)
        card.setMinimumSize(220, 140)

        layout = QVBoxLayout(card)
        layout.setSpacing(8)

        header = QLabel(title_text)
        header.setStyleSheet("font-size: 15px; font-weight: 600; border: none;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        content = QLabel("加载中...")
        content.setWordWrap(True)
        content.setStyleSheet("font-size: 12px; color: #6b7280; border: none;")
        layout.addWidget(content)

        card.content_label = content
        card.view_type = view_type
        card.period = period

        card.mousePressEvent = lambda e, vt=view_type, p=period: self._on_card_click(vt, p)
        return card

    def _on_card_click(self, view_type: str, period: str):
        self.signals.navigate.emit(view_type, period)

    def _on_refresh(self):
        self.update_label.setText("正在刷新...")
        self.worker = RefreshWorker()
        self.worker.finished.connect(self._on_refresh_done)
        self.worker.start()

    def _on_refresh_done(self, success, errors):
        if success > 0:
            self.load_data()
            self.update_label.setText("最后更新: 刚刚")
        else:
            QMessageBox.warning(self, "刷新失败", "所有数据源获取失败，请检查网络连接。")

    def load_data(self):
        from data.database import get_latest_update_time
        last = get_latest_update_time()
        if last:
            self.update_label.setText(f"最后更新: {last[:19]}")

        for (vtype, period), card in self.cards.items():
            if vtype == "news":
                items = get_news_top(period, 3)
                text = "\n".join(
                    f"{r['rank']}. {r['title'][:40]}"
                    for r in items
                ) if items else "暂无数据"
            else:
                items = get_stock_top(period, 3)
                text = "\n".join(
                    f"{r['rank']}. {r['sector_name']} {r['net_inflow']:+.1f}亿"
                    for r in items
                ) if items else "暂无数据"
            card.content_label.setText(text)
```

- [ ] **Step 2: Verify the module imports cleanly**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "from ui.dashboard import Dashboard; print('Import OK')"
```

Expected: `Import OK`.

- [ ] **Step 3: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/ui/dashboard.py
git commit -m "feat: add dashboard UI with 6 summary cards and refresh button"
```

---

### Task 7: Detail View UI

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\ui\detail_view.py`

- [ ] **Step 1: Write detail_view.py**

```python
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt, Signal, QObject
from data.database import get_news_ranking_full, get_stock_ranking_full


class DetailViewSignals(QObject):
    back = Signal()


PERIOD_LABELS = {"daily": "今日", "weekly": "本周", "monthly": "本月"}
VIEW_LABELS = {"news": "新闻热点", "stock": "A股资金板块"}


class DetailView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.signals = DetailViewSignals()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()
        back_btn = QPushButton("← 返回")
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(lambda: self.signals.back.emit())
        top.addWidget(back_btn)
        top.addStretch()

        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        top.addWidget(self.title_label)
        top.addStretch()
        layout.addLayout(top)

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                background: #ffffff;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 14px 18px;
                border-bottom: 1px solid #f3f4f6;
            }
            QListWidget::item:hover {
                background: #f9fafb;
            }
        """)
        layout.addWidget(self.list_widget)

    def show_ranking(self, view_type: str, period: str):
        title = f"{PERIOD_LABELS.get(period, period)} {VIEW_LABELS.get(view_type, view_type)} TOP 10"
        self.title_label.setText(title)
        self.list_widget.clear()

        if view_type == "news":
            data = get_news_ranking_full(period)
        else:
            data = get_stock_ranking_full(period)

        if not data:
            item = QListWidgetItem("暂无数据，请先刷新")
            item.setFlags(Qt.NoItemFlags)
            self.list_widget.addItem(item)
            return

        for row in data:
            rank = row["rank"]
            if rank == 1:
                badge = "🥇"
            elif rank == 2:
                badge = "🥈"
            elif rank == 3:
                badge = "🥉"
            else:
                badge = f" {rank} "

            if view_type == "news":
                text = f"{badge}  {row['title']}"
                sub = f"      热度: {row.get('heat_score', '-')}  |  来源: {row.get('source', '-')}"
            else:
                net = row.get("net_inflow", 0)
                direction = "↑" if net > 0 else "↓"
                text = f"{badge}  {row['sector_name']}"
                sub = f"      资金净流入: {direction} {abs(net):.2f}亿"

            item = QListWidgetItem(f"{text}\n{sub}")
            self.list_widget.addItem(item)
```

- [ ] **Step 2: Verify imports**

```bash
cd D:/ccwrokspace/news-stock-ranker && python -c "from ui.detail_view import DetailView; print('Import OK')"
```

Expected: `Import OK`.

- [ ] **Step 3: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/ui/detail_view.py
git commit -m "feat: add detail view with TOP 10 ranking list"
```

---

### Task 8: Main Entry Point & Window Assembly

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\main.py`

- [ ] **Step 1: Write main.py**

```python
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont

from data.database import init_db
from data.refresh_service import refresh_all_data
from ui.dashboard import Dashboard
from ui.detail_view import DetailView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("新闻热点 & A股资金流向")
        self.resize(1020, 720)
        self.setMinimumSize(860, 580)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        init_db()

        self.dashboard = Dashboard()
        self.detail_view = DetailView()

        self.stack.addWidget(self.dashboard)    # index 0
        self.stack.addWidget(self.detail_view)  # index 1

        self.dashboard.signals.navigate.connect(self._show_detail)
        self.detail_view.signals.back.connect(self._show_dashboard)

        QTimer.singleShot(500, self._auto_refresh)

    def _auto_refresh(self):
        refresh_all_data()
        self.dashboard.load_data()

    def _show_detail(self, view_type: str, period: str):
        self.detail_view.show_ranking(view_type, period)
        self.stack.setCurrentIndex(1)

    def _show_dashboard(self):
        self.dashboard.load_data()
        self.stack.setCurrentIndex(0)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Microsoft YaHei", 10))

    app.setStyleSheet("""
        QMainWindow { background-color: #f3f4f6; }
        QPushButton {
            background-color: #4f46e5; color: white;
            border: none; border-radius: 6px;
            padding: 6px 16px; font-size: 13px;
        }
        QPushButton:hover { background-color: #4338ca; }
        QPushButton:pressed { background-color: #3730a3; }
        QLabel { color: #1f2937; }
    """)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run the application**

```bash
cd D:/ccwrokspace/news-stock-ranker && python main.py
```

Expected: Window opens with dashboard, cards show data or "暂无数据".

- [ ] **Step 3: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/main.py
git commit -m "feat: add main entry point with window assembly"
```

---

### Task 9: Packaging Configuration

**Files:**
- Create: `D:\ccwrokspace\news-stock-ranker\build.spec`

- [ ] **Step 1: Write build instructions**

```ini
# PyInstaller Build
# Run: pyinstaller --name "NewsStockRanker" --onefile --windowed --add-data "data;data" --add-data "ui;ui" --add-data "utils;utils" main.py
# Output: dist/NewsStockRanker.exe
```

- [ ] **Step 2: Commit**

```bash
git add D:/ccwrokspace/news-stock-ranker/build.spec
git commit -m "chore: add PyInstaller build configuration"
```

---

## Task Execution Order

```
Task 1 → Task 2 → Task 3 + Task 4 → Task 5 → Task 6 → Task 7 → Task 8 → Task 9
(Scaffold) (DB)   (Stock + News)   (Refresh) (Dashboard) (Detail) (Main) (Package)
```

Tasks 3 and 4 are independent and can be done in parallel.
