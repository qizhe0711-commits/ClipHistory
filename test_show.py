"""验证修复：MainWindow.show() 不再崩溃"""
import sys
import faulthandler
faulthandler.enable(all_threads=True)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from database import Database
from settings import Settings
from main_window import MainWindow
from clipboard_monitor import ClipboardMonitor

app = QApplication(sys.argv)
settings = Settings()
db = Database()
monitor = ClipboardMonitor(db, settings)

print("Creating MainWindow...", flush=True)
window = MainWindow(db, settings, monitor)
print("Showing...", flush=True)
window.show()
print("show() OK!", flush=True)

QTimer.singleShot(2000, app.quit)
app.exec()
print("Test passed!", flush=True)
