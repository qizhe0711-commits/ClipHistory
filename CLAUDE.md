# ClipHistory — Claude 工作指南

**项目**：历史粘贴板 Windows 桌面应用  
**项目根目录**：`d:\Naive\粘贴板\`  
**当前阶段**：阶段 6（PyInstaller 打包）待开始  

---

## 每次会话必做

### 开始时
1. 阅读今日开发日志（`dev_logs/YYYY-MM-DD.md`），了解当前进度和待办
2. 阅读 `docs/dev_plan.md`，确认当前阶段任务
3. 用 TodoWrite 整理本次会话的具体任务

### 结束时
4. 更新今日开发日志：填写"本日完成"和"待办事项"
5. 如阶段完成，更新 `docs/dev_plan.md` 中的阶段状态

> **注意**：`scripts/update_devlog.py` 会在每次会话结束时自动追加时间戳，
> 但日志的实质内容（完成了什么、遇到什么问题）需要由 Claude 手动更新。

---

## 文档索引

| 文件 | 用途 | 何时阅读 |
|------|------|---------|
| [docs/requirements.md](docs/requirements.md) | 需求规格说明书，所有功能定义 | 实现新功能前确认需求 |
| [docs/tech_spec.md](docs/tech_spec.md) | 技术规格，模块接口、数据库结构、算法逻辑 | 创建或修改任何模块前 |
| [docs/design_spec.md](docs/design_spec.md) | UI 设计规范，配色、字体、交互细节 | 创建或修改 UI 文件前 |
| [docs/dev_plan.md](docs/dev_plan.md) | 开发计划，6个阶段任务和完成标准 | 每次开始会话时 |
| [dev_logs/](dev_logs/) | 每日开发日志文件夹 | 每次开始和结束时 |

---

## 工作规范

### 代码规范
- 所有 Python 文件使用 UTF-8 编码
- 函数、变量用英文命名，用户界面字符串用中文
- 每个模块在文件顶部写明模块职责（一行注释）
- 遵循 `docs/tech_spec.md` 中定义的模块接口，不随意变更方法签名

### UI 规范
- 严格遵守 `docs/design_spec.md` 中的配色（不使用规范外的颜色）
- 窗口尺寸和间距按设计规范执行
- 交互行为（单击复制、置顶移动、删除动画）按设计规范执行

### 开发规范
- **一次一个阶段**：当前阶段未验证通过前不开始下一阶段
- **验证再推进**：每个阶段都有验证标准，跑通后才标记完成
- **遇阻即报告**：遇到技术障碍（如 PyQt6 兼容性问题），立即向用户报告，提供备选方案
- **不超范围**：不实现 `docs/requirements.md` "范围外"章节的功能

### 文件操作规范
- 所有源代码文件放在项目根目录（`d:\Naive\粘贴板\`）
- 文档文件放在 `docs/`，不修改已有文档内容（除非需求变更）
- 日志文件放在 `dev_logs/`，只追加不修改历史日志
- 测试脚本放在 `scripts/`

---

## 项目文件结构

```
d:\Naive\粘贴板\
├── CLAUDE.md                ← 本文件
├── main.py                  ← 程序入口（阶段5创建）
├── clipboard_monitor.py     ← 剪贴板监控线程（阶段2创建）
├── database.py              ← 数据访问层（阶段1创建）
├── settings.py              ← 配置管理（阶段1创建）
├── main_window.py           ← 主窗口（阶段4创建）
├── card_widget.py           ← 卡片组件（阶段3创建）
├── tray_icon.py             ← 系统托盘（阶段5创建）
├── styles.py                ← QSS样式表（阶段3创建）
├── resources/
│   └── icon.ico             ← 应用图标（阶段5创建）
├── docs/
│   ├── requirements.md
│   ├── tech_spec.md
│   ├── design_spec.md
│   └── dev_plan.md
├── dev_logs/
│   └── YYYY-MM-DD.md        ← 每日自动创建
├── scripts/
│   └── update_devlog.py     ← Stop钩子调用
└── .claude/
    ├── settings.json        ← Stop钩子配置
    └── settings.local.json  ← 权限配置（不提交）
```

---

## 当前阶段任务（阶段 6）

详见 [docs/dev_plan.md](docs/dev_plan.md) 阶段 6 章节。

**快速摘要**：
1. 运行 PyInstaller 打包命令生成 `dist/ClipHistory.exe`
2. 测试 .exe 在无 Python 环境下能正常运行
3. 验证托盘图标、剪贴板监控、数据库读写全部正常

**完成标准**：双击 `dist/ClipHistory.exe` 即可运行，无需安装 Python。
每次回复都加一个喵字
# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
