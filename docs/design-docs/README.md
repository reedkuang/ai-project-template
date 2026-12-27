# 功能详细设计规范

`docs/design-docs/` 存放**单个具体功能的详细设计**，用于开工前对齐该功能的业务/交互流程、模块内部设计、边界与错误语义及可测验收标准。合入后归档为历史设计背景，不承担长期规格同步职责。

## 何时写功能详细设计（`docs/design-docs/`）

开发或演进单个具体功能、且无需调整整体架构时，落 `docs/design-docs/`：

- 在既有架构与模块边界内新增单个业务功能或能力；
- 单个模块内部较复杂的交互流程、状态流转、边界条件或并发/幂等设计；
- 基于已确认概要 RFC（`docs/rfcs/`）下拆出来的具体功能详细设计。

**与 `docs/rfcs/` 的边界**：

- **整体架构、跨模块边界、技术选型、公开契约/协议方向或重大迁移** → 放 `docs/rfcs/`（见 [概要设计 RFC 规范](../rfcs/README.md)）；
- **单个具体功能的详细设计** → 放 `docs/design-docs/`；
- **不改变外部行为的多步骤重构或复杂修复** → 放 `docs/exec-plans/`（见 [执行计划指南](../exec-plans/PLANS.md)）；
- **不改变外部行为的小任务** → 轻量直做，免写文档。

## 命名与位置

- 文件命名：`docs/design-docs/YYYY-MM-DD-<short-topic>.md`。
- 模板：[TEMPLATE.md](TEMPLATE.md)。

## 状态流转

与 `docs/rfcs/` 保持一致的 5 态生命周期：

```text
Draft → Approved → Implemented (Historical)
                 ↘ Superseded / Rejected
```

- `Draft`：设计起草与讨论中，尚未确认实施。
- `Approved`：详细设计已确认并冻结只读，可作为执行计划编写与验收依据。
- `Implemented (Historical)`：功能已合入落地，仅作为当时设计背景保留。
- `Superseded` / `Rejected`：被新设计取代或未采纳，保留记录。

每份详细设计正文（不含代码块）必须且只能包含一行合法 `Status:`，取值仅限上述五种状态（由 `scripts/check.py` 机械校验）。

## 单一事实源（SSOT）防失步铁律

- 功能详细设计用于**开发前对齐方案与边界**，不抄写完整的共享契约 DDL/IDL 或逐行代码；字段与契约唯一真相归共享契约目录（若有），细节行为唯一真相归源码与自动化测试。
- 功能合入后将状态更新为 `Implemented (Historical)`，仅作历史设计背景保留。
- **明确指示团队成员与 AI Review：不要拿 `Implemented (Historical)` 历史详细设计与后续演进代码挑“未同步”毛病。**

## 与并行开发及审查的衔接

- 功能详细设计更新为 `Approved` 后即冻结只读；接下来统一进入 `docs/exec-plans/` 编写主执行计划（Phase 1 契约/基线冻结 + Phase 2 切片足迹或有序步骤，复杂子任务按需下钻子施工单），需要并行时按 `.agents/skills/parallel-dev/` 派发子 Agent 或 Worker 实现。
- 提交前可通过 `.agents/skills/pre-pr-audit/` 对照 `Approved` 详细设计中的 `WHEN/THEN` 验收标准核对测试覆盖。
