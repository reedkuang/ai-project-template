# 轻量 RFC（Spec-First）规范

`docs/rfcs/` 存放需要团队评审的轻量 RFC，用于**评审前对齐决策、验收边界与并行文件足迹**。它不是字段清单、表结构或函数级实现的副本，也不承担长期规格同步职责。

## 何时需要 RFC

新增或修改以下内容，且需要团队评审时，先写 RFC 再实现：

- 公开 API、事件、数据契约或共享接口定义；
- 跨模块/服务边界或数据所有权；
- 权限、安全、认证或兼容性模型；
- 重大架构取舍或迁移方案。

不改变外部行为的小任务（拼写、注释、局部文档、无行为变化的内部整理等）轻量直做，不需要 RFC，在最终回复或提交中注明 `RFC: N/A`。

## 命名与位置

- 文件命名：`docs/rfcs/YYYY-MM-DD-<short-topic>.md`。
- 模板：[TEMPLATE.md](TEMPLATE.md)。
- 需要多步骤执行拆分的任务，由 Lead 在 RFC 的「并行开发切片与文件足迹」中列出 Phase 1 契约/基线冻结清单和 Phase 2 可并行子任务，不另建平行规格文件。

## 状态流转

```text
Draft → Approved → Implemented (Historical)
                 ↘ Superseded / Rejected
```

- `Draft`：讨论中，尚未批准实施。
- `Approved`：团队评审通过，可作为实现与验收依据。
- `Implemented (Historical)`：需求已合入，RFC 仅作为当时决策背景保留。
- `Superseded` / `Rejected`：被新方案取代或未采纳，保留决策记录。

每份 RFC 正文（不含代码块）必须且只能包含一行合法 `Status:`，取值仅限上述五种状态。

## 单一事实源（SSOT）防失步铁律

- RFC 是**评审前对齐决策与验收边界**的文档，**禁止**抄写字段清单、表结构 SQL 或函数级实现步骤。
- 字段与数据结构唯一真相是项目的共享契约源（若有；由 `init-project` 按技术栈落地，例如接口定义、Schema、事件定义或数据库迁移）；细节行为唯一真相是项目源码与自动化测试。
- 需求合入后将 RFC 状态更新为 `Implemented (Historical)`，仅作为当时决策背景保留。
- **明确指示团队成员与 AI Review：不要拿历史 RFC 的细节与后续演进代码挑“未同步”毛病。** 行为是否正确的判断依据是当前共享契约源（若有）、项目源码与自动化测试，以及仍在 `Approved` 状态的 RFC。

## 评审与实施流程

1. Lead 或需求提出者按模板起草 RFC（`Draft`），写清问题、非目标、契约影响索引、可测行为验收和并行文件足迹。
2. 团队评审通过后更新为 `Approved`；Phase 1 由 Lead 串行修改共享契约与接口定义并运行项目约定的生成命令（若适用）冻结契约；无独立共享契约时冻结公共接口与基线提交。
3. Phase 2 由 Lead 按文件足迹派发 Worker 并行实现；Worker 只读 RFC 与已冻结契约，不修改 RFC 和共享契约。
4. Phase 3 串行合入、Rebase 重测并完成集成验收后，将 RFC 状态更新为 `Implemented (Historical)`。

流程细节与角色分工见 [Agent 工程工作流](../standards/project/agent-workflow.md)。项目内置技能位于 `.agents/skills/`：`design-rfc`、`parallel-dev`、`pre-pr-audit`。
