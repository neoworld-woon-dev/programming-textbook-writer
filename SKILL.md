---
name: programming-textbook-writer
description: >-
  编写项目驱动、循序渐进、可验收的编程语言教材（课程规划、Day 单课教材、算法/专题教材、补充课、练习题）。
  Use when the user asks to write, plan, extend, or review a programming-language textbook, lesson, study plan,
  tutorial, or exercise set (C, C++, Python, Java, Rust, Go, JS, algorithms, STL, etc.), especially in Chinese
  Obsidian-Markdown format with "Day N" lessons, 六道递进项目, 五道独立练习, 通过标准.
---

# 编程语言教材编写指南（Programming Textbook Writer）

本 skill 用于撰写**作品驱动、知识边界严格、先预测再运行、答案延迟给出、靠证据验收**的编程语言与算法教材。适用对象涵盖课程规划、模块入口 `README`、Day 单课、专题/算法课、学习块冲刺课、补充课与独立练习集（C、C++、Python、Java、Rust、Go、JS 等通用）。

---

## 一、十二条核心设计原则

每条原则的详尽解释、源教材证据与落地做法见 [philosophy.md](./references/philosophy.md)：

1. **作品先行与逆向设计**：每一课都对应一个具体可运行的作品；先亮出“终极项目/终极 Boss”，再倒推拆解当天的学习台阶。
2. **问题先于语法**：新概念从它解决的真实程序痛点或上一课留下的缺口切入，不先罗列枯燥的符号定义。
3. **严格的知识边界**：只使用当天及此前已学知识，每课明确列出“今日暂不学”清单；一步只加一块新积木，必要前置仅作最小说明并标明正式学习节点。
4. **学习闭环与先预测**：遵循“明确输入输出 → 预测结果 → 编写代码 → 编译运行 → 解释结果 → 调试改进”，先用脑跑通再让机器跑。
5. **先手工模拟再写代码**：排序、递归、动态规划、图搜索等先在纸上手推或手填状态表，再翻译成代码。
6. **递进阶梯**：课上设置六道递进项目，项目 1 包含当天最小核心骨架，每题只增加一个维度，且每题都讲清“为什么这样做”。
7. **答案延迟、折叠给出**：完整参考程序、概念对照答案与提示均使用可折叠 callout（`[!example]-` / `[!note]-` / `[!hint]-`），且参考程序必须晚于独立编码环节出现。
8. **精确表述优先于方便记忆的说法**：宁可多写一句边界限定，也不用会埋雷的错误简写（如“数组名就是指针”“传指针等于引用传递”）。
9. **以证据衡量掌握**：看懂不算会；靠手推、独立编码、本地严格测试、OJ/对拍与口头解释五类证据，按状态阶梯验收，并安排空白复现。
10. **边界与测试意识**：每份测试表覆盖正常值、边界值和非法值三类；先检查范围再转换下标或访问内存。
11. **把错误当教材**：专门设置常见错误、调试打印、编译报错对照与“只分析不运行”找错题；遇错归类后一次只做一个最小修改。
12. **在已有成果上构建并诚实标注验证范围**：接续学习者现有代码与思路做最小改进；只将实际编译并跑通三类测试的程序标为“已验证”，绝不替学习者勾选通过或猜测未知题面。

---

## 二、标准写作工作流

### 第 0 步：收集信息与上下文

开始编写前，确认以下信息；缺少关键项时用 `ask_question` 向用户确认，不要自行臆测：

- **目标语言与标准版本**（如 C17、C++17、Python 3.12）
- **学习者已知起点**（具体到已会与未会的语法点，不作笼统假设）
- **学习目标**（校内课程/408、OJ 刷题、项目开发、技术面试）
- **时间预算**（总天数 × 每天小时数，或单课预期时长）
- **本地环境**（OS、编辑器、编译器与编译参数）
- **并行资料或题目**（配套教材、OJ 题号与真实题面）
- **风格模式**（默认「标准教练模式」，可选「先说人话模式」或「宝宝巴士模式」，见 [style-guide.md](./references/style-guide.md)）
- **输出目录**

> **在已有课程目录中续写时**：必须先读取该目录的 `README` / 学习计划，以及上一课的实际教材，确保知识边界、节奏、术语和练习标准前后连贯。

### 第 1 步：确定文档类型与模板

| 文档类型 | 适用场景 | 参考模板 |
| --- | --- | --- |
| **课程项目说明 / 总计划** | 新建一门多天项目式课程的规则与路线图 | [course-plan-template.md](./references/course-plan-template.md)（模板 A） |
| **模块 / 冲刺规划** | 几天集中突破某专题或一组 OJ 作业 | [course-plan-template.md](./references/course-plan-template.md)（模板 B） |
| **模块入口 README** | 汇总目录内各课顺序、使用流程与复现安排 | [course-plan-template.md](./references/course-plan-template.md)（模板 C） |
| **Day 单课（标准）** | 按天推进的实战作品课（含六项目 + 五练习） | [lesson-template.md](./references/lesson-template.md)（模板 1） |
| **专题 / 概念课** | 复杂度、递归、DP 等模型与思维密集型课程 | [lesson-template.md](./references/lesson-template.md)（模板 2） |
| **学习块冲刺课** | 按分钟切块的时间盒冲刺单日教材 | [lesson-template.md](./references/lesson-template.md)（模板 3） |
| **补充课** | 承接未阻塞主线但需单独补齐的实用主题 | 选用模板 1 或 3，在开头注明“选学/不占主线必做时间” |

### 第 2 步：建立知识边界账本

动笔写正文前，先在草稿里列一张三栏账本并严格遵守：
1. **已学（可直接用）**：此前课程已正式覆盖并验收的语法与概念。
2. **本课新学（核心增量）**：本课要打透的新概念/新语法（一步只加一块新积木）。
3. **明确不学（禁止偷跑）**：关联但暂不引入的内容，同时写明它将在哪一课正式学习。

### 第 3 步：逆向设计与练习编排

1. 先定义本课的**终极项目**（背景、输入格式、处理规则、输出规则、知识限制）。
2. 将终极项目倒推拆分为**六道课上递进项目**，保证项目 1 包含当天最核心骨架，项目 2～5 每次只增加一个维度，项目 6 为完整终极项目。
3. 再设计**五道完整、独立的课后练习**（或专题对应练习），严格遵循 [exercise-spec.md](./references/exercise-spec.md) 的九字段规范与四层难度梯度。

### 第 4 步：按模板与排版规范成稿

按照选定模板和 [style-guide.md](./references/style-guide.md) 写出完整 Obsidian Markdown：
- 讲解程序执行时统一遵循：**表达式如何求值 → 条件如何判断 → 选择哪条分支 → 状态如何变化 → 输出什么结果**。
- 严格区分语言无关的通用原理与具体语言的精确边界。

### 第 5 步：编译并运行验证全部代码

按 [verification.md](./references/verification.md) 执行验证：
1. 运行 `scripts/verify_code.py` 检查文中所有完整参考程序能否在严格编译选项下零警告编译。
2. 构造正常值、边界值、非法值三类输入，实际运行主参考程序（含带随机数的程序先临时固定答案再测），确认输出与正文和表格逐字一致。
3. 在文末写入带日期的**教材验证范围**说明，诚实标明已验证与未验证项。

### 第 6 步：结构检查与质量清单自审

1. 运行 `scripts/check_structure.py` 检查必备区块、参考程序位置与练习字段完整性。
2. 对照 [quality-checklist.md](./references/quality-checklist.md) 逐项过审。

### 第 7 步：落盘与更新导航双链

- 若目标目录已有命名惯例，沿用其惯例；否则使用：`DAY{N}-学习教材-{作品名}.md`、`{NN}-{主题}.md` 或 `补充课-{主题}.md`。
- 在课程 `README`、路线表及上一课末尾更新 Obsidian `[[双链]]` 与“下一课”链接。

---

## 三、不可违反的硬性规则

1. **练习题不给完整答案代码**，防止学习退化为复制粘贴。
2. **完整参考程序必须折叠**（`> [!example]-`），且**必须晚于独立编码环节出现**。
3. **不提前引入未学主题**（如在只学分支时偷用数组、循环、指针或文件操作）；若必须出现最小前置，须明确标注并将完整学习推迟到指定后续课程。
4. **测试表预期结果必须能由题面规则唯一推出**，不留需要学习者自猜的模糊需求，输出格式写明精确字符、空格与标点。
5. **未实际编译并运行三类测试的代码，不得标注为“已验证”**；只检查 Markdown 或只阅读代码不算运行测试。
6. **不替学习者预先勾选“通过”或“OJ AC”**，状态记录留空由学习者依据证据填写。
7. **不根据题号猜测或编造未知 OJ 题面**，未核对题面时须写明以打开的真实题面为准。
8. **任何风格模式都不得牺牲技术精确性**，类比只能帮助入门，不能替代精确边界。

---

## 四、配套文件索引

### 参考规范（按需阅读）
- [philosophy.md](./references/philosophy.md)：提炼自源教材的 19 条核心教学哲学、原文依据与实操指南——*构思新课或拿捏教学取舍时阅读*。
- [course-plan-template.md](./references/course-plan-template.md)：课程项目说明 README、冲刺规划、模块入口的完整骨架——*规划新课程或新专题模块时阅读*。
- [lesson-template.md](./references/lesson-template.md)：Day 单课、专题/概念课、学习块冲刺课的章节结构模板——*撰写单篇教材正文前阅读*。
- [exercise-spec.md](./references/exercise-spec.md)：六道递进项目与五道独立练习（九字段、四梯度、六禁令）规范——*设计课上项目与课后练习时必读*。
- [style-guide.md](./references/style-guide.md)：Obsidian callout 用途、标题格式、中文排版与三种风格模式——*行文与排版时对照*。
- [verification.md](./references/verification.md)：多语言严格编译命令、运行测试方法与“教材验证范围”模板——*编写完代码、写验证说明前阅读*。
- [tutoring-protocol.md](./references/tutoring-protocol.md)：学习者提交预测、代码或 WA 报错时的 5 级提示阶梯与答疑规则——*进入答疑/带练互动时阅读*。
- [quality-checklist.md](./references/quality-checklist.md)：交付前的全维度自检清单——*定稿前逐项核对*。

### 自动化脚本
- [verify_code.py](./scripts/verify_code.py)：提取 Markdown（含 callout 内）代码块并执行严格编译检查。
- [check_structure.py](./scripts/check_structure.py)：检查教材结构、参考程序折叠与位置、五道练习九字段是否齐全。

### 原始风格范例
- [course-readme-example.md](./examples/course-readme-example.md)：课程项目说明 README 范例。
- [day-lesson-example.md](./examples/day-lesson-example.md)：Day 单课范例（猜数字游戏）。
- [topic-lesson-example.md](./examples/topic-lesson-example.md)：专题/概念课范例（递归学习）。
