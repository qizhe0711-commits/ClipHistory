# 主窗口：卡片列表 + 搜索 + 设置面板
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QScrollArea, QFrame, QRadioButton, QCheckBox,
    QButtonGroup, QMessageBox, QSizePolicy, QSpacerItem, QApplication
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QRect, QEvent
from PyQt6.QtGui import QGuiApplication, QCursor

from database import Database
from settings import Settings
from card_widget import CardWidget
from clipboard_monitor import ClipboardMonitor

_RESIZE_MARGIN = 12

_CURSOR_MAP = {
    "left":        Qt.CursorShape.SizeHorCursor,
    "right":       Qt.CursorShape.SizeHorCursor,
    "top":         Qt.CursorShape.SizeVerCursor,
    "bottom":      Qt.CursorShape.SizeVerCursor,
    "topleft":     Qt.CursorShape.SizeFDiagCursor,
    "bottomright": Qt.CursorShape.SizeFDiagCursor,
    "topright":    Qt.CursorShape.SizeBDiagCursor,
    "bottomleft":  Qt.CursorShape.SizeBDiagCursor,
}


class MainWindow(QWidget):
    def __init__(self, db: Database, settings: Settings,
                 monitor: ClipboardMonitor, parent=None):
        super().__init__(parent)
        self._db = db
        self._settings = settings
        self._monitor = monitor
        self._cards: dict[int, CardWidget] = {}   # item_id → widget
        self._settings_visible = False
        self._resize_cursor_on = False
        self._resize_cursor_shape = None

        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(300)
        self._search_timer.timeout.connect(self._do_search)

        self._build_ui()
        self.refresh()
        self._restore_geometry()


        # 新记录到来时刷新
        self._monitor.new_item.connect(self._on_new_item)

        # 应用级事件过滤器：在子控件处理前拦截边缘缩放
        QApplication.instance().installEventFilter(self)

    # ── 构建 UI ────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        self.setObjectName("MainWindow")
        self.setWindowTitle("ClipHistory")
        self.setMinimumSize(320, 400)
        self.resize(380, 600)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setMouseTracking(True)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # 主体（搜索 + 列表）
        self._main_area = QWidget()
        self._main_area.setObjectName("MainWindow")
        main_layout = QVBoxLayout(self._main_area)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self._build_topbar())
        main_layout.addWidget(self._build_list_area(), stretch=1)

        root.addWidget(self._main_area, stretch=1)

        # 设置面板（初始隐藏）
        self._settings_panel = self._build_settings_panel()
        self._settings_panel.setVisible(False)
        root.addWidget(self._settings_panel)

        self._enable_tracking(self)

    def _build_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("TopBar")
        bar.setFixedHeight(48)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(10, 0, 8, 0)
        layout.setSpacing(6)

        self._search_box = QLineEdit()
        self._search_box.setObjectName("SearchBox")
        self._search_box.setPlaceholderText("搜索历史记录…")
        self._search_box.textChanged.connect(self._on_search_changed)
        layout.addWidget(self._search_box, stretch=1)

        settings_btn = QPushButton("⚙")
        settings_btn.setObjectName("TopButton")
        settings_btn.setToolTip("设置")
        settings_btn.setFixedSize(32, 32)
        settings_btn.clicked.connect(self._toggle_settings)
        layout.addWidget(settings_btn)

        close_btn = QPushButton("×")
        close_btn.setObjectName("TopButton")
        close_btn.setToolTip("最小化到托盘")
        close_btn.setFixedSize(32, 32)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)

        return bar

    def _build_list_area(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        container = QWidget()
        container.setObjectName("MainWindow")
        self._list_layout = QVBoxLayout(container)
        self._list_layout.setContentsMargins(8, 8, 8, 8)
        self._list_layout.setSpacing(6)
        self._list_layout.addStretch()

        scroll.setWidget(container)
        self._scroll = scroll
        return scroll

    def _build_settings_panel(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("SettingsPanel")
        panel.setFixedWidth(180)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        title = QLabel("设置")
        title.setObjectName("SettingsTitle")
        layout.addWidget(title)

        # 保存时限
        days_label = QLabel("保存时限")
        days_label.setObjectName("SettingsLabel")
        layout.addWidget(days_label)

        self._days_group = QButtonGroup(self)
        current_days = self._settings.get("retention_days")
        for days in (1, 3, 5):
            rb = QRadioButton(f"{days} 天")
            rb.setChecked(days == current_days)
            rb.toggled.connect(lambda checked, d=days: self._on_days_changed(checked, d))
            self._days_group.addButton(rb)
            layout.addWidget(rb)

        layout.addSpacing(8)

        # 开机自启
        self._autostart_cb = QCheckBox("开机自启")
        self._autostart_cb.setChecked(bool(self._settings.get("autostart")))
        self._autostart_cb.toggled.connect(self._on_autostart_changed)
        layout.addWidget(self._autostart_cb)

        layout.addStretch()

        # 清除全部
        clear_btn = QPushButton("清除全部记录")
        clear_btn.setObjectName("DangerButton")
        clear_btn.clicked.connect(self._on_clear_all)
        layout.addWidget(clear_btn)

        return panel

    # ── 数据刷新 ──────────────────────────────────────────────────────────

    def refresh(self) -> None:
        search = self._search_box.text().strip() if hasattr(self, "_search_box") else ""
        items = self._db.get_items(search=search)
        self._rebuild_list(items)

    def _rebuild_list(self, items: list[dict]) -> None:
        # 清除旧卡片
        while self._list_layout.count() > 1:
            item = self._list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._cards.clear()

        if not items:
            empty = QLabel("还没有复制记录\n复制任何内容后将自动出现在这里")
            empty.setObjectName("EmptyLabel")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setWordWrap(True)
            self._list_layout.insertWidget(0, empty)
            return

        pinned = [i for i in items if i["is_pinned"]]
        normal = [i for i in items if not i["is_pinned"]]

        idx = 0
        if pinned:
            pin_label = QLabel("📌 置顶")
            pin_label.setObjectName("SectionLabel")
            self._list_layout.insertWidget(idx, pin_label)
            idx += 1
            for item in pinned:
                card = self._make_card(item)
                self._list_layout.insertWidget(idx, card)
                idx += 1

        if normal:
            hist_label = QLabel("历史记录")
            hist_label.setObjectName("SectionLabel")
            self._list_layout.insertWidget(idx, hist_label)
            idx += 1
            for item in normal:
                card = self._make_card(item)
                self._list_layout.insertWidget(idx, card)
                idx += 1

    def _make_card(self, item: dict) -> CardWidget:
        card = CardWidget(item)
        card.copy_requested.connect(self._on_copy)
        card.delete_requested.connect(self._on_delete)
        card.pin_requested.connect(self._on_toggle_pin)
        self._cards[item["id"]] = card
        self._enable_tracking(card)
        return card

    # ── 信号处理 ──────────────────────────────────────────────────────────

    def _on_new_item(self, item: dict) -> None:
        self.refresh()

    def _on_copy(self, item_id: int) -> None:
        items = self._db.get_items()
        target = next((i for i in items if i["id"] == item_id), None)
        if target is None:
            return

        self._monitor.pause()
        clipboard = QGuiApplication.clipboard()
        if target["content_type"] == "text":
            text = target["content"]
            if isinstance(text, (bytes, memoryview)):
                text = bytes(text).decode("utf-8", errors="replace")
            clipboard.setText(text)
            self._monitor.update_last("text", text)
        else:
            from PyQt6.QtGui import QImage
            img = QImage()
            content = bytes(target["content"]) if not isinstance(target["content"], bytes) else target["content"]
            img.loadFromData(content)
            if not img.isNull():
                clipboard.setImage(img)
            self._monitor.update_last("image", content)
        QTimer.singleShot(600, self._monitor.resume)

    def _on_delete(self, item_id: int) -> None:
        self._db.delete_item(item_id)
        self.refresh()

    def _on_toggle_pin(self, item_id: int) -> None:
        self._db.toggle_pin(item_id)
        self.refresh()

    # ── 搜索 ──────────────────────────────────────────────────────────────

    def _on_search_changed(self) -> None:
        self._search_timer.start()

    def _do_search(self) -> None:
        self.refresh()

    # ── 设置面板 ──────────────────────────────────────────────────────────

    def _toggle_settings(self) -> None:
        self._settings_visible = not self._settings_visible
        self._settings_panel.setVisible(self._settings_visible)
        base_w = self._settings.get("window_width")
        w = base_w + (180 if self._settings_visible else 0)
        self.resize(w, self.height())

    def _on_days_changed(self, checked: bool, days: int) -> None:
        if checked:
            self._settings.set("retention_days", days)
            self._db.cleanup_expired(days)
            self.refresh()

    def _on_autostart_changed(self, checked: bool) -> None:
        self._settings.set("autostart", checked)
        _set_autostart(checked)

    def _on_clear_all(self) -> None:
        reply = QMessageBox.question(
            self, "确认清除",
            "将删除全部历史记录（包括置顶）。\n此操作不可恢复，确定吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._db.clear_including_pinned()
            self.refresh()

    # ── 窗口显示 ──────────────────────────────────────────────────────────

    def show_and_focus(self) -> None:
        self.show()
        self._enable_rounded_corners()
        self.raise_()
        self.activateWindow()

    def _enable_rounded_corners(self) -> None:
        # Win11 DWM 原生圆角：合成器级裁剪，自带抗锯齿，自动裁掉顶栏/容器等子控件方角
        try:
            import ctypes
            from ctypes import wintypes
            DWMWA_WINDOW_CORNER_PREFERENCE = 33
            DWMWCP_ROUND = 2
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                wintypes.HWND(int(self.winId())),
                ctypes.c_uint(DWMWA_WINDOW_CORNER_PREFERENCE),
                ctypes.byref(ctypes.c_int(DWMWCP_ROUND)),
                ctypes.sizeof(ctypes.c_int),
            )
        except Exception:
            pass  # 非 Win11 或调用失败时静默降级为方角

    def closeEvent(self, event) -> None:
        self._save_geometry()
        event.ignore()
        self.hide()

    def _restore_geometry(self) -> None:
        """恢复上次保存的窗口位置和尺寸，验证屏幕有效性"""
        x = self._settings.get("window_x")
        y = self._settings.get("window_y")
        w = self._settings.get("window_width")
        h = self._settings.get("window_height")

        screens = QGuiApplication.screens()
        on_screen = x is not None and y is not None and any(
            screen.availableGeometry().intersects(QRect(x, y, w, h))
            for screen in screens
        )

        if on_screen:
            self.setGeometry(x, y, w, h)
        else:
            self.resize(w, h)

    def _save_geometry(self) -> None:
        """保存当前窗口位置和基础宽度（不含设置面板）"""
        geo = self.geometry()
        base_w = geo.width()
        if self._settings_visible:
            base_w -= 180
        base_w = max(base_w, self.minimumWidth())
        self._settings.set("window_x", geo.x())
        self._settings.set("window_y", geo.y())
        self._settings.set("window_width", base_w)
        self._settings.set("window_height", geo.height())

    # ── 窗口拖动与边缘拉伸 ──────────────────────────────────────────────────

    def _enable_tracking(self, widget: QWidget) -> None:
        # 给 widget 及其所有子控件开启鼠标跟踪，使无按键悬停也能产生 MouseMove
        widget.setMouseTracking(True)
        for child in widget.findChildren(QWidget):
            child.setMouseTracking(True)

    def _get_resize_edge(self, pos: QPoint) -> str | None:
        m = _RESIZE_MARGIN
        r = self.rect()
        left = pos.x() <= m
        right = pos.x() >= r.width() - m
        top = pos.y() <= m
        bottom = pos.y() >= r.height() - m

        if top and left:
            return "topleft"
        if top and right:
            return "topright"
        if bottom and left:
            return "bottomleft"
        if bottom and right:
            return "bottomright"
        if left:
            return "left"
        if right:
            return "right"
        if top:
            return "top"
        if bottom:
            return "bottom"
        return None

    def _edge_to_qt_edges(self, edge: str):
        E = Qt.Edge
        return {
            "left":        E.LeftEdge,
            "right":       E.RightEdge,
            "top":         E.TopEdge,
            "bottom":      E.BottomEdge,
            "topleft":     E.TopEdge | E.LeftEdge,
            "topright":    E.TopEdge | E.RightEdge,
            "bottomleft":  E.BottomEdge | E.LeftEdge,
            "bottomright": E.BottomEdge | E.RightEdge,
        }[edge]

    def eventFilter(self, obj, event) -> bool:
        # 在子控件处理之前拦截边缘鼠标事件，实现整窗任意边缘缩放
        et = event.type()
        if (et == QEvent.Type.MouseButtonPress and self.isVisible()
                and QApplication.activeModalWidget() is None):
            pos = self.mapFromGlobal(event.globalPosition().toPoint())
            if self.rect().contains(pos) and event.button() == Qt.MouseButton.LeftButton:
                edge = self._get_resize_edge(pos)
                if edge:
                    self._clear_resize_cursor()
                    win = self.windowHandle()
                    if win:
                        win.startSystemResize(self._edge_to_qt_edges(edge))
                    return True
        elif (et == QEvent.Type.MouseMove and self.isVisible()
                and QApplication.activeModalWidget() is None and not event.buttons()):
            pos = self.mapFromGlobal(event.globalPosition().toPoint())
            edge = self._get_resize_edge(pos) if self.rect().contains(pos) else None
            self._update_resize_cursor(edge)
        return super().eventFilter(obj, event)

    def _update_resize_cursor(self, edge: str | None) -> None:
        # 用全局覆盖光标，盖住卡片等子控件自带的光标
        shape = _CURSOR_MAP.get(edge)
        if shape is None:
            self._clear_resize_cursor()
            return
        if not self._resize_cursor_on:
            QApplication.setOverrideCursor(QCursor(shape))
            self._resize_cursor_on = True
            self._resize_cursor_shape = shape
        elif self._resize_cursor_shape != shape:
            QApplication.changeOverrideCursor(QCursor(shape))
            self._resize_cursor_shape = shape

    def _clear_resize_cursor(self) -> None:
        if self._resize_cursor_on:
            QApplication.restoreOverrideCursor()
            self._resize_cursor_on = False
            self._resize_cursor_shape = None

    def mousePressEvent(self, event) -> None:
        # 非边缘区域（如顶栏空白）按下时拖动窗口；边缘缩放由 eventFilter 处理
        if event.button() == Qt.MouseButton.LeftButton:
            win = self.windowHandle()
            if win:
                win.startSystemMove()
        super().mousePressEvent(event)

    def leaveEvent(self, event) -> None:
        self._clear_resize_cursor()
        super().leaveEvent(event)


# ── 开机自启辅助 ───────────────────────────────────────────────────────────

def _set_autostart(enabled: bool) -> None:
    try:
        import winreg, sys
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        if enabled:
            exe = sys.executable if not sys.executable.endswith("python.exe") else sys.argv[0]
            winreg.SetValueEx(key, "ClipHistory", 0, winreg.REG_SZ, f'"{exe}"')
        else:
            try:
                winreg.DeleteValue(key, "ClipHistory")
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass
