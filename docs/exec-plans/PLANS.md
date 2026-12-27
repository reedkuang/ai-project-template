# 执行计划

本目录保存临时执行计划：既承接不属于概要 RFC 或功能详细设计的多步骤/跨模块任务，也承接 Phase 2 中跨多文件或高复杂度的子任务施工单。先按 [Agent 工程工作流](../standards/project/agent-workflow.md) 判断文档归属：整体架构变更走 [概要设计 RFC 规范](../rfcs/README.md)，单功能详细设计走 [功能详细设计规范](../design-docs/README.md)，不在本目录另建平行规格或复制契约内容。

## 计划入口

- 不改变外部行为的多步骤重构或复杂修复：需要计划时放入 `docs/exec-plans/YYYY-MM-DD-<topic>.md`。
- RFC Phase 2 复杂子任务（跨多文件、或派发给低成本 Worker 需细化防偏移）：Phase 1 契约冻结后由 Lead 按需落盘至 `docs/exec-plans/YYYY-MM-DD-<topic>-<task>.md`，只写微任务清单、内部接口约定与必查边界，不复制 RFC 与契约字段。
- 不改变外部行为的小任务：轻量直做，无需独立计划。
- 同一任务或同一子任务只保留一份当前执行计划和进度事实来源；设计与风险引用对应 RFC 或设计文档，不在多个文件中重复维护。

## 命名与状态流转

本目录采用扁平结构，不拆分子目录：

- 命名：`docs/exec-plans/YYYY-MM-DD-<topic>.md`（RFC 子任务施工单命名为 `YYYY-MM-DD-<topic>-<task>.md`）。
- 顶部状态：创建时标注 `Status: Active`，完成后原地更新为 `Status: Completed`（被替代时标为 `Status: Superseded`），保留决策历史且避免搬移目录导致链接失效。
- 任务过程中若发现需要团队评审的契约或行为变化，转回 RFC 流程，并在原计划注明后续入口，只保留一处当前进度。

## 与其他文档目录的关系

- `docs/rfcs/`：概要设计 / 整体架构决策文档；合入后标为 `Implemented (Historical)`。
- `docs/design-docs/`：单个具体功能的详细设计文档；合入后标为 `Implemented (Historical)`。
- `docs/verification/`：复杂变更或高风险任务的验证报告，不作为任务进度清单；说明见 [验证报告目录说明](../verification/README.md)。
- 禁止创建或保留 `docs/superpowers/plans/` 等平行计划目录（由 `scripts/check.py` 机械拦截）。

## 计划模板

- `Status: Active`（完成后原地改为 `Status: Completed`）
- 目标、背景与范围边界（关联 RFC 时只写链接，不复制内容）
- 验收标准
- 内部接口约定（如适用）：本计划内/步骤间消费与产出的关键内部签名（不抄共享契约字段）
- 带 checkbox 的微任务清单（OpenSpec 粒度）：每项锁死单一交付点、精确文件落点、依赖与对应测试/验证点，按序小步 TDD 提交
- 必查边界（Review Focus）：3–5 条易漏输入或失败模式（空值、幂等、并发冲突、部分失败、权限边界等），每条落到对应微任务的测试用例
- 验证方式：必要命令、预期结果和实际验证记录
- 决策日志：重要假设与调整原因
