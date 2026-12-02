#!/usr/bin/env python3
"""Advisory structural checker for Obsidian-Markdown programming textbooks."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
PROJECT_1_6_RE = re.compile(r"(?:项目|练习)\s*([1-6１-６])")
FULLWIDTH_DIGITS = str.maketrans("１２３４５６", "123456")

NINE_FIELDS = [
    "项目背景",
    "功能目标",
    "输入格式",
    "处理规则",
    "输出规则",
    "知识限制",
    "编码前分析",
    "测试数据",
    "验收标准",
]


def report(status: str, label: str, detail: str = "") -> None:
    suffix = f" ({detail})" if detail else ""
    print(f"[{status:<4}] {label}{suffix}")


def parse_headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """Return list of (line_no_1based, level, title)."""
    res: list[tuple[int, int, str]] = []
    in_fence = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip("> ").strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line.strip())
        if m:
            res.append((idx, len(m.group(1)), m.group(2)))
    return res


def check_day(text: str, lines: list[str], headings: list[tuple[int, int, str]]) -> None:
    report("OK" if "[!info]" in text else "WARN", "开篇/定位 [!info] callout")

    has_not_learn = any(
        any(k in ln for k in ("暂不", "不学", "不新增", "不要求掌握"))
        for ln in lines
    )
    report("OK" if has_not_learn else "WARN", "明确列出“今日暂不学习/不新增”内容")

    report("OK" if "[!important]" in text else "WARN", "核心能力 [!important] callout")

    # Find project 1..6 headings
    found_nums: set[str] = set()
    last_proj6_line = None
    for lineno, _lvl, title in headings:
        m = PROJECT_1_6_RE.search(title)
        if m:
            d = m.group(1).translate(FULLWIDTH_DIGITS)
            found_nums.add(d)
            if d == "6":
                last_proj6_line = lineno
        if "终极项目" in title or "终极题目" in title:
            # Prefer project 6 position over early preview "先看终极项目"
            if d_match := PROJECT_1_6_RE.search(title):
                if d_match.group(1).translate(FULLWIDTH_DIGITS) == "6":
                    last_proj6_line = lineno
            elif last_proj6_line is None:
                last_proj6_line = lineno

    missing_nums = [str(i) for i in range(1, 7) if str(i) not in found_nums]
    if not missing_nums:
        report("OK", "课上递进项目 1～6 齐全")
    else:
        report("WARN", "课上递进项目 1～6", f"缺少编号: {', '.join(missing_nums)}")

    # Check [!example]- exists and appears after Project 6
    example_lines = [
        idx for idx, ln in enumerate(lines, start=1) if "[!example]-" in ln
    ]
    if not example_lines:
        report("WARN", "折叠参考程序 [!example]-", "未找到 [!example]-")
    else:
        first_ex = example_lines[0]
        if last_proj6_line is not None and first_ex < last_proj6_line:
            report(
                "WARN",
                "参考程序晚于独立编码环节",
                f"首次 [!example]- 在第 {first_ex} 行，早于项目 6（第 {last_proj6_line} 行）",
            )
        else:
            report(
                "OK",
                "折叠参考程序 [!example]- 且晚于独立编码环节",
                f"首次出现在第 {first_ex} 行",
            )

    has_errors = any(
        any(k in title for k in ("常见错误", "常见问题", "调试"))
        for _ln, _lvl, title in headings
    )
    report("OK" if has_errors else "WARN", "常见错误与调试方法环节")

    has_pass = ("通过标准" in text) or ("[!check]" in text)
    report("OK" if has_pass else "WARN", "通过标准 / [!check] 验收")

    # Find independent post-class exercises section
    ex_section_idx = None
    for i, (_ln, lvl, title) in enumerate(headings):
        if lvl == 1 and any(k in title for k in ("独立练习", "课后", "变式")):
            ex_section_idx = i
    if ex_section_idx is None:
        report("WARN", "课后独立练习节", "未找到包含“独立练习/课后/变式”的一级标题")
    else:
        sec_start = headings[ex_section_idx][0]
        sec_end = len(lines) + 1
        for ln, lvl, _t in headings[ex_section_idx + 1 :]:
            if lvl == 1:
                sec_end = ln
                break

        sub_exercises = [
            (ln, t)
            for ln, lvl, t in headings
            if sec_start < ln < sec_end and lvl == 2
        ]
        if len(sub_exercises) >= 5:
            report("OK", f"课后练习数量达标（共 {len(sub_exercises)} 题）")
        else:
            report("WARN", f"课后练习数量不足 5 题（找到 {len(sub_exercises)} 题）")

        # Check 9 fields per exercise
        incomplete: list[str] = []
        for idx, (start_ln, ex_title) in enumerate(sub_exercises):
            end_ln = (
                sub_exercises[idx + 1][0]
                if idx + 1 < len(sub_exercises)
                else sec_end
            )
            block_text = "\n".join(lines[start_ln - 1 : end_ln - 1])
            missing_fields = [f for f in NINE_FIELDS if f not in block_text]
            if missing_fields:
                incomplete.append(
                    f"{ex_title} 缺: {', '.join(missing_fields)}"
                )
        if incomplete:
            report("WARN", "独立练习九字段检查", " | ".join(incomplete))
        elif sub_exercises:
            report("OK", "全部课后练习九字段齐全")

    has_verify = "验证" in text
    report("OK" if has_verify else "WARN", "文末验证范围说明")

    has_wikilink = "[[" in text and "]]" in text
    report("OK" if has_wikilink else "WARN", "Obsidian [[双链]] 导航")


def check_topic(text: str, _lines: list[str], headings: list[tuple[int, int, str]]) -> None:
    report("OK" if "[!info]" in text else "WARN", "使用指南 [!info] callout")
    has_folded = ("[!note]-" in text) or ("[!example]-" in text)
    report("OK" if has_folded else "WARN", "折叠答案或参考 [!note]- / [!example]-")
    has_std = ("通过标准" in text) or ("学完标准" in text) or ("[!check]" in text) or ("[!success]" in text)
    report("OK" if has_std else "WARN", "通过标准 / 学完标准")
    has_ex = any(
        any(k in title for k in ("练习", "独立编程", "找错", "项目"))
        for _ln, _lvl, title in headings
    )
    report("OK" if has_ex else "WARN", "练习 / 观察项目环节")
    report("OK" if "验证" in text else "WARN", "教材验证范围说明")


def check_sprint(text: str, _lines: list[str], headings: list[tuple[int, int, str]]) -> None:
    blocks = [t for _ln, _lvl, t in headings if "学习块" in t]
    report(
        "OK" if blocks else "WARN",
        f"学习块切分（找到 {len(blocks)} 个）",
    )
    report("OK" if "[!check]" in text else "WARN", "学习块验收 [!check]")
    has_gate = any("关卡" in t for _ln, _lvl, t in headings)
    report("OK" if has_gate else "WARN", "当天复现关卡")
    report("OK" if "验证" in text else "WARN", "示例验证说明")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Advisory structure checker for programming textbooks."
    )
    parser.add_argument("lesson", help="Path to Markdown lesson file")
    parser.add_argument(
        "--type",
        default="day",
        choices=["day", "topic", "sprint"],
        help="Lesson template type (default: day)",
    )
    args = parser.parse_args()

    path = Path(args.lesson)
    if not path.is_file():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        return 2

    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    headings = parse_headings(lines)

    print(f"Structure check ({args.type}): {path.name}")
    print("-" * 60)
    if args.type == "day":
        check_day(text, lines, headings)
    elif args.type == "topic":
        check_topic(text, lines, headings)
    else:
        check_sprint(text, lines, headings)
    print("-" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
