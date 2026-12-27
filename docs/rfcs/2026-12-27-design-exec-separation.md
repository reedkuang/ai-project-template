# RFC：设计文档与执行计划分离（Design vs Execution Separation）

Status: Approved
Owner: Lead
Reviewers: User
Date: 2026-12-27

## 1. 问题与目标

现有模板将“并行开发切片、文件足迹与 Phase 1 契约冻结 Commit SHA”直接写在 `docs/rfcs/` 与 `docs/design-docs/` 中，导致设计文档在 `Approved` 后仍需在施工期反复回改，违背单一事实源与设计冻结原则。本次调整旨在彻底落实“设计归设计、施工归执行计划”：`docs/rfcs/` 与 `docs/design-docs/` 在 `Approved` 后冻结只读，所有施工编排、契约冻结 SHA、并行切片/文件足迹与按需子施工单统一归口到 `docs/exec-plans/`，并补充 `scripts/check.py` 机械护栏。

## 2. 非目标（Non-goals）

- 不改变 `docs/rfcs/` 与 `docs/design-docs/` 的 5 态生命周期（`Draft / Approved / Implemented (Historical) / Superseded / Rejected`）。
- 不新增 `docs/exec-plans/TEMPLATE.md` 独立模板文件（主计划与子施工单模板保留在 `docs/exec-plans/PLANS.md` 中）。
- 不改变 `scripts/check.py` 现有的 17 个必选入口与 `FORBIDDEN_ASSETS` 列表。

## 3. 整体架构与契约影响索引

- 设计模板与规范：`docs/rfcs/TEMPLATE.md`、`docs/rfcs/README.md`、`docs/design-docs/TEMPLATE.md`、`docs/design-docs/README.md`
- 执行计划规范：`docs/exec-plans/PLANS.md`
- 工程工作流与全局路由：`AGENTS.md`、`docs/standards/project/agent-workflow.md`、`docs/standards/project/git-workflow.md`、`docs/standards/AGENTS.md`、`docs/standards/project/_INDEX.md`、`docs/agent-index.md`、`docs/verification/README.md`、`README.md`
- 内置项目级技能：`.agents/skills/design-rfc/SKILL.md`、`.agents/skills/parallel-dev/SKILL.md`、`.agents/skills/pre-pr-audit/SKILL.md`
- 机械护栏与回归测试：`scripts/check.py`、`scripts/check_test.py`
- 兼容性与迁移影响：下游基于本模板初始化的项目同步后，需确保 `docs/exec-plans/` 下已有的计划文件（`PLANS.md` 除外）符合 `YYYY-MM-DD-<slug>.md` 命名且含唯一合法 `Status:` 行。
- 下游功能详细设计（如拆分）：无

## 4. 关键行为验收（WHEN/THEN）

- WHEN RFC 或功能详细设计状态更新为 `Approved` THEN 该设计文档冻结只读，统一在 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 创建主执行计划承载契约冻结 SHA、任务切片（或串行步骤）与收口验收，不再回改设计文档。
- WHEN `docs/exec-plans/` 中存在符合 `YYYY-MM-DD-<topic>.md` 或 `YYYY-MM-DD-<topic>-<task>.md` 命名且正文（不含代码块）含且仅含一行 `Status: Active | Completed | Superseded` 的文档 THEN `python3 scripts/check.py` 通过。
- WHEN `docs/exec-plans/` 中存在非法文件名、缺失/重复/非法 `Status:` 行（含仅出现在代码块内）的文档 THEN `python3 scripts/check.py` 返回非零退出码并输出清晰中文错误。
- WHEN 在全仓执行 `python3 scripts/check.py` 与 `python3 -m unittest discover -s scripts -p '*_test.py' -v` THEN 全部通过，且全仓不再残留“独立执行计划指南 / 在 RFC 中写回冻结 SHA”等旧表述。

## 5. 关键取舍与风险

- 备选方案与放弃理由：
  - 放弃“仅在需要并行时才创建主执行计划”，因为单人串行与并行分叉会增加 Agent 误判成本；统一入口下，单人串行仅写轻量有序步骤即可。
  - 放弃“仅改核心 9 个文件、不碰 `scripts/check.py`”，因为全仓存在 6 处旧口径索引，且 `docs/exec-plans/` 升格为主入口后需要机械护栏兜底。
- 主要风险与缓解措施：下游已有项目同步 `scripts/check.py` 时，若旧执行计划未按 `YYYY-MM-DD-<slug>.md` 命名或缺少 `Status:` 行会触发校验失败；缓解措施是在错误信息中清晰提示命名与状态要求。
- 回滚方式：回退分支 `docs/design-exec-separation` 对应提交即可完整恢复。

> 评审通过（`Status: Approved`）后本 RFC 冻结只读；实施切片、契约冻结记录与任务派发转入 `docs/exec-plans/2026-12-27-design-exec-separation.md`。
