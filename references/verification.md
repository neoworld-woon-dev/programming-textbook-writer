# 代码验证与真实性规范

教材里的每一份完整示例代码，都必须是可运行且经得起最严格编译检查的“真代码”。只靠眼睛扫读 Markdown，**绝不允许**标称为“已验证”。

---

## 一、五条验证铁律

1. **严格编译零警告**：教材中的完整示例程序必须用对应语言的严格警告参数编译或静态检查通过，不允许带着 warning 交付。
2. **三类实测才算“已验证”**：对主参考程序实际运行**正常值、边界值、非法值**三类输入且输出与正文一致后，才能表述为“已验证”。
3. **阅读不算运行**：只检查过 Markdown 排版或静态读过代码，不能写“程序已通过运行测试”。
4. **预期结果唯一可推**：练习题测试表中的每一条预期输出，必须能从题面规则唯一算出，不允许模棱两可。
5. **不越权代打卡**：除非用户明确要求代测或提交，否则不替学习者提交 OJ，也不在验收清单里预勾“已通过”。

---

## 二、各语言严格检查命令表

若用户课程规划中已有指定命令（例如 `clang -Wall -Wextra -Wpedantic -std=c17`），以课程指定为准；否则参照下表：

| 语言 | 严格编译 / 检查命令 | 运行与内存检查（如适用） |
| --- | --- | --- |
| **C (C17)** | `clang -Wall -Wextra -Wpedantic -std=c17 f.c -o f` | `./f`；排查 UB/越界加 `-fsanitize=address,undefined -g` |
| **C++ (C++17)** | `clang++ -std=c++17 -Wall -Wextra -Wpedantic f.cpp -o f` | `./f`；必要时加 `-fsanitize=address,undefined -g` |
| **Python 3** | `python3 -W error -m py_compile f.py` | `python3 f.py`（若课程要求类型注解，补 `mypy --strict`） |
| **Java** | `javac -Xlint:all F.java` | `java F` |
| **Rust** | `rustc --edition 2021 -D warnings f.rs -o f` | `./f`（或 `cargo clippy -- -D warnings`） |
| **Go** | `go vet f.go && go build f.go` | `go run f.go` |
| **TypeScript** | `tsc --strict --noEmit f.ts` | `node` / `tsx` 运行测试 |
| **JavaScript** | `node --check f.js` | `node f.js` |

---

## 三、自动化提取与编译脚本

交付前先运行本 skill 自带的验证脚本（支持提取普通代码围栏及 `> [!example]-` callout 内的代码块）：

```bash
python3 scripts/verify_code.py path/to/lesson.md --lang c
# C++ 示例且附带 sanitizer 编译：
python3 scripts/verify_code.py path/to/lesson.md --lang cpp --sanitize
# 需要保留提取出的源码用于逐一运行测试时：
python3 scripts/verify_code.py path/to/lesson.md --lang c --keep /tmp/lesson_check
```

> 若教材中包含故意写错的“找错题”片段且恰好写了 `main()`，编译脚本对其报 `FAIL` 属预期行为；需在验证说明中点明该块为故意错误片段，同时保证其余参考程序全部 `OK`。

---

## 四、实际运行三类测试的方法

1. **通过标准输入管道批量验证**：
   ```bash
   printf '20\n70\n42\n' | ./guess_number
   printf '0\n' | ./guess_number
   printf 'hello\n' | ./guess_number
   ```
2. **含随机数的程序如何可重复验证**（如 Day 6-2 猜数字）：
   - 先临时将随机生成行固定为已知答案（如 `secret_number = 42;`）或固定测试种子，依次跑完偏大、偏小、第 1 次猜中、最后一次卡点猜中、次数耗尽、上下越界、非数字输入；
   - 核对完毕后恢复随机逻辑，再编译试玩一次确认随机版本正常编译和启动。
3. **对比逐字输出**：对照题面“输出规则”检查标点（英文句号/冒号）、空格、换行与复数形式是否分毫不差。

---

## 五、“教材验证范围”结尾 Callout 模板

每篇含代码的单课或专题教材末尾，必须附上如下结构（按实际执行结果如实填写，不夸大）：

```markdown
> [!info] 教材验证范围
> <YYYY-MM-DD>：<N> 份完整参考程序通过 `<严格编译命令>` 编译，零警告；<M> 组正常、边界与非法输入测试运行输出与正文完全一致（如做了 ASan/UBSan 检查则另写：<K> 次带内存与未定义行为检查的运行未报告问题）。
> 课后独立练习不附答案，保留为你的编码训练；<如有 OJ 题补一句：OJ 原题未在本次工作中执行提交。>教材示例通过，不代表你的独立代码已通过验收。
```
