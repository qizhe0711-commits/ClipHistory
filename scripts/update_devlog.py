"""
自动开发日志更新脚本
由 .claude/settings.json 中的 Stop 钩子调用
每次 Claude 会话结束时自动执行
"""
import os
import sys
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "dev_logs")
os.makedirs(LOG_DIR, exist_ok=True)

today = datetime.now().strftime("%Y-%m-%d")
now_time = datetime.now().strftime("%H:%M")
log_file = os.path.join(LOG_DIR, f"{today}.md")

if not os.path.exists(log_file):
    with open(log_file, "w", encoding="utf-8") as f:
        f.write(f"# 开发日志 {today}\n\n")
        f.write("**阶段**：（待填写）\n\n")
        f.write("---\n\n")
        f.write("## 本日完成\n\n（待更新）\n\n")
        f.write("## 待办事项\n\n（待更新）\n\n")
        f.write("## 备注\n\n---\n\n")
        f.write("## 会话记录\n\n")
    print(f"[dev_log] 创建新日志: {log_file}")

with open(log_file, "a", encoding="utf-8") as f:
    f.write(f"- {now_time} Claude 会话结束\n")

print(f"[dev_log] 已记录会话结束时间 {now_time} → {os.path.basename(log_file)}")
sys.exit(0)
