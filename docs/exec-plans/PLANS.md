# 执行计划

本目录保存不属于轻量 RFC 的多步骤或跨模块任务的临时执行计划。先按 [Agent 工程工作流](../standards/project/agent-workflow.md) 判断是否需要 RFC；需要团队评审的新需求或契约变更走 [轻量 RFC 规范](../rfcs/README.md)，不在本目录另建平行规格。

## 计划入口

- 不改变外部行为的多步骤重构或复杂修复：需要计划时放入 `docs/exec-plans/active/`。
- 不改变外部行为的小任务：轻量直做，无需独立计划。
- 同一任务只保留一份当前执行计划和进度事实来源；设计与风险引用对应 RFC 或设计文档，不在多个文件中重复维护。

## 进行中的计划

将临时执行计划放在 `docs/exec-plans/active/YYYY-MM-DD-<topic>.md`，写明目标、范围边界、验收标准、可独立验收的 checkbox 任务、验证命令与决策日志。不要把已完成计划长期留在 `active/` 目录中。

## 已完成的计划

将已完成的计划移动到 `docs/exec-plans/completed/`，保留决策历史。任务过程中若发现需要团队评审的契约或行为变化，转回 RFC 流程，并在原计划注明后续入口，只保留一处当前进度。

## 与其他文档目录的关系

- `docs/rfcs/`：团队评审与验收对齐文档；合入后标为 `Implemented (Historical)`。
- `docs/design-docs/`：架构与流程长期决策背景。
- `docs/verification/`：复杂变更或高风险任务的验证报告，不作为任务进度清单；说明见 [验证报告目录说明](../verification/README.md)。
- 禁止创建或保留 `docs/superpowers/plans/` 等平行计划目录（由 `scripts/check.py` 机械拦截）。

## 计划模板

- 目标、背景与范围边界
- 验收标准
- 带 checkbox 的执行任务：交付结果、影响范围、依赖与完成条件
- 验证方式：必要命令、预期结果和实际验证记录
- 决策日志：重要假设与调整原因
