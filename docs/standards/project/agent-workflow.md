# Agent 工程工作流：轻量 Spec-First 与 Lead-Worker 并行

本文档定义本仓库工程任务的精简执行规范：单一事实源、规则优先级、任务分流、Lead 与 Worker 双轨职责、内置技能、精选执行纪律、复利沉淀与交付前检查。概要设计与详细设计格式与状态流转分别见 [概要设计 RFC 规范](../../rfcs/README.md) 与 [功能详细设计规范](../../design-docs/README.md)。

## 核心原则与单一事实源（SSOT）

| 载体 | 职责 | 边界 |
| --- | --- | --- |
| `docs/rfcs/` | **概要设计 / 整体架构**：对齐系统级架构、模块边界、核心技术选型、公开契约方向与验收红线；`Approved` 后冻结只读，合入后标为 `Implemented (Historical)` | 禁止抄写完整字段清单、表结构 SQL 或函数级实现步骤；不承载并行开发切片或冻结 Commit 回填；历史 RFC 不作为“未同步”依据 |
| `docs/design-docs/` | **功能详细设计**：对齐单个具体功能的业务/交互流程、内部模块设计、边界条件与 `WHEN/THEN` 验收标准；`Approved` 后冻结只读，合入后标为 `Implemented (Historical)` | 禁止抄写完整共享契约 DDL/IDL；不承载并行开发切片或冻结 Commit 回填；历史详细设计不作为“未同步”依据，不承载整体架构决策 |
| 项目共享契约目录（若有） | 公开接口、Schema、事件契约、数据模型与迁移的唯一真相；具体路径由 `init-project` 落地 | 不承载业务行为叙述 |
| 项目源码与自动化测试 | 细节行为、错误语义与回归保障的唯一真相 | 不反向替代长期工程规范 |
| `docs/standards/` | 长期工程规范（“应该怎么做”） | 不放概要/详细设计、临时计划或源契约 |
| `docs/exec-plans/` | 设计确认后的主执行计划（契约冻结 SHA、并行切片/文件足迹或串行步骤、派发与合入验收）、复杂子任务施工单，以及独立多步骤重构/修复计划（扁平目录，顶部标注 `Status: Active` / `Completed` / `Superseded`） | 同一任务/子任务只保留一份当前计划；不复制 RFC、详设或契约字段，不承载长期需求 |
| `docs/verification/` | 复杂变更或高风险任务的验证报告 | 不作为任务进度清单 |

核心原则：

- **开工前分层对齐**：整体架构与跨模块方向用 `docs/rfcs/`（概要设计），单个具体功能用 `docs/design-docs/`（详细设计），不把所有设计一股脑倒进同一目录。
- **合入后归档防失步**：RFC 与功能详细设计合入后均更新为 `Implemented (Historical)`；行为是否正确以当前共享契约源（若有）、项目源码与自动化测试为准。**不要拿历史 RFC 或历史详细设计与后续演进代码挑“未同步”毛病。**
- **单一事实源**：同一事实只在一处维护；跨文档只引用，不复制。

## 规则优先级

当规则冲突时，按以下顺序执行：

1. 用户当前任务中的明确指令
2. 根目录 [AGENTS.md](../../../AGENTS.md)
3. 当前 `Approved` 概要 RFC / 功能详细设计与项目共享契约（若有）
4. 本文档、[Git 工作流](git-workflow.md)、[通用工程红线](engineering-principles.md)及其他项目级标准
5. 现有实现

历史 RFC、历史详细设计、`Superseded`/`Rejected` 文档和过期注释不参与冲突裁决；发现实现与 `Approved` 设计文档或契约冲突时，先说明不确定点并修正，不直接以旧代码为准。

## 任务分流

| 任务形态 | 入口 | 产物与说明 |
| --- | --- | --- |
| 整体架构、技术选型、跨模块边界、公开契约/协议方向、权限/安全/兼容性模型或重大迁移（概要设计） | `.agents/skills/design-rfc/` + `.agents/skills/parallel-dev/` | 概要 RFC `docs/rfcs/YYYY-MM-DD-<short-topic>.md`（无论单人还是团队协作均走此入口）；Lead 主导，Phase 1 契约/基线冻结后并行实现 |
| 单个具体功能的详细设计（不改变整体架构） | [功能详细设计规范](../../design-docs/README.md) + `.agents/skills/parallel-dev/`（如需并行） | 功能详细设计 `docs/design-docs/YYYY-MM-DD-<short-topic>.md`；对齐流程、边界与 `WHEN/THEN` 验收，合入后标为 `Implemented (Historical)` |
| 独立多步骤重构或复杂修复（不改变外部行为） | 轻量计划 | `docs/exec-plans/YYYY-MM-DD-<topic>.md`，完成后原地将状态更新为 `Status: Completed` |
| 不改变外部行为的小任务（文档、拼写、注释、格式、局部内部整理） | 轻量直做（独立分支/worktree） | 不写 RFC、详设或计划，但仍须在独立分支与 worktree 中执行，最终说明 `RFC: N/A` |
| Bugfix | `systematic-debugging` | 复现 → 根因 → 回归测试 → 最小修复；若改变架构/契约转 `docs/rfcs/`，若改变单功能预期行为补 `docs/design-docs/` |
| PR 前自查 | `.agents/skills/pre-pr-audit/` | 核对变更范围、契约一致性、测试证据、注释漂移与工作区清洁度 |
| 收到 PR 评审意见 | `receiving-code-review` | 先核对代码事实再改，拒绝盲目顺从，有疑先澄清再逐条修复验证 |

方向尚不稳定时可用 Superpowers `brainstorming` 发散与取舍，收敛后跳过插件默认的 `docs/superpowers/specs/` 与 `writing-plans` 跳转；**必须按粒度二选一落盘**：整体架构/概要设计落 `docs/rfcs/`，单个功能详细设计落 `docs/design-docs/`（不涉及行为变化的多步骤计划落 `docs/exec-plans/`，长期规范落 `docs/standards/`），不得创建 `docs/superpowers/specs/*`。

## Lead 与 Worker 双轨职责

### Lead

- 基于当前分支先创建**任务主 worktree**（有 Orca 等编排工具时优先由编排器创建），在其中通过追问澄清问题、目标与非目标：涉及整体架构/跨模块时按 `design-rfc` 产出概要 RFC（`docs/rfcs/`），单个具体功能按 [功能详细设计模板](../../design-docs/TEMPLATE.md) 产出功能详细设计（`docs/design-docs/`）并确认。
- 确认通过（`Status: Approved`）后，先在 `docs/exec-plans/YYYY-MM-DD-<topic>.md` 创建主执行计划，在任务主 worktree 执行 **Phase 1（串行）**：修改项目共享契约与接口定义（若有），运行项目约定的生成命令并核对生成物差异以冻结契约；无独立共享契约时冻结公共接口与基线提交；将冻结 Commit SHA 与验收命令记录在主执行计划中（不再回改已 `Approved` 的 RFC 或详设）。
- **Phase 2**：按主执行计划中的无重叠文件足迹，为复杂子任务按需下钻 `docs/exec-plans/YYYY-MM-DD-<topic>-<task>.md` 子施工单，再按 `parallel-dev` 基于主 worktree 派生**临时子 worktree** 派发子 Agent 或隔离 Worker 并行实现（单人串行则按主执行计划有序步骤推进）；派发单须细化到 OpenSpec 粒度的微任务清单与必查边界，且禁止粘贴无关历史上下文；共享契约、`docs/rfcs/`、`docs/design-docs/`、全局路由与生成物不交给 Worker。
- **Phase 3（串行）**：逐个审查并合回任务主 worktree 且 Rebase 重测（同一 Worker 打回超过 2–3 轮未收敛时熔断，升配模型或由 Lead 接管），合入验收后立即清理已合入的临时子 worktree，完成集成验收和无预判的 `pre-pr-audit` 独立审查；合入目标分支后将对应的 RFC 或功能详细设计状态更新为 `Implemented (Historical)`，并将主执行计划与全部子施工单状态更新为 `Status: Completed`。

### Worker

- 仅读取指定 RFC/详细设计片段、已冻结契约和相关局部 `AGENTS.md`，不扩散读取与改动范围。
- 严格限于子任务允许的文件足迹；不修改 `docs/rfcs/`、`docs/design-docs/`、根 `AGENTS.md`、全局路由、共享契约与生成物，也不触碰其他子任务文件；**禁止自行嵌套派发子 Agent 或自建 Reviewer**。
- 按微任务清单逐项 TDD 编写代码与测试并小步提交，禁止一次改完多文件再统一跑测。
- 交付时显式标明四态状态（`DONE` / `DONE_WITH_CONCERNS` / `NEEDS_CONTEXT` / `BLOCKED`），给出修改文件清单、实际运行的验证命令与输出、未完成项与风险；缺上下文或遇契约缺口立即停下上报，严禁猜测硬写。

单人开发按 Lead 流程执行，不省略 RFC 状态更新、契约冻结与验证证据。并行子任务的派发、隔离与合入细则见 `.agents/skills/parallel-dev/`。

## 内置项目级技能

以下技能随仓库 `.agents/skills/` 提供，零外部 CLI 依赖，兼容 Claude Code、Codex、Cursor、Antigravity、Orca 等客户端：

| 技能 | 职责 |
| --- | --- |
| `.agents/skills/init-project/` | 新项目首次落地技术栈：追问确认源码与契约布局、验证命令、CI 与局部 `AGENTS.md`；可按需移除 |
| `.agents/skills/design-rfc/` | 引导 Lead 追问架构边界与非目标，生成符合 [RFC 模板](../../rfcs/TEMPLATE.md) 的概要设计 RFC，防止抄写字段清单与实现步骤 |
| `.agents/skills/parallel-dev/` | 指导 Lead 基于 `Approved` RFC 或功能详细设计完成 Phase 1 契约/基线冻结与 Phase 2 无重叠文件足迹切分，约束 Worker 读取范围、修改边界与交付证据 |
| `.agents/skills/pre-pr-audit/` | PR 前检查变更范围、契约与生成物一致性、测试证据、过时注释、历史 RFC/详设误判与工作区清洁度 |

## Superpowers 精选纪律

仅按需取用以下 5 项，不强制串联，且不得覆盖本仓库规则、`Approved` RFC、共享契约或安全规则：

- `brainstorming`：方向发散与方案取舍，不产出正式规格；收敛后跳过插件默认的 `docs/superpowers/specs/` 与 `writing-plans` 跳转，按粒度落盘：**整体架构/概要设计转 `design-rfc`（`docs/rfcs/`），单功能详细设计落 `docs/design-docs/`**，纯内部多步骤计划落 `docs/exec-plans/`。
- `test-driven-development`：行为变化默认先写失败测试，确认失败原因符合预期，再写最小实现并重构。
- `systematic-debugging`：bugfix 先复现、定位根因、补回归测试，再最小修复；禁止猜测式修复、只处理表面症状、削弱测试或混入无关重构。
- `verification-before-completion`：交付前运行受影响检查并读取实际输出，不凭记忆声称通过。
- `receiving-code-review`：收到同事或独立 Reviewer 的评审意见时，先核对代码事实与上下文，拒绝盲目顺从；有歧义先澄清，确认合理后逐条小步修复并单独验证。

禁止创建或保留 `docs/superpowers/specs/` 与 `docs/superpowers/plans/`（由 `scripts/check.py` 机械拦截）。重构须声明“不改变外部行为”，保持测试通过并小步提交；行为变化先走 RFC。

## 复利沉淀（Compound Loop）

每次 Review 或踩坑发现共性问题时，不堆砌新的功能文档，优先按以下顺序沉淀：

1. **能机械判断**：加入 `scripts/check.py` 或相关检查脚本与自动化测试。
2. **需要人工/Agent 判断**：在相关规范中增加 1 条极短规则，并删除被取代的旧条目。
3. **一次性上下文**：留在 RFC、执行计划或交付说明中，不升格为长期规则。

每次沉淀后确认同一问题只在一处定义，且索引与导航链接仍然有效。

## 典型执行路径

### 概要设计（架构级）或功能详细设计的并行变更

```text
brainstorming（方向不清时）
→ 整体架构/跨模块：design-rfc 产出 Draft RFC（docs/rfcs/）→ Approved（冻结）
→ 单功能详细设计：按模板产出 Draft 详设（docs/design-docs/）→ Approved（冻结）
→ 主执行计划：落盘 docs/exec-plans/YYYY-MM-DD-<topic>.md（Phase 1 冻结清单 + Phase 2 切片足迹/有序步骤 + 按需子施工单）
→ Lead Phase 1：冻结共享契约/基线，将 Commit SHA 回填至主执行计划
→ Lead Phase 2：按 parallel-dev 派发子 Agent / Worker（独立 worktree、无重叠足迹；单人串行则按序推进）
→ Phase 3：串行合入 + Rebase 重测 + pre-pr-audit → 设计文档标 Implemented (Historical)，执行计划标 Completed
```

### 独立多步骤任务

```text
判断无需 RFC → 在 docs/exec-plans/YYYY-MM-DD-<topic>.md 记录计划与验收标准（Status: Active）
→ 小步实现并验证 → 完成后原地更新为 Status: Completed 保留决策背景
```

### 轻量小任务

```text
读规则 → 检查 git status 并确认/创建独立分支与 worktree → 最小改动 → 最小验证 → 交付说明 RFC: N/A
```

## 完成前检查

最终回复前必须确认：

- [ ] 已运行 `git status --short` 与 `git diff`，改动仅属于本任务，未覆盖他人未提交改动。
- [ ] 已说明设计文档适用性：`RFC: docs/rfcs/<file>.md` 或 `RFC: N/A`（若关联功能详细设计，一并注明 `Design: docs/design-docs/<file>.md`）。
- [ ] 行为变化有新增或更新的测试；受影响的 `<项目单元测试命令>`、`<项目 Lint 命令>` 或集成检查已运行并读取输出。
- [ ] 共享契约源与生成物一致；修改契约后已运行项目约定的生成命令且无意外漂移（无生成步骤则注明不适用）。
- [ ] 新增或修改代码无复述实现的废话注释；邻近受影响的过时注释已更新或删除，无注释掉的死代码。
- [ ] 未混入无关重构、调试输出或未经说明的新依赖。
- [ ] 相关文档、迁移或回滚说明已同步；不存在失效相对链接或废弃流程指引。
- [ ] 交付说明包含修改摘要、验证命令与结果、RFC 路径或 `N/A`、未完成事项与风险。

## 验证入口

模板自带基础检查；项目落地后由 `init-project` 替换下列占位项并同步 CI：

| 检查项 | 命令 | 说明 |
| --- | --- | --- |
| 文档与仓库护栏 | `python3 scripts/check.py` | 入口完整性、RFC、技能 frontmatter、相对链接与来源残留 |
| 护栏单元测试 | `python3 -m unittest discover -s scripts -p '*_test.py' -v` | 检查脚本自身的正向/负向回归 |
| 单元测试 | `<项目单元测试命令>` | 无外部服务依赖的快速测试 |
| Lint / 静态检查 | `<项目 Lint 或静态检查命令>` | 格式、类型与静态规则 |
| 集成 / 端到端测试 | `<项目集成测试命令>` | 依赖隔离环境的端到端验证 |
| 构建 | `<项目构建命令>` | 产物可编译/可打包 |
| 代码生成 | `<项目代码生成命令>`（若适用） | 契约变更后确认生成物无意外漂移；无生成步骤注明不适用 |

不把本地通过等同于远程 CI 通过；无法运行的检查保留为未完成并说明。
