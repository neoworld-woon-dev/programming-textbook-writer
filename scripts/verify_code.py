#!/usr/bin/env python3
"""Extract Markdown fenced code blocks (including inside Obsidian callouts) and verify compilation."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

LANG_ALIASES = {
    "c": "c",
    "cpp": "cpp",
    "c++": "cpp",
    "cc": "cpp",
    "cxx": "cpp",
    "python": "python",
    "py": "python",
}

EXT_MAP = {
    "c": ".c",
    "cpp": ".cpp",
    "python": ".py",
}

MAIN_RE = re.compile(r"\bmain\s*\(")
FENCE_START_RE = re.compile(r"^(`{3,}|~{3,})\s*([A-Za-z0-9_+#.-]*)\s*$")


@dataclass
class CodeBlock:
    index: int
    start_line: int
    lang: str
    code: str


def strip_blockquote_prefix(line: str) -> str:
    """Strip repeated leading '>' and optional single space prefixes from callout/blockquote lines."""
    cur = line
    while True:
        stripped = cur.lstrip(" \t")
        if not stripped.startswith(">"):
            return cur
        after = stripped[1:]
        if after.startswith(" "):
            after = after[1:]
        cur = after


def extract_code_blocks(md_text: str) -> list[CodeBlock]:
    blocks: list[CodeBlock] = []
    lines = md_text.splitlines()
    in_fence = False
    fence_char = ""
    fence_len = 0
    cur_lang = ""
    cur_start = 0
    cur_lines: list[str] = []

    for lineno, raw_line in enumerate(lines, start=1):
        line = strip_blockquote_prefix(raw_line)
        if not in_fence:
            m = FENCE_START_RE.match(line.strip())
            if m:
                marker, lang = m.group(1), m.group(2).lower()
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                cur_lang = LANG_ALIASES.get(lang, lang)
                cur_start = lineno
                cur_lines = []
        else:
            stripped = line.strip()
            if (
                len(stripped) >= fence_len
                and set(stripped) == {fence_char}
            ):
                blocks.append(
                    CodeBlock(
                        index=len(blocks) + 1,
                        start_line=cur_start,
                        lang=cur_lang,
                        code="\n".join(cur_lines) + "\n",
                    )
                )
                in_fence = False
            else:
                cur_lines.append(line)
    return blocks


def is_complete_program(lang: str, code: str) -> bool:
    if lang in ("c", "cpp"):
        return bool(MAIN_RE.search(code))
    if lang == "python":
        return True
    return False


def compile_block(
    block: CodeBlock, workdir: Path, sanitize: bool
) -> tuple[str, str]:
    """Return (status, detail). Status in OK, WARN, FAIL, SKIPPED."""
    lang = block.lang
    if lang not in EXT_MAP:
        return ("SKIPPED", f"unsupported/non-code lang '{lang or 'plain'}'")

    if not is_complete_program(lang, block.code):
        return ("SKIPPED", "snippet (no main)")

    src_path = workdir / f"block_{block.index}_L{block.start_line}{EXT_MAP[lang]}"
    src_path.write_text(block.code, encoding="utf-8")

    if lang == "c":
        compiler = shutil.which("clang") or shutil.which("gcc")
        if not compiler:
            return ("FAIL", "No C compiler (clang/gcc) found in PATH")
        out_path = workdir / f"block_{block.index}_L{block.start_line}.out"
        cmd = [compiler, "-Wall", "-Wextra", "-Wpedantic", "-std=c17"]
        if sanitize:
            cmd.extend(["-fsanitize=address,undefined", "-g"])
        cmd.extend([str(src_path), "-o", str(out_path)])
    elif lang == "cpp":
        compiler = shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            return ("FAIL", "No C++ compiler (clang++/g++) found in PATH")
        out_path = workdir / f"block_{block.index}_L{block.start_line}.out"
        cmd = [compiler, "-std=c++17", "-Wall", "-Wextra", "-Wpedantic"]
        if sanitize:
            cmd.extend(["-fsanitize=address,undefined", "-g"])
        cmd.extend([str(src_path), "-o", str(out_path)])
    else:  # python
        py = shutil.which("python3") or sys.executable
        if not py:
            return ("FAIL", "python3 not found in PATH")
        cmd = [py, "-m", "py_compile", str(src_path)]

    proc = subprocess.run(cmd, capture_output=True, text=True)
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    if proc.returncode != 0:
        first_err = combined.splitlines()[0] if combined else "compile error"
        return ("FAIL", first_err)
    if "warning:" in combined.lower():
        first_warn = next(
            (ln for ln in combined.splitlines() if "warning:" in ln.lower()),
            "compiler warning",
        )
        return ("WARN", first_warn)
    return ("OK", "clean")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify complete code blocks inside a programming textbook Markdown file."
    )
    parser.add_argument("lesson", help="Path to the Markdown lesson file")
    parser.add_argument(
        "--lang",
        default="auto",
        choices=["auto", "c", "cpp", "python"],
        help="Only check blocks of this language (default: auto)",
    )
    parser.add_argument(
        "--keep",
        default=None,
        help="Directory to keep extracted source files and binaries",
    )
    parser.add_argument(
        "--sanitize",
        action="store_true",
        help="Add -fsanitize=address,undefined -g for C/C++ compilation",
    )
    args = parser.parse_args()

    lesson_path = Path(args.lesson)
    if not lesson_path.is_file():
        print(f"ERROR: File not found: {lesson_path}", file=sys.stderr)
        return 2

    text = lesson_path.read_text(encoding="utf-8", errors="replace")
    blocks = extract_code_blocks(text)
    if args.lang != "auto":
        blocks = [b for b in blocks if b.lang == args.lang]

    if not blocks:
        print(f"No matching code blocks found in {lesson_path.name}.")
        return 0

    if args.keep:
        workdir = Path(args.keep)
        workdir.mkdir(parents=True, exist_ok=True)
        cleanup = False
    else:
        workdir = Path(tempfile.mkdtemp(prefix="verify_code_"))
        cleanup = True

    has_fail = False
    counts = {"OK": 0, "WARN": 0, "FAIL": 0, "SKIPPED": 0}
    try:
        print(f"Checking {lesson_path.name} ({len(blocks)} code block(s))")
        print(f"{'#':>3}  {'Line':>5}  {'Lang':<7}  {'Status':<8}  Detail")
        print("-" * 72)
        for block in blocks:
            status, detail = compile_block(block, workdir, args.sanitize)
            counts[status] += 1
            if status == "FAIL":
                has_fail = True
            print(
                f"{block.index:>3}  {block.start_line:>5}  {(block.lang or '-'):<7}  {status:<8}  {detail}"
            )
        print("-" * 72)
        print(
            f"Summary: OK={counts['OK']}, WARN={counts['WARN']}, FAIL={counts['FAIL']}, SKIPPED={counts['SKIPPED']}"
        )
    finally:
        if cleanup:
            shutil.rmtree(workdir, ignore_errors=True)

    return 1 if has_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
