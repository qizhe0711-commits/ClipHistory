# 技术规格说明书

**项目名称**：历史粘贴板（ClipHistory）  
**版本**：v1.0  
**最后更新**：2026-05-24  

---

## 1. 技术栈

| 层级 | 技术 | 版本要求 | 用途 |
|------|------|---------|------|
| 语言 | Python | 3.11+ | 主开发语言 |
| UI 框架 | PyQt6 | 6.6+ | 窗口、控件、系统托盘 |
| 数据库 | SQLite | 内置 | 本地数据持久化 |
| 图片处理 | Pillow | 10.0+ | 图片缩略图生成、格式转换 |
| 打包 | PyInstaller | 6.0+ | 打包为 Windows .exe |
| 运行环境 | Windows 10/11 64位 | — | 目标平台 |

---

## 2. 项目文件结构

```
d:\Naive\粘贴板\
├── main.py                  # 程序入口：初始化 App、托盘、监控
├── clipboard_monitor.py     # 后台线程：轮询剪贴板，写入数据库
├── database.py              # 数据访问层：SQLite CRUD + 自动清理
├── settings.py              # 配置管理：读写 config.json
├── main_window.py           # 主窗口：卡片列表 + 搜索 + 设置面板
├── card_widget.py           # 单张卡片组件
├── tray_icon.py             # 系统托盘图标和右键菜单
├── styles.py                # QSS 样式表（淡蓝色主题）
├── resources/
│   └── icon.ico             # 应用图标
├── docs/                    # 项目文档
├── dev_logs/                # 每日开发日志
└── scripts/
    └── update_devlog.py     # 自动日志更新脚本
```

---

## 3. 数据库设计

### 数据库文件位置
```
%APPDATA%\ClipHistory\cliphistory.db
```
（使用系统 AppData，避免安装目录权限问题）

### 表结构：`clipboard_items`

```sql
CREATE TABLE IF NOT EXISTS clipboard_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    content_type TEXT NOT NULL CHECK(content_type IN ('text', 'image')),
    content     BLOB NOT NULL,
    preview     TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL,
    is_pinned   INTEGER NOT NULL DEFAULT 0 CHECK(is_pinned IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_created_at ON clipboard_items(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_is_pinned  ON clipboard_items(is_pinned);
```

### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 自增主键 |
| content_type | TEXT | `'text'` 或 `'image'` |
| content | BLOB | 文字为 UTF-8 字节串；图片为 PNG 二进制 |
| preview | TEXT | 文字前 200 字符；图片固定为 `'[图片]'` |
| created_at | TEXT | ISO 8601 格式：`'2026-05-24T14:32:05'` |
| is_pinned | INTEGER | 0 = 普通，1 = 置顶 |

---

## 4. 模块接口规范

### 4.1 database.py

```python
class Database:
    def __init__(self, db_path: str)
    def add_item(self, content_type: str, content: bytes, preview: str) -> int
    def get_items(self, search: str = "", limit: int = 500) -> list[dict]
    def delete_item(self, item_id: int) -> None
    def toggle_pin(self, item_id: int) -> bool   # 返回新的置顶状态
    def clear_all(self) -> None
    def cleanup_expired(self, days: int) -> int   # 返回删除条数
    def close(self) -> None
```

`get_items` 返回结构：
```python
{
    "id": int,
    "content_type": str,        # 'text' | 'image'
    "content": bytes,
    "preview": str,
    "created_at": str,          # ISO 8601
    "is_pinned": bool
}
```

### 4.2 settings.py

```python
class Settings:
    DEFAULT = {"retention_days": 3, "autostart": True}

    def __init__(self, config_path: str)
    def get(self, key: str) -> Any
    def set(self, key: str, value: Any) -> None
    def save(self) -> None
```

配置文件位置：`%APPDATA%\ClipHistory\config.json`

### 4.3 clipboard_monitor.py

```python
class ClipboardMonitor(QThread):
    new_item = pyqtSignal(dict)   # 发射新记录（同 get_items 单条格式）

    def __init__(self, db: Database, settings: Settings)
    def run(self) -> None         # 每 500ms 轮询一次
    def pause(self) -> None       # 暂停监控（防止自身复制被记录）
    def resume(self) -> None
    def stop(self) -> None
```

### 4.4 main_window.py

```python
class MainWindow(QWidget):
    def __init__(self, db: Database, settings: Settings, monitor: ClipboardMonitor)
    def refresh(self) -> None     # 重新加载数据库并刷新列表
    def show_and_focus(self) -> None
```

### 4.5 card_widget.py

```python
class CardWidget(QFrame):
    copy_requested  = pyqtSignal(int)    # item_id
    delete_requested = pyqtSignal(int)
    pin_requested   = pyqtSignal(int)

    def __init__(self, item: dict, parent=None)
    def update_pin_state(self, is_pinned: bool) -> None
```

---

## 5. 剪贴板监控逻辑

```
每 500ms：
  1. 读取当前剪贴板内容
  2. 判断类型：有图片 → image；有文字 → text；否则跳过
  3. 与上次内容比较（文字比文本，图片比字节数+前64字节）
  4. 如果相同 → 跳过
  5. 如果 is_paused → 跳过（防止自身复制污染）
  6. 写入数据库，发射 new_item 信号
  7. 更新"上次内容"缓存
```

---

## 6. 自动清理策略

- 触发时机：程序启动时 + 每隔 1 小时
- SQL：`DELETE FROM clipboard_items WHERE is_pinned = 0 AND created_at < datetime('now', '-{days} days')`
- 图片内容大于 10MB 的记录，即使未过期也跳过（不写入，仅在捕获时判断）

---

## 7. 开机自启实现

```python
import winreg

REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "ClipHistory"

def set_autostart(enabled: bool, exe_path: str) -> None:
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0,
                         winreg.KEY_SET_VALUE)
    if enabled:
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, exe_path)
    else:
        try:
            winreg.DeleteValue(key, APP_NAME)
        except FileNotFoundError:
            pass
    winreg.CloseKey(key)
```

---

## 8. 打包配置（PyInstaller）

```bash
pyinstaller --onefile --windowed --icon=resources/icon.ico \
            --name=ClipHistory \
            --add-data="resources;resources" \
            main.py
```

输出：`dist/ClipHistory.exe`
