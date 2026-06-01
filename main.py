# ClipHistory 程序入口：初始化 App、数据库、监控线程、托盘、主窗口
import sys
import os
import traceback
import logging
from datetime import datetime

# 确保 AppData 目录存在（settings / database 需要）
from settings import Settings, APPDATA_DIR
os.makedirs(APPDATA_DIR, exist_ok=True)

# 崩溃日志写入文件（pythonw 没有控制台，必须记到文件）
_LOG_PATH = os.path.join(APPDATA_DIR, "error.log")
logging.basicConfig(
    filename=_LOG_PATH,
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
)


def _excepthook(exc_type, exc_value, exc_tb):
    msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    logging.critical("UNHANDLED EXCEPTION:\n%s", msg)


sys.excepthook = _excepthook

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import QTimer

from database import Database
from clipboard_monitor import ClipboardMonitor
from main_window import MainWindow
from tray_icon import TrayIcon
from styles import STYLESHEET


def _load_icon() -> QIcon:
    ico = os.path.join(os.path.dirname(__file__), "resources", "icon.ico")
    if os.path.exists(ico):
        return QIcon(ico)
    from PyQt6.QtGui import QPixmap, QPainter, QColor
    pm = QPixmap(32, 32)
    pm.fill(QColor("#4A9EE6"))
    return QIcon(pm)


def main() -> None:
    logging.info("ClipHistory starting")
    _lock_or_exit()

    app = QApplication(sys.argv)
    app.setApplicationName("ClipHistory")
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(STYLESHEET)

    settings = Settings()
    db = Database()

    db.cleanup_expired(settings.get("retention_days"))

    cleanup_timer = QTimer()
    cleanup_timer.setInterval(3600 * 1000)
    cleanup_timer.timeout.connect(
        lambda: db.cleanup_expired(settings.get("retention_days"))
    )
    cleanup_timer.start()

    monitor = ClipboardMonitor(db, settings)
    window = MainWindow(db, settings, monitor)

    icon = _load_icon()
    tray = TrayIcon(icon, window)

    monitor.start()
    logging.info("Monitor started, entering event loop")
    window.show_and_focus()

    if settings.get("autostart"):
        from main_window import _set_autostart
        _set_autostart(True)

    try:
        ret = app.exec()
        logging.info("Event loop exited normally with code %s", ret)
        sys.exit(ret)
    except Exception:
        logging.critical("Exception in event loop", exc_info=True)
        sys.exit(1)


def _lock_or_exit() -> None:
    """简单的单实例锁：尝试绑定本地 TCP 端口"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 19527))
        s.listen(1)
        main.__dict__["_lock_socket"] = s
    except OSError:
        print("ClipHistory 已在运行")
        sys.exit(0)


if __name__ == "__main__":
    main()
