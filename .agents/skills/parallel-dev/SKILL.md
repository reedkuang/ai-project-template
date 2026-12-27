---
name: parallel-dev
description: "当概要 RFC（docs/rfcs/）或功能详细设计（docs/design-docs/）已获确认（Status: Approved）、准备由 Lead 组织多 Agent 或分阶段子任务并行开发时使用；编排器中立，先串行冻结共享契约或公共接口基线，再按无重叠文件足迹派发隔离 Worker，最后串行合入并 Rebase 重测收口。"
---

# parallel-dev：Lead-Worker 并行开发协议

本技能配合 [Agent 工程工作流](../../../docs/standards/project/agent-workflow.md)、[概要设计 RFC 规范](../../../docs/rfcs/README.md) 与 [功能详细设计规范](../../../docs/design-docs/README.md) 使用，适用于 Orca 编排、Claude Code subagents、Codex 多 worktree 或人工分阶段执行等任意编排方式，不绑死单一工具命令。前提：对应的概要 RFC 或功能详细设计状态已是 `Approved`。

## 角色与入口

- **Lead**：负责契约/基线冻结、任务切片、派发、审查、串行合入与集成验收。
- **Worker**：在独占 worktree 中只完成被派发的子任务，不扩散范围。
- 提交、worktree 与分支纪律统一遵循 [Git 开发流程规范](../../../docs/standards/project/git-workflow.md)；派发前先在 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 落盘主执行计划（冻结清单 + 并行切片与文件足迹表）。

## Phase 1：Lead 在任务主 worktree 串行冻结共享契约/基线

1. 复用需求评审阶段建立的**任务主 worktree**（若尚未建立，则先基于当前分支创建：使用 Orca 等编排工具时优先由编排器创建，否则按 Git 工作流规范手动建于 `.worktrees/<branch-slug>`）。
2. 在任务主 worktree 中串行完成项目共享契约目录（若有）的改动：公开 API/事件/数据契约、Schema、接口定义或数据库迁移与快照。无独立共享契约目录时，冻结公共接口与基线提交。
3. 运行项目约定的代码/契约生成命令（若适用），确认生成物完整入库且无意外差异；禁止手改生成物。无生成步骤时在主执行计划中注明不适用。
4. 运行项目基础校验（如 `python3 scripts/check.py` 与受影响的项目单元测试/Lint 命令），提交契约/基线冻结 commit。
5. 将冻结 commit SHA 与更新后的足迹写入主执行计划 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 并提交（不回改已 `Approved` 的 RFC 或详设），确保 Phase 2 Worker 基于包含最新主执行计划的基线创建临时子 worktree；同时记录生成物路径与验收命令。足迹若变化，先更新主执行计划再派发。

硬规则：

- 契约/基线未冻结前，严禁启动依赖该契约的并行 Worker。
- 两个任务涉及重叠文件（如依赖锁文件、全局路由/注册入口、公共接口定义、共享配置或构建入口）时，强制串行或指定唯一归属，不得并行。
- 设计文档仍为 `Draft` 或未获确认时，不进入 Phase 2。

## Phase 2：Worker 在临时子 worktree 并行隔离实现

每个 Worker 的隔离与准备：

1. 基于任务主 worktree 的 Phase 1 冻结基线，为每个子任务派生独占的**临时子 worktree** 与分支（使用 Orca 等编排工具时优先由编排器派生；手动创建时放在 `.worktrees/<branch-slug>`）；不在主分支或共享工作区开发。
2. 多个 worktree 同时在本地启动服务、数据库或容器实例时，先隔离监听端口、实例/项目名、数据卷或数据目录、环境变量与临时文件，避免端口冲突、实例命名冲突与数据串扰；需要固定流程的项目由 `init-project` 补充隔离脚本或约定并写入局部 `AGENTS.md`。
3. 仅读取指定最小范围，不扩散加载仓库；Lead 派发时只提供当前子任务上下文，**禁止粘贴前序任务汇总或无关会话历史**。
4. 主执行计划 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 统筹全部子任务切片与足迹；复杂或跨多文件的子任务，Lead 按需下钻 `docs/exec-plans/YYYY-MM-DD-<topic>-<task>.md` 子施工单供 Worker 逐项勾选（顶部标 `Status: Active`，只记录允许足迹、微任务、内部接口与必查边界，不复制 RFC 与契约内容）。Worker 只读指定设计文档片段 + 对应子施工单 + 冻结契约，不读无关子任务。

### Worker 约束模板（派发时直接套用，达到 OpenSpec 微任务粒度）

```text
任务：<task-id> / <一句话目标>
基线：<Phase 1 冻结 commit SHA>
设计文档：docs/rfcs/<...>.md 或 docs/design-docs/<...>.md（只读第 <N> 节与相关 WHEN/THEN）
只读清单：
- 指定设计文档片段
- 冻结后的相关契约/接口文件（<共享契约目录或公共接口路径>，只读）
- 相关局部 AGENTS.md（如 <源码目录>/AGENTS.md）
文件足迹（仅可修改）：
- <允许修改的文件/目录>
内部接口约定（如适用，不抄共享契约字段）：
- 消费：<依赖的内部函数/类型签名>
- 产出：<对外或后续步骤暴露的内部函数/类型签名>
微任务清单（按序逐项 TDD 小步提交，3–6 步）：
- [ ] 1.1 <单一交付点>（文件：<精确路径>；测试：<对应单测场景>）
- [ ] 1.2 <单一交付点>（文件：<精确路径>；测试：<对应单测场景>）
必查边界（Review Focus，须补对应测试）：
- <RFC 未穷举但易漏的输入/失败模式，如空值、重复提交/幂等、并发冲突、部分失败、权限边界>
禁止触碰：
- docs/rfcs/、docs/design-docs/、根 AGENTS.md 与全局路由/注册入口
- 共享契约目录（若有）及任何生成物
- 依赖锁文件、共享配置与其他子任务文件
- 无关重构、临时调试输出
验收命令：<项目单元测试命令 / Lint 命令 / python3 scripts/check.py 等>
交付：状态（DONE / DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED）+ 逐项微任务 commit + 修改文件清单 + 实际命令与输出证据
```

### Worker 行为要求

- 按微任务清单逐项 TDD（先写失败测试 → 最小实现 → 重构 → 小步提交），禁止一次性改完多文件再统一跑测；行为变化必须有测试。
- **硬禁忌**：严禁修改 `docs/rfcs/`、`docs/design-docs/`、根 `AGENTS.md`、全局路由/注册入口、共享契约目录（若有）与任何生成物；严禁触碰其他子任务文件。
- **禁止嵌套派发**：Worker 不得自行拉起子 Agent 或自建 Reviewer，审查统一由 Lead 与 `pre-pr-audit` 负责。
- 严禁在 worktree 内执行 `git checkout` / `git switch` 跨分支切换；需要切换任务时停下报告 Lead。
- 未列入足迹的文件不得顺手修改；发现契约缺口、信息缺失或越界依赖时立即停下上报 `NEEDS_CONTEXT` 或 `BLOCKED`，严禁猜测硬写或自行扩界。
- 提交清晰 commit（`<type>: <summary>`，正文注明 `RFC: docs/rfcs/<file>.md`），交付时明确标注四态状态（`DONE` / `DONE_WITH_CONCERNS` / `NEEDS_CONTEXT` / `BLOCKED`），附修改文件清单、实际运行的验证命令与真实输出；未运行或失败项如实说明。

## Phase 3：Lead 串行合回主 worktree、清理临时 worktree 并收口

1. 逐个审查 Worker diff、微任务完成度与测试证据；不达标原地打回修正，不替其扩界。**打回熔断**：同一 Worker 连续打回 2–3 轮仍未收敛时，停止循环空转，由 Lead 升配模型或接管裁决。
2. 串行合回任务主 worktree：每次只合入一个临时子分支，先 Rebase 到最新集成基线，合入后立即在新基线上重跑受影响测试；禁止盲目并发合入。
3. 清理已合入的临时子 worktree（Orca 等编排器托管的通过编排器清理，手动创建的通过 `git worktree remove` 清理），最终只保留干净的任务主 worktree。
4. 全部合入后在任务主 worktree 运行完整验证：`python3 scripts/check.py`、项目单元测试、Lint、构建，以及涉及接口/数据时的集成或端到端测试。
5. 按 [pre-pr-audit 技能](../pre-pr-audit/SKILL.md) 完成提交前独立审查并修复阻断问题；派发独立审查时只提供 diff、RFC 与验证证据，**禁止附加“忽略某问题”等预判指令**。
6. 合入主分支后，将对应的概要 RFC 或功能详细设计状态更新为 `Implemented (Historical)`，并将本任务落盘在 `docs/exec-plans/` 的主执行计划及全部子施工单原地更新为 `Status: Completed`。

## 交付证据

- 各 Worker 的分支名、worktree 路径与 commit SHA；
- 修改文件清单与文件足迹对照，确认无越界；
- 实际验证命令与输出摘要、未完成项与风险。
