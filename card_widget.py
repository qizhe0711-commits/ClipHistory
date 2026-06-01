# 单张剪贴板历史卡片组件
import io
from datetime import datetime
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QSizePolicy
)
from PyQt6.QtCore import pyqtSignal, Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize
from PyQt6.QtGui import QPixmap, QImage

_MAX_THUMB_W = 120
_MAX_THUMB_H = 80


class _PreviewLabel(QLabel):
    # word-wrap 预览标签：最小宽度返回 0，避免无空格长串（如 base64）撑宽卡片/容器
    def minimumSizeHint(self) -> QSize:
        return QSize(0, super().minimumSizeHint().height())


def _format_time(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
        return dt.strftime("%m-%d %H:%M")
    except ValueError:
        return iso


def _make_thumbnail(png_bytes: bytes) -> QPixmap | None:
    img = QImage()
    if not img.loadFromData(png_bytes):
        return None
    scaled = img.scaled(
        _MAX_THUMB_W, _MAX_THUMB_H,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    return QPixmap.fromImage(scaled)


class CardWidget(QFrame):
    copy_requested   = pyqtSignal(int)
    delete_requested = pyqtSignal(int)
    pin_requested    = pyqtSignal(int)

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self._item = item
        self._item_id: int = item["id"]
        self._is_pinned: bool = bool(item["is_pinned"])
        self._build_ui()
        self._apply_pin_style()

    # ── 构建 UI ────────────────────────────────────────────

    def _build_ui(self) -> None:
        self.setObjectName("CardPinned" if self._is_pinned else "Card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 10, 10, 10)
        outer.setSpacing(6)

        # 内容区（文字预览 或 图片缩略图）
        if self._item["content_type"] == "image":
            self._build_image_content(outer)
        else:
            self._build_text_content(outer)

        # 底部行：时间 + 按钮
        bottom = QHBoxLayout()
        bottom.setSpacing(4)

        self._time_label = QLabel(_format_time(self._item["created_at"]))
        self._time_label.setObjectName("CardTime")
        self._time_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        bottom.addWidget(self._time_label)

        # "已复制" 提示（初始隐藏）
        self._toast = QLabel("✓ 已复制")
        self._toast.setObjectName("CopiedToast")
        self._toast.setVisible(False)
        bottom.addWidget(self._toast)

        # 置顶按钮
        self._pin_btn = QPushButton("📌")
        self._pin_btn.setObjectName("CardBtn")
        self._pin_btn.setToolTip("置顶" if not self._is_pinned else "取消置顶")
        self._pin_btn.clicked.connect(lambda: self.pin_requested.emit(self._item_id))
        self._pin_btn.setFixedSize(24, 24)
        bottom.addWidget(self._pin_btn)

        # 删除按钮
        del_btn = QPushButton("🗑")
        del_btn.setObjectName("CardBtn")
        del_btn.setProperty("class", "delete")
        del_btn.setToolTip("删除")
        del_btn.setStyleSheet(
            "#CardBtn:hover { background-color: #FDEAEA; color: #E74C3C; }"
        )
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._item_id))
        del_btn.setFixedSize(24, 24)
        bottom.addWidget(del_btn)

        outer.addLayout(bottom)

    def _build_text_content(self, layout: QVBoxLayout) -> None:
        preview = self._item.get("preview", "")
        if not preview and self._item.get("content"):
            try:
                preview = self._item["content"].decode("utf-8", errors="replace")
            except Exception:
                preview = ""
        preview = preview[:300]

        label = _PreviewLabel(preview)
        label.setObjectName("CardPreview")
        label.setWordWrap(True)
        label.setMaximumHeight(48)  # ~2 行
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        layout.addWidget(label)

    def _build_image_content(self, layout: QVBoxLayout) -> None:
        row = QHBoxLayout()
        row.setSpacing(8)

        thumb_label = QLabel()
        thumb_label.setFixedSize(_MAX_THUMB_W, _MAX_THUMB_H)
        thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb_label.setStyleSheet(
            "background:#F0F7FF; border-radius:4px; border:1px solid #D6E8F7;"
        )

        content = self._item.get("content")
        if content:
            pixmap = _make_thumbnail(bytes(content))
            if pixmap:
                thumb_label.setPixmap(pixmap)
            else:
                thumb_label.setText("🖼")
        else:
            thumb_label.setText("🖼")

        row.addWidget(thumb_label)
        row.addStretch()
        layout.addLayout(row)

    # ── 单击卡片 → 触发复制 ────────────────────────────────

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.copy_requested.emit(self._item_id)
            self._show_toast()
        super().mousePressEvent(event)

    def _show_toast(self) -> None:
        self._toast.setVisible(True)
        QTimer.singleShot(1500, self._hide_toast)

    def _hide_toast(self) -> None:
        try:
            self._toast.setVisible(False)
        except RuntimeError:
            pass  # widget already deleted, safe to ignore

    # ── 置顶状态更新 ────────────────────────────────────────

    def update_pin_state(self, is_pinned: bool) -> None:
        self._is_pinned = is_pinned
        self._apply_pin_style()
        self._pin_btn.setToolTip("取消置顶" if is_pinned else "置顶")

    def _apply_pin_style(self) -> None:
        name = "CardPinned" if self._is_pinned else "Card"
        self.setObjectName(name)
        self.style().unpolish(self)
        self.style().polish(self)
        self._pin_btn.setObjectName(
            "CardBtnPinActive" if self._is_pinned else "CardBtn"
        )

    # ── 访问器 ──────────────────────────────────────────────

    @property
    def item_id(self) -> int:
        return self._item_id

    @property
    def is_pinned(self) -> bool:
        return self._is_pinned
