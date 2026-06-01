# 淡蓝色主题 QSS 样式表
STYLESHEET = """
/* ── 全局 ───────────────────────────── */
QWidget {
    font-family: "Microsoft YaHei", "微软雅黑", sans-serif;
    font-size: 13px;
    color: #2C3E50;
    background-color: #F0F7FF;
}

/* ── 主窗口 ─────────────────────────── */
#MainWindow {
    background-color: #F0F7FF;
    border-radius: 8px;
}

/* ── 顶部栏 ─────────────────────────── */
#TopBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #D6E8F7;
    min-height: 48px;
    max-height: 48px;
}

/* ── 搜索框 ─────���─────────────────��─── */
#SearchBox {
    background-color: #F0F7FF;
    border: 1px solid #D6E8F7;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    color: #2C3E50;
}
#SearchBox:focus {
    border-color: #4A9EE6;
    background-color: #FFFFFF;
    outline: none;
}

/* ── 顶部按钮（设置/关闭） ──────────── */
#TopButton {
    background-color: transparent;
    border: none;
    border-radius: 4px;
    color: #7F8C9A;
    padding: 4px 8px;
    font-size: 13px;
}
#TopButton:hover {
    background-color: #E3F0FF;
    color: #2C3E50;
}
#TopButton:pressed {
    background-color: #D6E8F7;
}

/* ── 滚动区域 ───────────────────────── */
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background: #F0F7FF;
    width: 6px;
    border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #B8D4ED;
    border-radius: 3px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #4A9EE6;
}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

/* ── 分组标签 ───────────────────────── */
#SectionLabel {
    color: #7F8C9A;
    font-size: 11px;
    padding: 4px 12px 2px 12px;
    background-color: transparent;
}

/* ── 普通卡片 ───────────────────────── */
#Card {
    background-color: #FFFFFF;
    border: 1px solid #D6E8F7;
    border-radius: 6px;
}
#Card:hover {
    background-color: #E3F0FF;
    border-color: #4A9EE6;
}

/* ── 置顶��片 ───────────────────────── */
#CardPinned {
    background-color: #EBF4FF;
    border: 1px solid #B8D4ED;
    border-left: 4px solid #1A73C8;
    border-radius: 6px;
}
#CardPinned:hover {
    background-color: #DCF0FF;
    border-color: #4A9EE6;
    border-left-color: #1A73C8;
}

/* ── 卡片预览文字 ───────────────────── */
#CardPreview {
    color: #2C3E50;
    font-size: 13px;
    background-color: transparent;
    border: none;
}

/* ── 时间戳 ─────────────────────────── */
#CardTime {
    color: #7F8C9A;
    font-size: 11px;
    background-color: transparent;
    border: none;
}

/* ── 卡片操作按钮 ───────────────────── */
#CardBtn {
    background-color: #EBF4FF;
    border: 1px solid #D6E8F7;
    border-radius: 4px;
    color: #7F8C9A;
    font-size: 15px;
    padding: 2px 4px;
    min-width: 24px;
    max-width: 24px;
    min-height: 24px;
    max-height: 24px;
}
#CardBtn:hover {
    background-color: #D6E8F7;
    color: #4A9EE6;
    border-color: #4A9EE6;
}
#CardBtnDelete:hover {
    background-color: #FDEAEA;
    color: #E74C3C;
}
#CardBtnPinActive {
    background-color: #E3F0FF;
    border: 1px solid #B8D4ED;
    border-radius: 4px;
    color: #1A73C8;
    font-size: 15px;
    padding: 2px 4px;
    min-width: 24px;
    max-width: 24px;
    min-height: 24px;
    max-height: 24px;
}

/* ── "已复制"提示 ───────────────────── */
#CopiedToast {
    background-color: #27AE60;
    color: #FFFFFF;
    border-radius: 4px;
    font-size: 12px;
    padding: 3px 8px;
}

/* ── 设置面板 ─────────────────────��─── */
#SettingsPanel {
    background-color: #FFFFFF;
    border-left: 1px solid #D6E8F7;
}
#SettingsTitle {
    font-size: 14px;
    font-weight: bold;
    color: #2C3E50;
    padding: 8px 0px 12px 0px;
}
#SettingsLabel {
    color: #2C3E50;
    font-size: 13px;
    padding: 2px 0;
}

/* ── 单选按钮 ───────────────────────── */
QRadioButton {
    color: #2C3E50;
    font-size: 13px;
    spacing: 6px;
    background: transparent;
}
QRadioButton::indicator {
    width: 15px;
    height: 15px;
}
QRadioButton::indicator:checked {
    background-color: #4A9EE6;
    border: 2px solid #4A9EE6;
    border-radius: 8px;
}
QRadioButton::indicator:unchecked {
    background-color: #FFFFFF;
    border: 2px solid #B8D4ED;
    border-radius: 8px;
}

/* ── 复选框 ─────────────────────────── */
QCheckBox {
    color: #2C3E50;
    font-size: 13px;
    spacing: 6px;
    background: transparent;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
}
QCheckBox::indicator:checked {
    background-color: #4A9EE6;
    border: 2px solid #4A9EE6;
}
QCheckBox::indicator:unchecked {
    background-color: #FFFFFF;
    border: 2px solid #B8D4ED;
}

/* ── 危险按钮（清除全部） ────────────── */
#DangerButton {
    background-color: #FDEAEA;
    border: 1px solid #F5C6CB;
    border-radius: 6px;
    color: #C0392B;
    padding: 6px 12px;
    font-size: 12px;
}
#DangerButton:hover {
    background-color: #F8B4B4;
    border-color: #E74C3C;
}

/* ── 缩放手柄 ───────────────────────── */
QSizeGrip {
    background: transparent;
}

/* ── 空状态提示 ─────────────────────── */
#EmptyLabel {
    color: #B8D4ED;
    font-size: 14px;
    background-color: transparent;
}
"""
