# 概要设计 RFC（整体架构）规范

`docs/rfcs/` 存放**概要设计（整体架构）**级别的轻量 RFC，用于**开工前对齐系统级架构决策、模块边界、公共契约方向与验收红线**。它不是字段清单、表结构或函数级实现的副本，也不承担长期规格同步职责。

## 何时写概要 RFC（`docs/rfcs/`）

无论单人开发还是团队协作，涉及以下**整体架构或跨模块级**决策时，先落 `docs/rfcs/`：

- 项目起步定位、整体架构设计与核心技术选型；
- 系统级模块划分、跨模块/跨服务边界或数据所有权调整；
- 公开 API、事件、共享数据契约方向或核心协议变更；
- 权限、安全、认证、兼容性模型或重大架构迁移方案。

**与 `docs/design-docs/` 的边界**：

- **概要设计 / 整体架构** → 放 `docs/rfcs/`；
- **单个具体功能的详细设计** → 放 `docs/design-docs/`（见 [功能详细设计规范](../design-docs/README.md)）；
- **不改变外部行为的小任务**（拼写、注释、局部文档、无行为变化的内部整理等）→ 轻量直做，免写 RFC 与详设，在最终回复或提交中注明 `RFC: N/A`。

## 命名与位置

- 文件命名：`docs/rfcs/YYYY-MM-DD-<short-topic>.md`。
- 模板：[TEMPLATE.md](TEMPLATE.md)。
- RFC 审批通过（`Approved`）后冻结只读；接下来统一由 Lead 在 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 创建主执行计划承载契约冻结与实施切片（复杂单功能可先下拆 `docs/design-docs/` 详细设计，并在详设中回链本 RFC）。

## 状态流转

```text
Draft → Approved → Implemented (Historical)
                 ↘ Superseded / Rejected
```

- `Draft`：讨论与起草中，尚未确认实施。
- `Approved`：方案已确认/评审通过，可作为实现与验收依据。
- `Implemented (Historical)`：方案已合入落地，RFC 仅作为当时架构决策背景保留。
- `Superseded` / `Rejected`：被新方案取代或未采纳，保留决策记录。

每份 RFC 正文（不含代码块）必须且只能包含一行合法 `Status:`，取值仅限上述五种状态（由 `scripts/check.py` 机械校验）。

## 单一事实源（SSOT）防失步铁律

- RFC 是**开工前对齐架构决策与验收边界**的文档，**禁止**抄写完整字段清单、表结构 SQL 或函数级实现步骤。
- 字段与数据结构唯一真相是项目的共享契约源（若有；由 `init-project` 按技术栈落地，例如接口定义、Schema、事件定义或数据库迁移）；细节行为唯一真相是项目源码与自动化测试。
- 合入后将 RFC 状态更新为 `Implemented (Historical)`，仅作为当时决策背景保留。
- **明确指示团队成员与 AI Review：不要拿历史 RFC 的细节与后续演进代码挑“未同步”毛病。** 行为是否正确的判断依据是当前共享契约源（若有）、项目源码与自动化测试，以及仍在 `Approved` 状态的设计文档（`docs/rfcs/` 或 `docs/design-docs/`）。

## 评审与实施流程

1. Lead 或需求提出者按模板起草概要 RFC（`Draft`），写清问题、非目标、架构/契约影响索引与可测行为验收（以及下游功能详设拆分，如有）。
2. 确认/评审通过后更新为 `Approved`（此后 RFC 冻结只读）；Lead 在 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 创建主执行计划，完成 Phase 1 共享契约/基线冻结并将冻结 Commit SHA 记录在主执行计划中。
3. Phase 2 由 Lead 按主执行计划中的文件足迹（及按需下钻的子施工单）派发子 Agent 或 Worker 并行实现（单人串行则按有序步骤推进）；Worker 只读指定文档片段、对应子施工单与已冻结契约，不修改 `docs/rfcs/`、`docs/design-docs/` 和共享契约。
4. Phase 3 串行合入、Rebase 重测并完成集成验收后，将 RFC 状态更新为 `Implemented (Historical)`，并将主执行计划及全部子施工单更新为 `Status: Completed`。

流程细节与角色分工见 [Agent 工程工作流](../standards/project/agent-workflow.md)。项目内置技能位于 `.agents/skills/`：`design-rfc`、`parallel-dev`、`pre-pr-audit`。
