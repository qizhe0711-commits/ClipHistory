# 系统托盘图标和右键菜单
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QObject


class TrayIcon(QObject):
    def __init__(self, icon: QIcon, window, parent=None):
        super().__init__(parent)
        self._window = window
        self._tray = QSystemTrayIcon(icon, self)
        self._tray.setToolTip("ClipHistory — 历史粘贴板")
        self._build_menu()
        self._tray.activated.connect(self._on_activated)
        self._tray.show()

    def _build_menu(self) -> None:
        menu = QMenu()

        open_action = QAction("打开 ClipHistory", menu)
        open_action.triggered.connect(self._window.show_and_focus)
        menu.addAction(open_action)

        menu.addSeparator()

        settings_action = QAction("设置", menu)
        settings_action.triggered.connect(self._open_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._window.show_and_focus()
        elif reason == QSystemTrayIcon.ActivationReason.Trigger:
            # 单击也打开（Windows 惯例）
            self._window.show_and_focus()

    def _open_settings(self) -> None:
        self._window.show_and_focus()
        # 延迟触发设置面板展开
        from PyQt6.QtCore import QTimer
        if not self._window._settings_visible:
            QTimer.singleShot(100, self._window._toggle_settings)
