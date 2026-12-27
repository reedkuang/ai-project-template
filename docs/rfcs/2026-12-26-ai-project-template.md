# RFC：语言无关的 AI 协作项目模板整体架构

Status: Implemented (Historical)
Date: 2026-12-26

## 背景

既有的 Go 微服务模板沉淀了一套经过演进验证的 AI Agent 协作体系（v2），核心包括：

- 极简路由入口（`AGENTS.md` + `CLAUDE.md`），避免一次性加载整个仓库；
- 轻量 Spec-First（`docs/rfcs/`）：评审前对齐决策与验收边界，合入后标为 `Implemented (Historical)`，从根因消除“历史文档与演进代码未同步”的评审噪音；
- Lead-Worker 双轨并行开发与 worktree 隔离纪律；
- 零外部 CLI 依赖的项目级技能（`.agents/skills/`），兼容 Claude Code、Codex、Cursor、Antigravity、Orca 等客户端；
- 机械护栏（`scripts/check.py`）与复利沉淀（Compound Loop）。

这套体系原本强耦合于特定语言、IDL、数据库、代码生成步骤、静态检查工具与本地多实例编排方式。为了让 Python、TypeScript、Rust、Go、Monorepo 乃至纯工具或文档项目都能复用，需要将其抽离为一个独立、语言无关的项目起点模板。

## 目标与非目标

目标：

1. 提供可直接作为 GitHub Template 或 `git clone` 起点的新仓库骨架，默认分支为 `main`。
2. 保留 v2 协作体系的核心机制：分层路由、轻量 RFC 与 SSOT 防失步、Lead-Worker 并行、独立执行计划、跨语言工程红线、复利沉淀与机械护栏。
3. 彻底剥离特定技术栈假设，保证模板零语言假设、零来源栈残留、零本机路径残留。
4. 提供 `init-project` 引导技能，让新项目通过 1–2 轮追问完成技术栈接入。
5. 仅用 Python 3.10+ 标准库实现 `scripts/check.py` 与 `scripts/check_test.py`，克隆后开箱可验证。

非目标：

- 不支持一键注入或升级已有老项目的补丁/同步框架。
- 不预置具体语言代码骨架、包管理配置、容器编排文件、构建脚本或多语言片段库。
- 不提供 CLI 字符串替换脚手架；初始化由 `init-project` 技能承接。
- 不绑定任何单一 AI 客户端、外部 CLI 或个人全局配置。

## 方案对比

| 方案 | 做法 | 优点 | 代价 | 结论 |
| --- | --- | --- | --- | --- |
| 方案 A：极简通用骨架 + `init-project` 引导技能 | 只保留跨语言通用目录与资产，不预建源码、契约或构建占位；用抽象概念描述 SSOT，由 `init-project` 按技术栈补齐目录、命令与局部 `AGENTS.md` | 开箱零冗余、对任意技术栈与 Monorepo 零摩擦、维护面最小 | 建新项目后需运行一次 `init-project` 或手动填入项目入口 | **选定** |
| 方案 B：方案 A + 内置多技术栈片段库 | 额外预置多语言规范与 CI 片段供选用 | 常见技术栈更标准化 | 需长期维护多套语言片段，容易过时并违背轻量定位 | 放弃 |
| 方案 C：保留固定 `Makefile` 门面与 `src/`、`contracts/` 占位目录 | 贴近传统后端模板的命令与目录习惯 | 切换成本较低 | 强假设 `make` 与固定布局，放到前端、Python 或 Monorepo 需大量删改 | 放弃 |

## 选定方案 A 的理由

- **零假设**：不预设语言、包管理器、构建工具、目录结构或本地编排方式，任何新项目都能直接起步。
- **单一维护面**：模板只维护流程、规范与机械护栏；语言相关规范在新项目落地时由 `init-project` 生成到局部 `AGENTS.md` 与 `docs/standards/<domain>/`。
- **开箱可验证**：模板自身通过 `python3 scripts/check.py` 与标准库单元测试保持文档、链接、RFC 与技能格式一致。
- **避免伪通用**：明确拒绝“为了看起来通用”而预埋未确认存在的路径或命令。

## 核心取舍

- **SSOT 抽象**：不写死契约目录；用“项目共享契约目录（若有）+ 项目源码与自动化测试”描述唯一真相，由 `init-project` 落地实际路径。
- **验证命令占位**：模板只自带文档护栏与护栏单测；单元测试、Lint、集成/端到端、构建与代码生成命令在 `agent-workflow.md` 中以占位表呈现，由 `init-project` 替换并同步 CI。
- **worktree 本地隔离**：保留“多 worktree 本地服务/数据库需隔离端口与实例”的通用纪律，不绑定特定容器编排工具或脚本命令。
- **执行计划与验证分离**：`docs/exec-plans/` 只保存执行计划，`docs/verification/` 只保存验证报告，空目录分别用 `.gitkeep` 与简短 `README.md` 说明，避免空壳文档膨胀。
- **严格边界**：不创建 `openspec/`、`docs/superpowers/specs/`、`docs/superpowers/plans/`；Superpowers 仅按需取用精选纪律。

## 后续演进

- 新项目初始化：通过 `.agents/skills/init-project/` 落地技术栈，并按需移除该技能。
- 本模板自身的设计原则、目录说明与验证方式见 [README.md](../../README.md)、[概要设计 RFC 规范](README.md) 与 [Agent 工程工作流](../standards/project/agent-workflow.md)。
