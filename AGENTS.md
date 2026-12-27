# AGENTS.md

这是给智能体使用的仓库启动路由卡。请保持短、稳、可执行。
长期有效的项目知识应放在 `docs/` 中，并从这里链接过去。

## 必须遵守

- 与用户交流默认使用中文；除非用户明确要求其他语言。
- 规范文档必须使用中文，包括 README、专题 Markdown、设计文档、执行计划、质量/可靠性/安全规则和 agent 指南。
- 代码、命令、文件名、API 字段、协议字段、包名、库名、日志摘录和必要英文术语可以保留英文。
- 多客户端兼容：本仓库同时服务 Claude Code、Codex、Cursor、Antigravity、Orca 等工具；GitHub 操作使用当前客户端支持的 GitHub 工具/插件或 CLI。本机缺少 `gh` 不得作为阻塞，也不得默认要求安装；仅在现有工具无法完成且用户明确同意时，才使用或安装 GitHub CLI。
- 单一事实源：共享契约与数据结构看项目的共享契约目录（若已由 `init-project` 落地），细节行为看项目源码与自动化测试；不为同一事实维护多份文档。
- 生成物不得手改；修改契约或生成输入后，运行项目约定的生成命令并检查差异（若项目无生成步骤则显式注明不适用）。
- 真实凭证、密钥、令牌不得提交或泄露；敏感配置通过环境变量或密钥管理注入。

## 启动路由

先判定任务形态，再读取最小必要文档。任务同时命中多行时，读取入口取并集：先读流程类约束（如 Git、工程工作流），再读涉及路径的局部 `AGENTS.md`，最后只按触发条件读取专题事实源。

| 任务形态 | 第一跳 | 目的 |
| --- | --- | --- |
| 只探索、解释或评审，不改文件 | 本文件 + 相关路径局部 `AGENTS.md` | 避免加载无关规范。 |
| 任何会修改文件的任务（无论是否立即提交、建分支或开 PR） | [docs/standards/project/git-workflow.md](docs/standards/project/git-workflow.md) + 相关路径局部 `AGENTS.md` | 先确认 `git status` 与当前分支/worktree；一律在独立分支和 worktree 中修改文件，严禁在主分支工作区直接改文件。 |
| 整体架构、技术选型、跨模块边界、公开契约/协议方向、权限/安全/兼容性模型或重大迁移（概要设计） | [docs/standards/project/agent-workflow.md](docs/standards/project/agent-workflow.md) 和 [docs/rfcs/README.md](docs/rfcs/README.md) | 按概要设计 RFC 规范落盘 `docs/rfcs/`，按需使用 `.agents/skills/design-rfc/`、`.agents/skills/parallel-dev/`。 |
| 单个具体功能的详细设计（不改变整体架构） | [docs/standards/project/agent-workflow.md](docs/standards/project/agent-workflow.md) 和 [docs/design-docs/README.md](docs/design-docs/README.md) | 按功能详细设计规范落盘 `docs/design-docs/`，对齐流程、边界与验收，按需使用 `.agents/skills/parallel-dev/`。 |
| 修改业务源码 | `{项目源码目录}/AGENTS.md`（由 `init-project` 填充） | 查看源码局部约束、构建与测试入口。 |
| 修改共享契约 | `{契约目录}/AGENTS.md`（由 `init-project` 填充） | 确认契约事实来源、生成产物禁忌和兼容性规则。 |
| 修改标准规范 | [docs/standards/AGENTS.md](docs/standards/AGENTS.md) | 查看标准规范放置边界和维护规则。 |
| PR 前自查 | `.agents/skills/pre-pr-audit/` | 检查范围、契约一致性、测试证据与注释漂移。 |
| 找不到专题事实源 | [docs/agent-index.md](docs/agent-index.md) | 作为备用专题目录下钻。 |

「修改业务源码」与「修改共享契约」两行的占位路径由 `init-project` 按项目实际目录替换或新增；无独立共享契约目录时，应显式说明并改为项目公共接口所在模块。

## 读取协议

- 根 `AGENTS.md` 只承担全局规则和一级入口路由职责，不承载 API 细节、模块实现细节或业务规则全文。
- 进入具体目录后，读取最近的模块级 `AGENTS.md`；跨多个目录时分别读取相关路径上的局部规则。
- 同类局部执行规则冲突时，越靠近当前修改文件的 `AGENTS.md` 优先；下层规则不得覆盖用户当前明确指令、根目录硬约束、`Approved` RFC、共享契约或安全规则。
- 只读取当前任务需要的最小必要文档；不要一次性加载整个仓库、所有 `AGENTS.md` 或无关大型文档。
- 路径级 `AGENTS.md` 中的专题链接默认是触发式下钻；只有任务涉及对应领域、修改对应事实源或局部规则无法回答时才继续读取。
- [docs/agent-index.md](docs/agent-index.md) 是备用专题目录；只有根入口和路径级 `AGENTS.md` 仍不能定位事实源时再读取。
- `README.md` 面向人类，只在需要了解导航、启动或本地入口时作为补充。

## 统一工程工作流

- 两层轻量设计（概要 vs 详细）：`docs/rfcs/` 承载**概要设计/整体架构**，`docs/design-docs/` 承载**单个功能的详细设计**；两者均采用 `Draft → Approved → Implemented (Historical)` 归档，合入后只作决策背景保留，长期事实源归项目的共享契约源（若有）、项目源码与自动化测试，不要拿历史 RFC 或历史详细设计与演进代码挑“未同步”毛病。
- 角色分轨：Lead 负责规划、设计对齐、契约冻结与集成验收；Worker 按划定的无重叠文件足迹隔离并行实现，只读指定 RFC/详设，禁止修改共享契约、`docs/rfcs/` 和 `docs/design-docs/`。
- 仓库内置零外部 CLI 依赖的项目级技能：`.agents/skills/init-project/`（新项目首次落地技术栈，可按需移除）、`.agents/skills/design-rfc/`（概要设计 RFC 追问与生成）、`.agents/skills/parallel-dev/`（契约冻结与 Lead-Worker 并行）、`.agents/skills/pre-pr-audit/`（PR 前自查）。
- Superpowers 按需取用 `brainstorming`、`test-driven-development`、`systematic-debugging`、`verification-before-completion`、`receiving-code-review`；不得覆盖本仓库规则，不新建 `docs/superpowers/specs/` 或 `docs/superpowers/plans/`。`brainstorming` 收敛后必须按粒度二选一落盘：**整体架构/概要设计进 `docs/rfcs/`，单功能详细设计进 `docs/design-docs/`**。
- RFC 或详细设计 `Approved` 后统一在 `docs/exec-plans/` 编写主执行计划（承载契约冻结 SHA、并行切片/文件足迹或有序步骤与合入清单，复杂子任务按需下钻子施工单）；独立多步骤重构计划同样放 `docs/exec-plans/`，同一任务只保留一个当前进度事实源。
- 不改变外部行为的小任务免写 RFC 或计划，但仍须在独立分支与 worktree 中执行：读相关规则、检查 `git status`、确认/创建独立分支与 worktree、小改、最小验证，并在最终回复说明 `RFC: N/A`。
- 完整分流表、角色职责、复利沉淀和交付检查见 [docs/standards/project/agent-workflow.md](docs/standards/project/agent-workflow.md)。

## Git 与 worktree

- 所有会修改文件的任务（无论改动大小、无论是否立即提交），先读 [docs/standards/project/git-workflow.md](docs/standards/project/git-workflow.md)。
- 开始前必须检查 `git status --short` 及当前分支/worktree，确认未提交改动归属。
- **一律通过独立分支与 git worktree 修改文件**（有 Orca 等编排器时优先编排器托管，否则建于 `.worktrees/<branch-slug>`）；除当前目录本身已是匹配本任务的独立非主分支 worktree 外，严禁在主分支工作区直接修改文件。
- 多 Agent 并行时每个 Worker 独占 worktree 和分支，不在工作区内跨分支切换；合入串行执行并 Rebase 重测。

## 工作规则

1. 优先做小而可验证的改动。
2. 当行为、架构或产品意图发生变化时，同步更新文档。
3. 对于跨多个步骤的工作，将计划保存在仓库中。
4. 涉及行为变化时，新增或更新测试。
5. 将重要假设明确写入相关文档。

## 仓库知识

仓库是事实来源。不要依赖聊天记录、外部笔记或个人记忆来承载长期决策。
如果未来的智能体需要知道某件事，请将它写入 Markdown、测试、模式、脚本或代码中。
