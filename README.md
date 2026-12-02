# Programming Textbook Writer

一个面向 AI Agent 的中文编程语言教材编写 Skill，用于生成**作品驱动、知识边界严格、先预测再运行、答案延迟给出、靠证据验收**的编程语言与算法教材（默认输出 Obsidian Markdown 格式）。

适用于 **C、C++、Python、Java、Rust、Go、JavaScript** 以及算法、数据结构、STL 等各类编程学习内容。

## 核心特点

- **作品驱动与逆向设计**：每一课都对应一个具体可运行的作品，先亮出“终极项目”，再倒推拆解为由浅入深的学习台阶。
- **严格的知识边界**：动笔前建立“已学 / 本课新学 / 明确不学”三栏账本，一步只加一块新积木，不超纲偷跑。
- **六项目递进 + 五道独立练习**：课上通过 6 道递进项目完成核心建模，课后配套 5 道符合九字段规范、四层难度梯度的独立练习（不附完整答案代码，避免复制粘贴）。
- **先预测再运行，答案延迟折叠**：参考程序、概念对照与提示均使用 Obsidian 可折叠 callout（`[!example]-` / `[!note]-` / `[!hint]-`），且参考程序严格晚于独立编码环节出现。
- **代码实测与结构自检**：内置自动化脚本检查代码块零警告编译与教材结构完整性，只将实际编译并跑通正常值、边界值、非法值三类测试的程序标为“已验证”。
- **多风格可选**：默认「标准教练模式」，也支持「先说人话模式」和「宝宝巴士模式」，在不牺牲技术精确性的前提下适配不同学习者。

## 支持的教材类型

- **课程项目说明 / 总计划**：多天项目式课程的规则、节奏与路线图
- **模块 / 冲刺规划**：针对特定专题或 OJ 题单的短期突破计划
- **模块入口 README**：汇总目录内各课顺序、使用流程与复现安排
- **Day 单课（标准）**：按天推进的实战作品课（六道递进项目 + 五道独立练习）
- **专题 / 概念课**：复杂度、递归、动态规划等思维密集型课程
- **学习块冲刺课**：按分钟切块的时间盒冲刺单日教材
- **补充课**：不阻塞主线但需要单独补齐的实用主题

## 目录结构

```text
programming-textbook-writer/
├── SKILL.md                          # Skill 主指令与写作工作流
├── references/                       # 规范、模板与自检清单
│   ├── philosophy.md                 # 教学哲学与设计原则
│   ├── course-plan-template.md       # 课程总计划 / 冲刺规划 / 模块 README 模板
│   ├── lesson-template.md            # Day 单课 / 专题课 / 冲刺课模板
│   ├── exercise-spec.md              # 六项目与五练习编写规范
│   ├── style-guide.md                # Obsidian 排版规范与三种风格模式
│   ├── verification.md               # 多语言编译与测试验证规范
│   ├── tutoring-protocol.md          # 答疑与 5 级提示阶梯规则
│   └── quality-checklist.md          # 交付前全维度质量自检清单
├── scripts/                          # 自动化校验脚本
│   ├── verify_code.py                # 提取 Markdown 代码块并执行严格编译检查
│   └── check_structure.py            # 检查教材结构、折叠位置与练习字段完整性
└── examples/                         # 范例文档
    ├── course-readme-example.md      # 课程总说明 README 范例
    ├── day-lesson-example.md         # Day 单课范例（猜数字游戏）
    └── topic-lesson-example.md       # 专题/概念课范例（递归学习）
```

## 快速使用

### 1. 安装 Skill

将本仓库克隆或复制到你使用的 AI Agent 的 skills 目录中（保持 `SKILL.md` 位于目录根路径即可）。

### 2. 触发示例

安装后，直接用自然语言提出编写教材或规划课程的需求即可，例如：

- “帮我规划一个 7 天零基础 C++ 项目式入门课程，每天 2 小时，目标是衔接校内课程。”
- “按照 C17 标准，帮我写 Day 3 的教材，主题是循环与猜数字游戏，用 Obsidian Markdown 格式。”
- “帮我写一篇递归专题课，面向刚学完函数的同学，风格用‘先说人话模式’。”

> 在编写前，Skill 会自动向你确认目标语言版本、学习者起点、学习目标、时间预算、本地编译环境和风格模式等关键信息。

### 3. 单独运行校验脚本（可选）

如果需要手动检查已生成的教材 Markdown 文件，可以直接运行内置脚本：

```bash
# 检查文中完整代码块（支持 C / C++ / Python，含 callout 内代码块）
python3 scripts/verify_code.py path/to/lesson.md

# C/C++ 可附加 AddressSanitizer / UBSan 检查
python3 scripts/verify_code.py path/to/lesson.md --sanitize

# 检查教材结构完整性（可选 --type day | topic | sprint）
python3 scripts/check_structure.py path/to/lesson.md --type day
```
