# Git 开发流程规范

本文档定义 Agent 和个人开发者在本仓库内执行文件修改与提交任务时的 git 工作方式。团队发布分支、保护分支、review 人数、merge queue 和 CI 门禁不在本文档范围内。

## 核心原则

- **所有会修改文件的任务（无论改动大小、无论是否立即提交）一律使用独立分支与 git worktree**，严禁在主分支工作区（如 `main` / `master`）直接修改文件。
- 分支名使用 `<type>/<short-topic>`，类型使用 `feat`、`fix`、`docs`、`refactor`、`test`、`chore` 等常见前缀。
- 不覆盖用户未提交改动，不 stage 无关文件，不在未读取验证输出前声称测试通过。
- 每个并行 Worker 独占独立 worktree 和分支，不共享工作区。

## 1. 开始前检查

运行 `git status --short` 与 `git branch --show-current`，识别当前工作区是否存在未提交改动以及所处分支。若主工作区存在用户改动，不覆盖或混入无关改动。

确认当前目录是否已经是匹配本任务的独立非主分支 worktree；若当前处于主分支工作区（如 `main` / `master`），一律先创建独立分支与 worktree 再开始修改文件；无法确认时先停下来向用户说明。若当前目录已是本任务目标 worktree，也要确认分支、状态和改动归属清楚后再继续。

## 2. worktree 规则

按任务阶段区分**任务主 worktree** 与**临时子 worktree**：

- **任务主 worktree（先创建，再改文件）**：任何修改文件的任务（含写 RFC、写执行计划、代码实现或文档微调）开始前，先基于当前基线创建面向本任务的唯一主 worktree 与独立分支，用于编写文档、Phase 1 契约/基线冻结以及最终合入交付，**严禁在主分支工作区直接改文件**。
  - **优先编排器托管**：创建或清理 worktree 前，先判断当前是否处于 Orca 等编排器环境；若是，**必须**通过编排器对应的工具或技能创建与清理托管 worktree，遵循编排器隔离目录即可，不得直接回退到手动 `git worktree add .worktrees/`，也不必强行迁入 `.worktrees/`。
  - **手动创建兜底**：仅在确认无编排器或编排器不可用时，才手动建于 `<repo>/.worktrees/<branch-slug>`，目录名由分支名将 `/` 替换为 `-` 得到（例如 `feat/user-auth` 对应 `.worktrees/feat-user-auth`）。创建前必须运行 `git check-ignore .worktrees/`，确认 `.worktrees/` 已被 `.gitignore` 忽略。
- **临时子 worktree（并行时再派生，合回后清理）**：仅在 Phase 2 需要多 Agent 并行拆分实现时，基于任务主 worktree 的最新基线派生临时子 worktree；串行合回任务主 worktree 并验证通过后，立即清理已合入的临时子 worktree。
- 若当前目录已经是匹配任务的 worktree，且分支、状态和改动归属清楚，可以继续使用当前 worktree。

## 3. 分支命名

分支格式为 `<type>/<short-topic>`。常见类型包括 `feat`、`fix`、`docs`、`refactor`、`test`、`chore`。分支类型必须匹配主要变更意图，一个分支只承载一个清晰任务。

## 4. 多 Agent 并行纪律

- 每个并行 Worker 独占基于任务主 worktree 派生的**临时子 worktree** 和分支；文件足迹与禁止触碰范围由 Lead 在 `docs/exec-plans/` 主执行计划（及按需子施工单）中明确划定。
- **严禁在工作区内执行 `git checkout` / `git switch` 跨分支切换**；切换任务请使用对应 worktree，避免污染其他并行工作。
- 合入采用**串行合入 + Rebase 重测**：每次只将一个临时子分支合回任务主 worktree，合入后在新基线上重跑受影响检查；禁止盲目并发合入。
- 临时子分支合回任务主 worktree 并验收通过后，**立即清理该临时子 worktree**（Orca 托管的通过 Orca 清理，手动创建的通过 `git worktree remove` 清理），最后只保留干净的任务主 worktree 用于 PR 与合入目标分支。
- 多个 worktree 同时在本地启动服务、数据库或容器实例时，必须隔离监听端口、实例/项目名、数据卷或数据目录、环境变量与临时文件，避免端口冲突、数据串扰与实例命名冲突；需要固定流程的项目由 `init-project` 补充隔离脚本或约定，并写入相关局部 `AGENTS.md`。

## 5. 开发中规则

小步修改，避免混入无关文件。发现用户并行改动时，相关改动需要读懂后协作处理，不相关改动保持原样。不得使用 `git reset --hard`、`git checkout -- <file>` 等破坏性操作清理用户改动，除非用户明确要求。

## 6. 提交前检查

提交前运行 `git diff`、`git diff --cached` 和 `git status --short`，同时检查未暂存与已暂存 diff，确认范围只属于当前任务。只 stage 本任务文件。运行相关测试、lint、文档检查或人工验证，并读取输出。

## 7. 提交规范

提交信息使用 `<type>: <summary>`。涉及概要 RFC 时，在提交正文注明 `RFC: docs/rfcs/<file>.md`；不涉及时注明 `RFC: N/A`（若对应单功能详细设计，可一并注明 `Design: docs/design-docs/<file>.md`）。提交粒度应小而完整，避免把无关行为、重构和文档更新混在一个提交。

```text
<type>: <short summary>

RFC: docs/rfcs/YYYY-MM-DD-<short-topic>.md   # 或 RFC: N/A
Design: docs/design-docs/YYYY-MM-DD-<short-topic>.md   # 如有单功能详细设计
```

## 8. PR 与最终回复

最终回复或 PR 描述必须包含修改摘要、验证命令与结果、`RFC: docs/rfcs/<file>.md` 或 `RFC: N/A`、未完成事项和风险。需要回滚说明时，指出可回滚的提交或分支。

## Checklist

### 开始任务

- [ ] 已读取根 `AGENTS.md` 和相关目录规则。
- [ ] 已运行 `git status --short` 与 `git branch --show-current`。
- [ ] 已确认处于匹配本任务的独立非主分支 worktree（严禁在主分支工作区直接改文件）。
- [ ] 创建 worktree 前已确认是否处于 Orca 等编排器环境：编排器环境走托管 worktree，仅非编排器环境才手动使用 `.worktrees/<branch-slug>` 并通过 `git check-ignore .worktrees/` 确认忽略。
- [ ] 分支名符合 `<type>/<short-topic>`；并行任务使用独立 worktree 和分支。

### 提交前

- [ ] `git diff` 和 `git diff --cached` 只包含本任务变更。
- [ ] `git status --short` 中没有混入无关文件。
- [ ] 只 stage 本任务文件。
- [ ] 已运行相关验证并读取结果。
- [ ] 已确认 RFC 适用性：`RFC: docs/rfcs/<file>.md` 或 `RFC: N/A`。

### 最终回复或 PR

- [ ] 已说明修改摘要。
- [ ] 已说明验证命令和结果。
- [ ] 已说明 RFC 路径或 `RFC: N/A`。
- [ ] 已说明未完成事项和风险。
- [ ] 未覆盖用户未提交改动。
