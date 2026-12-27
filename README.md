# ai-project-template

一个语言无关的 AI 协作项目起点模板：把经过验证的入口路由、轻量 Spec-First RFC、Lead-Worker 并行协作、执行计划、复利沉淀与机械护栏，抽离为不绑定任何语言、框架或编排工具的最小通用骨架。

模板定位与取舍见 [模板整体架构 RFC](docs/rfcs/2026-12-26-ai-project-template.md)。

## 适用方式

采用“极简通用骨架 + `init-project` 引导技能”：

- 模板自身只保留跨语言通用文档、规范与检查脚本，不预置源码骨架、包管理配置、构建脚本、容器编排文件或特定语言片段。
- 基于本模板创建新项目后，运行 `init-project` 技能，由 Agent 用 1–2 轮追问确认技术栈、源码与契约布局、测试/Lint/构建/生成命令，并补齐项目入口。
- 初始化完成后可按需移除 `init-project` 技能，避免长期留在业务仓库中。

## 目录导览

| 路径 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 智能体唯一的全局规则与启动路由卡 |
| [CLAUDE.md](CLAUDE.md) | Claude Code 极简转发入口 |
| [docs/agent-index.md](docs/agent-index.md) | 备用专题索引 |
| [docs/rfcs/README.md](docs/rfcs/README.md) | 概要设计 RFC 规范（整体架构）、状态流转与 SSOT 防失步铁律 |
| [docs/rfcs/TEMPLATE.md](docs/rfcs/TEMPLATE.md) | 1 页纸概要设计 RFC 模板 |
| [docs/design-docs/README.md](docs/design-docs/README.md) | 功能详细设计规范、与 RFC 边界及状态流转 |
| [docs/design-docs/TEMPLATE.md](docs/design-docs/TEMPLATE.md) | 功能详细设计模板 |
| [docs/standards/AGENTS.md](docs/standards/AGENTS.md) | 标准规范目录维护指南 |
| [docs/standards/project/_INDEX.md](docs/standards/project/_INDEX.md) | 项目级规范索引 |
| [docs/standards/project/agent-workflow.md](docs/standards/project/agent-workflow.md) | 通用 Agent 工程工作流 |
| [docs/standards/project/git-workflow.md](docs/standards/project/git-workflow.md) | Git 与 worktree 规范 |
| [docs/standards/project/engineering-principles.md](docs/standards/project/engineering-principles.md) | 跨语言工程红线（注释、安全、测试、错误处理、依赖） |
| [docs/exec-plans/PLANS.md](docs/exec-plans/PLANS.md) | 执行计划指南（主执行计划与子施工单） |
| [docs/verification/README.md](docs/verification/README.md) | 验证报告目录说明 |
| [docs/rfcs/2026-12-26-ai-project-template.md](docs/rfcs/2026-12-26-ai-project-template.md) | 本模板的整体架构 RFC 与方案取舍 |
| `scripts/check.py` | 语言无关机械护栏：入口、RFC、技能 frontmatter、Markdown 链接与来源残留 |
| `scripts/check_test.py` | 检查脚本的标准库单元测试 |
| `.agents/skills/` | 项目级技能目录：`init-project`、`design-rfc`、`parallel-dev`、`pre-pr-audit` |

## 基于模板创建新项目

1. 在 GitHub 选择 **Use this template**，或直接 `git clone` 本仓库作为新项目起点。
2. 在目标项目中让 Agent 执行 `init-project` 技能（例如对 Claude Code / Codex 等客户端说“运行 init-project 初始化本项目”）。
3. 按追问确认：项目名称与定位、技术栈与包管理器、核心源码与共享契约目录布局、本地测试/Lint/构建/代码生成命令、是否保留 `init-project`。
4. 技能会替换 `AGENTS.md`、`CLAUDE.md`、`README.md`、`docs/standards/project/agent-workflow.md`、`docs/rfcs/TEMPLATE.md` 中的占位项，按需为主源码/契约目录创建局部 `AGENTS.md`，并更新 CI 与机械检查。
5. 提交初始化结果前运行下方验证命令，确保全部通过。

## 开箱验证

本模板只依赖 Python 3.10+ 标准库：

```bash
python3 scripts/check.py
python3 -m unittest discover -s scripts -p '*_test.py' -v
```

- `scripts/check.py`：校验必选入口、受限资产、技能 frontmatter、RFC 规范、Markdown 相对链接与来源残留。
- `scripts/check_test.py`：覆盖正向与负向场景的单元测试。

不把本地通过等同于远程 CI 通过；无法运行的检查保留为未完成并说明。

## 核心约定

- 两层轻量设计：整体架构/概要设计走 `docs/rfcs/`，单个功能详细设计走 `docs/design-docs/`；合入后均标为 `Implemented (Historical)`，仅作决策背景。
- Lead-Worker 双轨：Lead 负责规划、冻结契约与集成验收，Worker 在无重叠文件足迹内并行实现。
- 单一事实源：历史 RFC 与历史详细设计不与演进中的代码挑“未同步”毛病；行为正确性以当前契约源、代码与自动化测试为准。
- 完整规则从 [AGENTS.md](AGENTS.md) 进入；备用目录见 [docs/agent-index.md](docs/agent-index.md)。
