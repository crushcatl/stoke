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
    navigate = Signal(str, str)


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
            QMessageBox.warning(self, "刷新失败", "所有数据源获取失败。")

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
