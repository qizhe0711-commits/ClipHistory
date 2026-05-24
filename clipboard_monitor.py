# 剪贴板监控：主线程 QTimer，每 500ms 检测变化并写入数据库
import io
from PyQt6.QtCore import QObject, QTimer, pyqtSignal
from PyQt6.QtGui import QGuiApplication
from PIL import Image

from database import Database
from settings import Settings

IMAGE_SIZE_LIMIT = 10 * 1024 * 1024  # 10 MB


def _image_fingerprint(data: bytes) -> bytes:
    """取图片字节数 + 前 128 字节作为快速去重指纹"""
    return len(data).to_bytes(8, "big") + data[:128]


class ClipboardMonitor(QObject):
    new_item = pyqtSignal(dict)

    def __init__(self, db: Database, settings: Settings, parent=None):
        super().__init__(parent)
        self._db = db
        self._settings = settings
        self._paused = False
        self._last_text: str | None = None
        self._last_img_fp: bytes | None = None

        self._timer = QTimer(self)
        self._timer.setInterval(500)
        self._timer.timeout.connect(self._poll)

    # ── 公共接口 ──────────────────────────────────────────────

    def start(self) -> None:
        self._timer.start()

    def stop(self) -> None:
        self._timer.stop()

    def pause(self) -> None:
        self._paused = True

    def resume(self) -> None:
        self._paused = False

    def update_last(self, content_type: str, content) -> None:
        """复制历史内容回剪贴板后调用，防止监控把它当新记录。"""
        if content_type == "text":
            text = content.decode("utf-8", errors="replace") if isinstance(content, (bytes, memoryview)) else content
            self._last_text = text.strip()
            self._last_img_fp = None
        else:
            data = bytes(content) if not isinstance(content, bytes) else content
            self._last_img_fp = _image_fingerprint(data)
            self._last_text = None

    # ── 轮询（主线程，每 500ms）──────────────────────────────

    def _poll(self) -> None:
        if self._paused:
            return
        try:
            clipboard = QGuiApplication.clipboard()
            mime = clipboard.mimeData()
            if mime is None:
                return
            if mime.hasImage():
                self._handle_image(clipboard)
            elif mime.hasText():
                self._handle_text(mime.text())
        except Exception:
            pass  # 单次轮询失败不影响下次

    # ── 内部处理 ──────────────────────────────────────────────

    def _handle_text(self, text: str) -> None:
        text = text.strip()
        if not text or text == self._last_text:
            return
        self._last_text = text
        self._last_img_fp = None

        preview = text[:200]
        content = text.encode("utf-8")
        item_id = self._db.add_item("text", content, preview)
        self._emit(item_id)

    def _handle_image(self, clipboard) -> None:
        qimage = clipboard.image()
        if qimage.isNull():
            return

        buf = io.BytesIO()
        try:
            qimage = qimage.convertToFormat(qimage.Format.Format_RGBA8888)
            width, height = qimage.width(), qimage.height()
            ptr = qimage.bits()
            ptr.setsize(width * height * 4)
            pil_img = Image.frombuffer("RGBA", (width, height), bytes(ptr), "raw", "RGBA", 0, 1)
            pil_img.save(buf, format="PNG", optimize=True)
        except Exception:
            return

        data = buf.getvalue()
        if len(data) > IMAGE_SIZE_LIMIT:
            return

        fp = _image_fingerprint(data)
        if fp == self._last_img_fp:
            return
        self._last_img_fp = fp
        self._last_text = None

        item_id = self._db.add_item("image", data, "[图片]")
        self._emit(item_id)

    def _emit(self, item_id: int) -> None:
        items = self._db.get_items(limit=1)
        for item in items:
            if item["id"] == item_id:
                self.new_item.emit(item)
                return
        if items:
            self.new_item.emit(items[0])
