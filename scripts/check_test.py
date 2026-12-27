#!/usr/bin/env python3
"""scripts/check.py 的单元测试，覆盖正向与负向校验场景。"""
from __future__ import annotations

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check

REQUIRED_ENTRIES = [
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


def _write(root: Path, relative: str, content: str = "") -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _rewrite(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def build_valid_repo(root: Path) -> None:
    """构造最小合法仓库：17 个必选入口 + 可选的 init-project 技能。"""
    for name in REQUIRED_ENTRIES:
        if name in {"docs/rfcs/TEMPLATE.md", "docs/design-docs/TEMPLATE.md"}:
            content = "# 设计模板\n\nStatus: Draft\n"
        elif name.startswith(".agents/skills/"):
            skill_name = Path(name).parent.name
            content = (
                "---\n"
                f"name: {skill_name}\n"
                f'description: "{skill_name} 技能说明"\n'
                "---\n\n"
                f"# {skill_name}\n"
            )
        else:
            content = "# 文档\n"
        _write(root, name, content)
    _write(
        root,
        ".agents/skills/init-project/SKILL.md",
        '---\nname: init-project\ndescription: "初始化项目: 确认技术栈"\n---\n\n# init-project\n',
    )


class CheckScriptTests(unittest.TestCase):
    def test_module_constants_and_interfaces(self) -> None:
        self.assertEqual(check.ROOT, Path(__file__).resolve().parents[1])
        self.assertTrue(
            {".git", ".worktrees", "__pycache__", ".tools", "node_modules", ".venv"}
            <= check.IGNORED
        )
        self.assertEqual(check.REQUIRED, REQUIRED_ENTRIES)
        self.assertEqual(len(check.REQUIRED), 17)
        self.assertNotIn(".agents/skills/init-project/SKILL.md", check.REQUIRED)
        self.assertEqual(
            check.FORBIDDEN_ASSETS,
            ["openspec", "docs/superpowers/specs", "docs/superpowers/plans"],
        )
        self.assertTrue(callable(check.collect_failures))
        self.assertTrue(callable(check.check))

    def test_valid_minimal_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            self.assertEqual(check.collect_failures(root), [])
            shutil.rmtree(root / ".agents/skills/init-project")
            self.assertEqual(check.collect_failures(root), [])

    def test_current_repository_passes(self) -> None:
        self.assertEqual(check.collect_failures(check.ROOT), [])

    def test_missing_required_entry_fails(self) -> None:
        for name in REQUIRED_ENTRIES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                build_valid_repo(root)
                path = root / name
                path.unlink()
                if path.name == "SKILL.md":
                    # 连技能目录一并删除，避免额外触发“缺少 SKILL.md”噪音。
                    shutil.rmtree(path.parent)
                failures = check.collect_failures(root)
                self.assertEqual(failures, [f"缺少入口：{name}"])

    def test_forbidden_assets_fail(self) -> None:
        for name in check.FORBIDDEN_ASSETS:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                build_valid_repo(root)
                (root / name).mkdir(parents=True, exist_ok=True)
                failures = check.collect_failures(root)
                self.assertEqual(failures, [f"禁止引入已废弃或受限资产：{name}"])

    def test_skill_frontmatter_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            skills = root / ".agents/skills"

            # 带引号且包含 ": " 的描述合法，通过。
            _write(
                root,
                ".agents/skills/quoted-colon/SKILL.md",
                '---\nname: quoted-colon\ndescription: "使用工具: 说明"\n---\n\n# 技能\n',
            )
            _write(
                root,
                ".agents/skills/single-quoted-colon/SKILL.md",
                "---\nname: single-quoted-colon\ndescription: '使用工具: 说明'\n---\n\n# 技能\n",
            )
            self.assertEqual(check.collect_failures(root), [])

            # openspec-* 技能目录禁止。
            _write(
                root,
                ".agents/skills/openspec-foo/SKILL.md",
                '---\nname: openspec-foo\ndescription: "废弃技能"\n---\n\n# 技能\n',
            )
            failures = check.collect_failures(root)
            self.assertTrue(
                any("openspec-foo" in item and "禁止" in item for item in failures),
                failures,
            )
            shutil.rmtree(skills / "openspec-foo")

            # 缺少 SKILL.md。
            (skills / "missing-skill").mkdir()
            failures = check.collect_failures(root)
            self.assertIn(
                f"技能缺少 SKILL.md：{Path('.agents/skills/missing-skill')}",
                failures,
            )
            (skills / "missing-skill").rmdir()

            # 缺少 frontmatter。
            _write(root, ".agents/skills/no-fm/SKILL.md", "# 无 frontmatter\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"技能缺少有效 YAML frontmatter：{Path('.agents/skills/no-fm/SKILL.md')}",
                failures,
            )
            shutil.rmtree(skills / "no-fm")

            # 引号未闭合。
            _write(
                root,
                ".agents/skills/unclosed/SKILL.md",
                '---\nname: unclosed\ndescription: "未闭合\n---\n\n# 技能\n',
            )
            failures = check.collect_failures(root)
            self.assertTrue(
                any("unclosed/SKILL.md" in item and "引号未闭合" in item for item in failures),
                failures,
            )
            shutil.rmtree(skills / "unclosed")

            # 未加引号的裸标量包含 ": "。
            _write(
                root,
                ".agents/skills/bare-colon/SKILL.md",
                "---\nname: bare-colon\ndescription: 使用工具: 说明\n---\n\n# 技能\n",
            )
            failures = check.collect_failures(root)
            self.assertTrue(
                any("bare-colon/SKILL.md" in item and "裸标量" in item for item in failures),
                failures,
            )
            shutil.rmtree(skills / "bare-colon")

            # 未加引号的裸标量以 ":" 结尾。
            _write(
                root,
                ".agents/skills/bare-ending/SKILL.md",
                "---\nname: bare-ending\ndescription: 说明:\n---\n\n# 技能\n",
            )
            failures = check.collect_failures(root)
            self.assertTrue(
                any("bare-ending/SKILL.md" in item and "裸标量" in item for item in failures),
                failures,
            )
            shutil.rmtree(skills / "bare-ending")

            # 空引号字段。
            _write(
                root,
                ".agents/skills/empty-name/SKILL.md",
                '---\nname: ""\ndescription: "说明"\n---\n\n# 技能\n',
            )
            failures = check.collect_failures(root)
            self.assertIn(
                f"技能 frontmatter 缺少 name：{Path('.agents/skills/empty-name/SKILL.md')}",
                failures,
            )
            shutil.rmtree(skills / "empty-name")

            # 缺少 description 字段。
            _write(root, ".agents/skills/no-desc/SKILL.md", "---\nname: no-desc\n---\n\n# 技能\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"技能 frontmatter 缺少 description：{Path('.agents/skills/no-desc/SKILL.md')}",
                failures,
            )
            shutil.rmtree(skills / "no-desc")

            # init-project 存在时同样受检：非法 frontmatter 必须报错。
            init_skill = skills / "init-project/SKILL.md"
            _rewrite(
                init_skill,
                "---\nname: init-project\ndescription: 初始化: 非法裸标量\n---\n\n# init-project\n",
            )
            failures = check.collect_failures(root)
            self.assertTrue(
                any("init-project/SKILL.md" in item and "裸标量" in item for item in failures),
                failures,
            )

    def test_rfc_name_and_status_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            rfcs = root / "docs/rfcs"

            # 全部合法状态值均可通过。
            for status in (
                "Draft",
                "Approved",
                "Implemented (Historical)",
                "Superseded",
                "Rejected",
            ):
                with self.subTest(valid_status=status):
                    _rewrite(rfcs / "2026-12-26-valid-topic.md", f"# RFC\n\nStatus: {status}\n")
                    self.assertEqual(check.collect_failures(root), [])
            (rfcs / "2026-12-26-valid-topic.md").unlink()

            # 非法文件名。
            for bad_name in (
                "invalid-name.md",
                "2026-12-26-Topic.md",
                "2026-12-26-topic_name.md",
                "2026-12-26-.md",
            ):
                with self.subTest(bad_name=bad_name):
                    _write(root, f"docs/rfcs/{bad_name}", "# RFC\n\nStatus: Draft\n")
                    failures = check.collect_failures(root)
                    self.assertIn(
                        f"RFC 文件名不符合 YYYY-MM-DD-<short-topic>.md：{Path('docs/rfcs') / bad_name}",
                        failures,
                    )
                    (rfcs / bad_name).unlink()

            # 缺少 Status。
            _rewrite(rfcs / "2026-12-26-missing-status.md", "# RFC\n\n没有状态。\n")
            failures = check.collect_failures(root)
            self.assertIn(
                "RFC 必须包含且仅包含一行 Status 声明："
                f"{Path('docs/rfcs/2026-12-26-missing-status.md')}（发现 0 行）",
                failures,
            )
            (rfcs / "2026-12-26-missing-status.md").unlink()

            # 重复 Status。
            _rewrite(
                rfcs / "2026-12-26-dup-status.md",
                "# RFC\n\nStatus: Draft\n\nStatus: Approved\n",
            )
            failures = check.collect_failures(root)
            self.assertIn(
                "RFC 必须包含且仅包含一行 Status 声明："
                f"{Path('docs/rfcs/2026-12-26-dup-status.md')}（发现 2 行）",
                failures,
            )
            (rfcs / "2026-12-26-dup-status.md").unlink()

            # 非法状态值。
            _rewrite(rfcs / "2026-12-26-bad-status.md", "# RFC\n\nStatus: Fake\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"RFC 含非法 Status 行：{Path('docs/rfcs/2026-12-26-bad-status.md')} → Status: Fake",
                failures,
            )
            (rfcs / "2026-12-26-bad-status.md").unlink()

            # 代码块内的 Status: Fake 不触发误报。
            _rewrite(
                rfcs / "2026-12-26-fenced-status.md",
                "# RFC\n\nStatus: Draft\n\n```markdown\nStatus: Fake\n```\n",
            )
            self.assertEqual(check.collect_failures(root), [])

            # 仅代码块内出现 Status 时仍视为缺失。
            _rewrite(
                rfcs / "2026-12-26-fenced-status.md",
                "# RFC\n\n```markdown\nStatus: Draft\n```\n",
            )
            failures = check.collect_failures(root)
            self.assertIn(
                "RFC 必须包含且仅包含一行 Status 声明："
                f"{Path('docs/rfcs/2026-12-26-fenced-status.md')}（发现 0 行）",
                failures,
            )
            (rfcs / "2026-12-26-fenced-status.md").unlink()

            # 模板缺少 Status: Draft。
            template = rfcs / "TEMPLATE.md"
            _rewrite(template, "# RFC 模板\n\n填写说明。\n")
            failures = check.collect_failures(root)
            self.assertIn("RFC 模板缺少 Status: Draft", failures)

            # 仅代码块内出现 Status: Draft 不算满足模板要求。
            _rewrite(template, "# RFC 模板\n\n```markdown\nStatus: Draft\n```\n")
            failures = check.collect_failures(root)
            self.assertIn("RFC 模板缺少 Status: Draft", failures)

    def test_design_doc_name_and_status_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            design_docs = root / "docs/design-docs"

            for status in (
                "Draft",
                "Approved",
                "Implemented (Historical)",
                "Superseded",
                "Rejected",
            ):
                with self.subTest(valid_status=status):
                    _rewrite(
                        design_docs / "2026-12-27-feature-detail.md",
                        f"# 详细设计\n\nStatus: {status}\n",
                    )
                    self.assertEqual(check.collect_failures(root), [])
            (design_docs / "2026-12-27-feature-detail.md").unlink()

            _write(root, "docs/design-docs/BadName.md", "# 详细设计\n\nStatus: Draft\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"详细设计文档 文件名不符合 YYYY-MM-DD-<short-topic>.md：{Path('docs/design-docs/BadName.md')}",
                failures,
            )
            (design_docs / "BadName.md").unlink()

            _rewrite(design_docs / "2026-12-27-missing-status.md", "# 详细设计\n\n无状态。\n")
            failures = check.collect_failures(root)
            self.assertIn(
                "详细设计文档 必须包含且仅包含一行 Status 声明："
                f"{Path('docs/design-docs/2026-12-27-missing-status.md')}（发现 0 行）",
                failures,
            )
            (design_docs / "2026-12-27-missing-status.md").unlink()

            _rewrite(design_docs / "2026-12-27-bad-status.md", "# 详细设计\n\nStatus: Unknown\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"详细设计文档 含非法 Status 行：{Path('docs/design-docs/2026-12-27-bad-status.md')} → Status: Unknown",
                failures,
            )
            (design_docs / "2026-12-27-bad-status.md").unlink()

            template = design_docs / "TEMPLATE.md"
            _rewrite(template, "# 详细设计模板\n\n无状态。\n")
            failures = check.collect_failures(root)
            self.assertIn("详细设计文档 模板缺少 Status: Draft", failures)

    def test_exec_plan_name_and_status_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            exec_plans = root / "docs/exec-plans"

            # 主执行计划与子施工单在全部合法状态下均可通过。
            for name in ("2026-12-27-topic.md", "2026-12-27-topic-task-a.md"):
                for status in ("Active", "Completed", "Superseded"):
                    with self.subTest(name=name, valid_status=status):
                        _rewrite(exec_plans / name, f"# 执行计划\n\nStatus: {status}\n")
                        self.assertEqual(check.collect_failures(root), [])
                (exec_plans / name).unlink()

            # 代码块内的非法 Status 不触发误报。
            _rewrite(
                exec_plans / "2026-12-27-fenced.md",
                "# 执行计划\n\nStatus: Active\n\n```markdown\nStatus: Draft\n```\n",
            )
            self.assertEqual(check.collect_failures(root), [])
            (exec_plans / "2026-12-27-fenced.md").unlink()

            # 非法文件名。
            _write(root, "docs/exec-plans/BadPlan.md", "# 执行计划\n\nStatus: Active\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"执行计划 文件名不符合 YYYY-MM-DD-<short-topic>.md：{Path('docs/exec-plans/BadPlan.md')}",
                failures,
            )
            (exec_plans / "BadPlan.md").unlink()

            # 缺少 Status（含仅在代码块中出现）。
            _rewrite(
                exec_plans / "2026-12-27-missing-status.md",
                "# 执行计划\n\n```markdown\nStatus: Active\n```\n",
            )
            failures = check.collect_failures(root)
            self.assertIn(
                "执行计划 必须包含且仅包含一行 Status 声明："
                f"{Path('docs/exec-plans/2026-12-27-missing-status.md')}（发现 0 行）",
                failures,
            )
            (exec_plans / "2026-12-27-missing-status.md").unlink()

            # 重复 Status。
            _rewrite(
                exec_plans / "2026-12-27-dup-status.md",
                "# 执行计划\n\nStatus: Active\n\nStatus: Completed\n",
            )
            failures = check.collect_failures(root)
            self.assertIn(
                "执行计划 必须包含且仅包含一行 Status 声明："
                f"{Path('docs/exec-plans/2026-12-27-dup-status.md')}（发现 2 行）",
                failures,
            )
            (exec_plans / "2026-12-27-dup-status.md").unlink()

            # 非法状态值（如设计文档状态 Draft/Approved 不允许出现在执行计划中）。
            _rewrite(exec_plans / "2026-12-27-bad-status.md", "# 执行计划\n\nStatus: Draft\n")
            failures = check.collect_failures(root)
            self.assertIn(
                f"执行计划 含非法 Status 行：{Path('docs/exec-plans/2026-12-27-bad-status.md')} → Status: Draft",
                failures,
            )
            (exec_plans / "2026-12-27-bad-status.md").unlink()

    def test_markdown_links_and_english_template_residue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            readme = root / "README.md"

            # 有效相对链接、锚点与外部链接不报错。
            _rewrite(
                readme,
                "# 项目\n\n[入口](docs/agent-index.md)\n"
                "[锚点](#章节)\n[外部](https://example.com/x)\n",
            )
            self.assertEqual(check.collect_failures(root), [])

            # 失效相对链接。
            _rewrite(readme, "# 项目\n\n[失效](missing.md)\n")
            failures = check.collect_failures(root)
            self.assertIn("失效链接：README.md → missing.md", failures)

            # 带标题的失效相对链接。
            _rewrite(readme, '# 项目\n\n[失效](missing.md "标题")\n')
            failures = check.collect_failures(root)
            self.assertIn("失效链接：README.md → missing.md", failures)

            # 代码块内的失效链接不误报。
            _rewrite(readme, "# 项目\n\n```markdown\n[示例](not-exist.md)\n```\n")
            self.assertEqual(check.collect_failures(root), [])

            # 波浪线 fenced code 内的失效链接不误报。
            _rewrite(readme, "# 项目\n\n~~~markdown\n[示例](not-exist.md)\n~~~\n")
            self.assertEqual(check.collect_failures(root), [])

            # 英文计划模板残留。
            for line in (
                "# Foo Implementation Plan",
                "## File Structure",
                "**Goal:** 目标",
                "**Architecture:** 架构",
                "**Tech Stack:** 技术",
            ):
                with self.subTest(residue=line):
                    _rewrite(readme, f"# 项目\n\n{line}\n")
                    failures = check.collect_failures(root)
                    self.assertIn("英文模板残留：README.md", failures)

            # 代码块内的英文模板残留不误报。
            _rewrite(
                readme,
                "# 项目\n\n```markdown\n# Foo Implementation Plan\n## File Structure\n**Goal:** x\n```\n",
            )
            self.assertEqual(check.collect_failures(root), [])

    def test_source_and_personal_path_residue(self) -> None:
        residues = [
            "/Users/alice/foo",
            "C:\\Users\\alice\\foo",
            "go-kratos",
            "schemas/protobuf",
            "go-microservice-template",
            "golangci-lint",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            for suffix in (".md", ".yml", ".yaml", ".py", ".sh"):
                for index, residue in enumerate(residues):
                    relative = f"residue-{index}{suffix}"
                    with self.subTest(suffix=suffix, residue=residue):
                        path = _write(root, relative, f"内容：{residue}\n")
                        failures = check.collect_failures(root)
                        self.assertIn(f"来源项目或个人路径残留：{relative}", failures)
                        path.unlink()

            # 被 IGNORED 的目录整体跳过，即使含残留、失效链接与英文模板。
            for ignored in (".worktrees", ".git", "__pycache__", ".tools", "node_modules", ".venv"):
                with self.subTest(ignored=ignored):
                    _write(
                        root,
                        f"{ignored}/nested/notes.md",
                        "# Foo Implementation Plan\n\n[失效](missing.md)\n\n/Users/alice/foo\n",
                    )
                    self.assertEqual(check.collect_failures(root), [])
                    shutil.rmtree(root / ignored)

    def test_check_scripts_excluded_from_residue_scan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            _write(
                root,
                "scripts/check.py",
                "# /Users/alice/foo go-kratos schemas/protobuf golangci-lint\n",
            )
            _write(root, "scripts/check_test.py", "# C:\\Users\\alice\\foo golangci-lint\n")
            self.assertEqual(check.collect_failures(root), [])

            _write(root, "scripts/helper.py", "# go-kratos\n")
            failures = check.collect_failures(root)
            self.assertIn("来源项目或个人路径残留：scripts/helper.py", failures)

    def test_check_exit_codes_and_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                exit_code = check.check(root)
            self.assertEqual(exit_code, 0)
            self.assertEqual(stderr.getvalue(), "")
            self.assertTrue(stdout.getvalue().strip())

            (root / "AGENTS.md").unlink()
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                exit_code = check.check(root)
            self.assertEqual(exit_code, 1)
            self.assertIn("缺少入口：AGENTS.md", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
