# 执行计划

本目录是所有**施工编排与进度追踪**的唯一事实源：既承接概要 RFC 或功能详细设计 `Approved` 之后的**主执行计划**（契约/基线冻结、并行切片或有序步骤、文件足迹、Agent/Worker 派发与合入验收），也承接无需设计文档的独立多步骤重构/修复计划，以及复杂并行子任务的**子施工单**。

设计与施工分离铁律：
- `docs/rfcs/` 与 `docs/design-docs/` 只承载设计决策与 `WHEN/THEN` 验收，`Approved` 后冻结只读，**不承载并行开发切片或冻结 Commit 回填**；
- 一切「怎么拆任务、谁改哪些文件、冻结在哪个 Commit、派发给哪个子 Agent/Worker、执行进度」统一落在本目录。

## 计划类型与命名（扁平目录）

- **主执行计划**：`docs/exec-plans/YYYY-MM-DD-<topic>.md`
  - 适用：① RFC 或功能详细设计 `Approved` 后的实施总控计划（单人串行可仅写轻量有序步骤与验收命令）；② 不改变外部行为的独立多步骤重构或复杂修复。
  - 承载：关联设计文档链接、Phase 1 契约/基线冻结清单与冻结 Commit SHA、Phase 2 并行切片/无重叠文件足迹表（含建议派发的子 Agent / Worker 角色，单人串行时为有序步骤清单）、Phase 3 串行合入与集成验收清单。
- **子任务施工单（按需下钻）**：`docs/exec-plans/YYYY-MM-DD-<topic>-<task>.md`
  - 适用：主执行计划中跨多文件、或派发给低成本 Worker 需细化防偏移的单个并行子任务。
  - 承载：只写该子任务的允许足迹、内部接口约定、OpenSpec 粒度微任务 checkbox 与必查边界（Review Focus），不复制 RFC、详设或共享契约字段，避免给 Worker 塞入其他子任务的无关上下文。
- **不改变外部行为的小任务**：轻量直做，无需执行计划。

## 状态流转与机械护栏

- 命名：`YYYY-MM-DD-<slug>.md`（`PLANS.md` 除外，同时覆盖主执行计划 `YYYY-MM-DD-<topic>.md` 与子施工单 `YYYY-MM-DD-<topic>-<task>.md`）。
- 顶部状态：正文（不含代码块）必须且只能包含一行合法 `Status:`，创建时标注 `Status: Active`，全部验收合入后原地更新为 `Status: Completed`（被替代时标为 `Status: Superseded`），不搬移文件以防链接失效（由 `scripts/check.py` 机械校验）。
- 执行中若发现需要改变架构或预期行为，转回 `docs/rfcs/` 或 `docs/design-docs/` 对齐后再更新本计划。

## 与其他文档目录的关系

- `docs/rfcs/`：概要设计 / 整体架构决策文档；`Approved` 后冻结只读，合入后标为 `Implemented (Historical)`。
- `docs/design-docs/`：单个具体功能的详细设计文档；`Approved` 后冻结只读，合入后标为 `Implemented (Historical)`。
- `docs/verification/`：复杂变更或高风险任务的验证报告，不作为任务进度清单；说明见 [验证报告目录说明](../verification/README.md)。
- 禁止创建或保留 `docs/superpowers/plans/` 等平行计划目录（由 `scripts/check.py` 机械拦截）。

## 主执行计划模板

- `Status: Active`
- 关联设计文档：`RFC: docs/rfcs/...` / `Design: docs/design-docs/...`（独立重构注明 `N/A`）
- **Phase 1：契约/基线冻结（Lead 串行）**：契约与接口清单、生成命令（若适用）、冻结 Commit SHA、基线验收命令
- **Phase 2：任务切片与派发（并行或串行）**：表格列明 `子任务 | 文件足迹 | 禁止触碰 | 子施工单（可选） | 建议执行者（本机/子 Agent/Worker） | 验收命令`（单人串行时改为有序步骤清单）
- **Phase 3：串行合入与收口验收**：逐任务合入 Rebase 重测、全量验证命令、`pre-pr-audit` 与文档状态归档清单
- 决策日志：实施期重要调整记录

## 子任务施工单模板（按需）

- `Status: Active`
- 关联主计划与设计文档只读章节链接（不复制内容）
- 允许修改的文件足迹与禁止触碰清单
- 内部接口约定（消费/产出的关键函数或类型签名，不抄共享契约字段）
- 带 checkbox 的微任务清单（3–6 步，每项锁死单一交付点、精确路径与测试点，按序 TDD 小步提交）
- 必查边界（Review Focus，3–5 条易漏输入/幂等/权限/并发失败模式）
- 验收命令与交付证据要求
