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

        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(self.detail_view)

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
