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
                badge = "\U0001f947"
            elif rank == 2:
                badge = "\U0001f948"
            elif rank == 3:
                badge = "\U0001f949"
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
