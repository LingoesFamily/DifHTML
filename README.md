# HTML 差异对比分析器

一个用于对比两个 HTML 文件差异的工具，支持并排对比、修订模式查看、AI 智能总结，并提供 GUI 界面和命令行两种使用方式。

## 功能特性

- **并排对比**：左右分栏显示两个 HTML 文件的差异，高亮标记新增和删除的内容
- **修订模式**：类似 Word 修订模式，逐条展示每个变更的详细信息
- **文件信息**：自动提取文件大小、创建/修改/访问时间、MD5 哈希值，并检测技术栈
- **AI 智能总结**：通过 DeepSeek API 对差异进行智能归纳分析
- **GUI 界面**：基于 Tkinter 的图形界面，支持文件选择和一键生成报告
- **命令行支持**：支持命令行参数调用，方便集成到自动化流程中
- **单文件 EXE**：可通过 PyInstaller 打包为独立的 Windows 可执行文件

## 安装

### 方式一：直接运行 EXE

下载 `dist/HTML差异对比分析器.exe` 直接运行即可（无需安装 Python 环境）。

### 方式二：从源码运行

```bash
# 克隆仓库
git clone <repository-url>
cd DifHTML

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### GUI 界面

```bash
python gui_main.py
```

1. 选择 **原文件**（第一个 HTML 文件）
2. 选择 **对照文件**（第二个 HTML 文件）
3. 设置输出路径（可选）
4. 点击 **开始分析** 生成报告

### 命令行

```bash
python main.py file1.html file2.html [选项]

选项:
  -o, --output    指定 Markdown 报告输出路径（默认: outputs/summary.md）
  --no-ai         跳过 AI 总结，仅生成 HTML 对比
```

示例：

```bash
python main.py old.html new.html
python main.py old.html new.html --no-ai
python main.py old.html new.html -o my_report.md
```

## 输出文件

| 文件 | 说明 |
|------|------|
| `outputs/diff_report.html` | HTML 对比报告，包含并排对比、修订模式、文件信息三个标签页 |
| `outputs/summary.md` | Markdown 格式的差异报告，包含文件信息和差异详情 |

## AI 总结配置

如需启用 AI 智能总结功能，请在 `config.py` 中配置 DeepSeek API Key：

```python
DEEPSEEK_API_KEY = "your-api-key-here"
```

## 打包 EXE

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "HTML差异对比分析器" gui_main.py
```

打包后的文件位于 `dist/HTML差异对比分析器.exe`。

## 项目结构

```
DifHTML/
├── gui_main.py          # GUI 主程序
├── main.py              # 命令行入口
├── diff_engine.py       # 差异对比引擎
├── ai_summarizer.py     # AI 总结模块
├── report_generator.py  # 报告生成模块
├── config.py            # 配置文件
└── requirements.txt     # 依赖列表
```

## 技术栈

- Python 3.x
- Tkinter（GUI 界面）
- difflib（差异计算）
- openai（AI 总结）
- PyInstaller（打包工具）

---

**制作与版权** | Lingoes Family · Trae · Qwen3.6-Plus · Vibe Coding · 2026 June
