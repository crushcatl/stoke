# PyInstaller Build Instructions
# Requires: Python 3.10+, pip install pyinstaller
#
# Build command:
#   pyinstaller --name "NewsStockRanker" --onefile --windowed --add-data "data;data" --add-data "ui;ui" --add-data "utils;utils" main.py
#
# Output: dist/NewsStockRanker.exe
