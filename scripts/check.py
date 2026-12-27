#!/usr/bin/env python3
"""语言无关的机械护栏：检查入口完整性、受限资产、技能、RFC、Markdown 链接与来源残留。"""
from __future__ import annotations

import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
IGNORED = {".git", ".worktrees", "__pycache__", ".tools", "node_modules", ".venv"}
REQUIRED = [
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "docs/agent-index.md",
    "docs/rfcs/README.md",
    "docs/rfcs/TEMPLATE.md",
    "docs/design-docs/README.md",
    "docs/design-docs/TEMPLATE.md",
    "docs/standards/AGENTS.md",
    "docs/standards/project/_INDEX.md",
    "docs/standards/project/agent-workflow.md",
    "docs/standards/project/git-workflow.md",
    "docs/standards/project/engineering-principles.md",
    "docs/exec-plans/PLANS.md",
    ".agents/skills/design-rfc/SKILL.md",
    ".agents/skills/parallel-dev/SKILL.md",
    ".agents/skills/pre-pr-audit/SKILL.md",
]
FORBIDDEN_ASSETS = ["openspec", "docs/superpowers/specs", "docs/superpowers/plans"]
TEXT_SUFFIXES = {
    ".md",
    ".markdown",
    ".txt",
    ".yaml",
    ".yml",
    ".py",
    ".sh",
    ".bash",
    ".zsh",
    ".toml",
    ".json",
    ".ini",
    ".cfg",
    ".conf",
    ".env",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".go",
    ".rs",
    ".rb",
    ".java",
    ".kt",
    ".kts",
    ".swift",
    ".c",
    ".h",
    ".cc",
    ".cpp",
    ".hpp",
    ".cs",
    ".php",
    ".lua",
    ".sql",
    ".html",
    ".htm",
    ".css",
    ".scss",
    ".xml",
    ".svg",
    ".gradle",
}
RESIDUE_EXEMPT_FILES = {"scripts/check.py", "scripts/check_test.py"}
RFC_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
RFC_STATUS = re.compile(
    r"^Status:\s+(Draft|Approved|Implemented \(Historical\)|Superseded|Rejected)\s*$"
)
EXEC_PLAN_STATUS = re.compile(r"^Status:\s+(Active|Completed|Superseded)\s*$")
RFC_STATUS_LINE = re.compile(r"^\s*Status:")
ENGLISH_TEMPLATE = re.compile(
    r"^# .* Implementation Plan$|^## File Structure$|^\*\*(Goal|Architecture|Tech Stack):\*\*",
    re.M,
)
SOURCE_RESIDUE = re.compile(
    r"/Users/[^/\s]+/"
    r"|[A-Za-z]:\\Users\\[^/\\\s]+\\"
    r"|go-kratos"
    r"|schemas/protobuf"
    r"|go-microservice-template"
    r"|golangci-lint"
)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")


def _strip_fenced_code(text: str) -> str:
    """移除 fenced code block（``` 或 ~~~），保留其余行用于检查。"""
    kept: list[str] = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        stripped = line.lstrip()
        if not fence_char:
            match = re.match(r"(`{3,}|~{3,})", stripped)
            if match:
                fence_char = match.group(1)[0]
                fence_len = len(match.group(1))
                continue
            kept.append(line)
            continue
        candidate = stripped.rstrip()
        if len(candidate) >= fence_len and set(candidate) == {fence_char}:
            fence_char = ""
            fence_len = 0
    return "\n".join(kept)


def files(root: Path = ROOT) -> list[Path]:
    root = Path(root)
    result: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in IGNORED)
        for name in sorted(filenames):
            result.append(Path(dirpath) / name)
    return result


def _skill_failures(root: Path) -> list[str]:
    failures: list[str] = []
    skills_dir = root / ".agents/skills"
    if not skills_dir.is_dir():
        return failures
    for entry in sorted(skills_dir.iterdir()):
        relative = entry.relative_to(root)
        if entry.name.startswith("openspec-"):
            failures.append(f"禁止引入已废弃技能：{relative}")
            continue
        if not entry.is_dir():
            continue
        skill_file = entry / "SKILL.md"
        if not skill_file.is_file():
            failures.append(f"技能缺少 SKILL.md：{relative}")
            continue
        skill_relative = skill_file.relative_to(root)
        text = _read_text(skill_file)
        match = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.S | re.M)
        if not match:
            failures.append(f"技能缺少有效 YAML frontmatter：{skill_relative}")
            continue
        frontmatter = match.group(1)
        for field in ("name", "description"):
            line = re.search(rf"^{field}:[ \t]*(.*?)[ \t]*$", frontmatter, re.M)
            raw_value = line.group(1).strip() if line else ""
            if not raw_value:
                failures.append(f"技能 frontmatter 缺少 {field}：{skill_relative}")
                continue
            if raw_value[0] in "\"'":
                quote = raw_value[0]
                if len(raw_value) < 2 or not raw_value.endswith(quote):
                    failures.append(f"技能 frontmatter 的 {field} 引号未闭合：{skill_relative}")
                elif not raw_value[1:-1].strip():
                    failures.append(f"技能 frontmatter 缺少 {field}：{skill_relative}")
                continue
            if ": " in raw_value or raw_value.endswith(":"):
                failures.append(
                    f"技能 frontmatter 的 {field} 为未加引号的裸标量且包含冒号，属非法 YAML：{skill_relative}"
                )
    return failures


def _managed_doc_dir_failures(
    root: Path,
    rel_dir: str,
    label: str,
    *,
    ignored_names: set[str],
    status_pattern: re.Pattern[str],
    require_template_draft: bool = True,
) -> list[str]:
    failures: list[str] = []
    target_dir = root / rel_dir
    if target_dir.is_dir():
        for path in sorted(target_dir.glob("*.md")):
            if path.name in ignored_names:
                continue
            relative = path.relative_to(root)
            if not RFC_NAME.fullmatch(path.name):
                failures.append(f"{label} 文件名不符合 YYYY-MM-DD-<short-topic>.md：{relative}")
            prose = _strip_fenced_code(_read_text(path))
            status_lines = [
                line.strip() for line in prose.splitlines() if RFC_STATUS_LINE.match(line)
            ]
            if len(status_lines) != 1:
                failures.append(
                    f"{label} 必须包含且仅包含一行 Status 声明：{relative}（发现 {len(status_lines)} 行）"
                )
            for line in status_lines:
                if not status_pattern.fullmatch(line):
                    failures.append(f"{label} 含非法 Status 行：{relative} → {line}")
    if require_template_draft:
        template = target_dir / "TEMPLATE.md"
        if template.is_file():
            prose = _strip_fenced_code(_read_text(template))
            if not any(line.strip() == "Status: Draft" for line in prose.splitlines()):
                failures.append(f"{label} 模板缺少 Status: Draft")
    return failures


def _rfc_failures(root: Path) -> list[str]:
    failures = _managed_doc_dir_failures(
        root,
        "docs/rfcs",
        "RFC",
        ignored_names={"README.md", "TEMPLATE.md"},
        status_pattern=RFC_STATUS,
    )
    failures.extend(
        _managed_doc_dir_failures(
            root,
            "docs/design-docs",
            "详细设计文档",
            ignored_names={"README.md", "TEMPLATE.md"},
            status_pattern=RFC_STATUS,
        )
    )
    failures.extend(
        _managed_doc_dir_failures(
            root,
            "docs/exec-plans",
            "执行计划",
            ignored_names={"PLANS.md"},
            status_pattern=EXEC_PLAN_STATUS,
            require_template_draft=False,
        )
    )
    return failures


def _markdown_failures(root: Path, path: Path, relative: Path, text: str) -> list[str]:
    failures: list[str] = []
    prose = _strip_fenced_code(text)
    for target in re.findall(r"\]\(([^)\n]+)\)", prose):
        target = target.split(' "')[0].strip("<>")
        parts = urlsplit(target)
        if parts.scheme or target.startswith("#") or target.startswith("//"):
            continue
        if not parts.path:
            continue
        decoded = unquote(parts.path)
        if decoded.startswith("/"):
            destination = root / decoded.lstrip("/")
        else:
            destination = path.parent / decoded
        if not destination.exists():
            failures.append(f"失效链接：{relative} → {target}")
    if ENGLISH_TEMPLATE.search(prose):
        failures.append(f"英文模板残留：{relative}")
    return failures


def _residue_failures(relative: Path, text: str) -> list[str]:
    if relative.as_posix() in RESIDUE_EXEMPT_FILES:
        return []
    if SOURCE_RESIDUE.search(text):
        return [f"来源项目或个人路径残留：{relative}"]
    return []


def collect_failures(root: Path = ROOT) -> list[str]:
    root = Path(root).resolve()
    failures: list[str] = []
    for name in REQUIRED:
        if not (root / name).is_file():
            failures.append(f"缺少入口：{name}")
    for name in FORBIDDEN_ASSETS:
        if (root / name).exists():
            failures.append(f"禁止引入已废弃或受限资产：{name}")
    failures.extend(_skill_failures(root))
    failures.extend(_rfc_failures(root))
    for path in files(root):
        relative = path.relative_to(root)
        suffix = path.suffix.lower()
        if suffix == ".md":
            text = _read_text(path)
            failures.extend(_markdown_failures(root, path, relative, text))
            failures.extend(_residue_failures(relative, text))
        elif suffix in TEXT_SUFFIXES:
            failures.extend(_residue_failures(relative, _read_text(path)))
    # 项目自定义扩展检查点：项目初始化后，可在此追加语言、架构或目录边界检查函数，
    # 或将新增必选入口加入 REQUIRED；新检查只需把错误信息追加到 failures。
    return failures


def check(root: Path = ROOT) -> int:
    failures = collect_failures(root)
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("文档入口、RFC 规范、技能 frontmatter、Markdown 链接与来源残留检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(check())
