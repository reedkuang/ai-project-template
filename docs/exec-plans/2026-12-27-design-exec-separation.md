# 执行计划：设计文档与执行计划分离

Status: Active
RFC: docs/rfcs/2026-12-27-design-exec-separation.md
Design: N/A

## Phase 1：契约/基线冻结（Lead 串行）

- 本模板仓库无独立代码生成契约；当前基线分支为 `docs/design-exec-separation`（起点 `0d5820e`）。
- 基线验收命令：
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts -p '*_test.py' -v`

## Phase 2：有序实施步骤（单人串行）

- [x] 2.1 更新核心设计与执行计划文档：`docs/rfcs/TEMPLATE.md`、`docs/rfcs/README.md`、`docs/design-docs/TEMPLATE.md`、`docs/design-docs/README.md`、`docs/exec-plans/PLANS.md`。
- [x] 2.2 更新工作流规范、内置技能与全仓联动索引：`AGENTS.md`、`docs/standards/project/agent-workflow.md`、`docs/standards/project/git-workflow.md`、`docs/standards/AGENTS.md`、`docs/standards/project/_INDEX.md`、`docs/agent-index.md`、`docs/verification/README.md`、`README.md`、`.agents/skills/design-rfc/SKILL.md`、`.agents/skills/parallel-dev/SKILL.md`、`.agents/skills/pre-pr-audit/SKILL.md`。
- [x] 2.3 TDD 增强 `scripts/check.py` 与 `scripts/check_test.py`：先补 `docs/exec-plans/` 命名与 `Status: Active | Completed | Superseded` 校验的单测，再复用目录校验逻辑实现并通过全部单测。

## Phase 3：收口验收

- [x] 运行 `python3 scripts/check.py` 与 `python3 -m unittest discover -s scripts -p '*_test.py' -v` 确认全绿。
- [x] 全仓搜索旧表述（“独立执行计划指南”、“并行开发切片与文件足迹”、“写回 RFC”）确认无残留。
- [x] 核对 `git status --short` 与 `git diff`，确认无无关改动。
- [ ] 合入主分支后将 `docs/rfcs/2026-12-27-design-exec-separation.md` 标为 `Implemented (Historical)`，本计划标为 `Status: Completed`。
