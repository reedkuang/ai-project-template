# 备用专题索引

先按根 [AGENTS.md](../AGENTS.md) 和局部入口读取，仍无法定位事实源时再使用本索引。

## 入口与导航

- [项目说明](../README.md)
- [根入口](../AGENTS.md)

## 规范与流程

- [标准规范维护指南](standards/AGENTS.md)
- [项目规范索引](standards/project/_INDEX.md)
- [Agent 工程工作流](standards/project/agent-workflow.md)
- [Git 工作流](standards/project/git-workflow.md)
- [通用工程红线](standards/project/engineering-principles.md)
- [概要设计 RFC 规范](rfcs/README.md)
- [概要设计 RFC 模板](rfcs/TEMPLATE.md)
- [功能详细设计规范](design-docs/README.md)
- [功能详细设计模板](design-docs/TEMPLATE.md)
- [独立执行计划指南](exec-plans/PLANS.md)
- [验证报告说明](verification/README.md)

## 背景与历史

- [模板整体架构 RFC](rfcs/2026-12-26-ai-project-template.md)

## 项目级技能

尚未初始化技术栈的项目由 `init-project` 技能补齐入口；日常协作技能位于 `.agents/skills/`：

- `.agents/skills/design-rfc/`：轻量 RFC 追问与生成
- `.agents/skills/parallel-dev/`：契约冻结与 Lead-Worker 并行
- `.agents/skills/pre-pr-audit/`：PR 前独立审查

## 项目落地后

运行 `init-project` 后，请在此补充项目实际的源码、契约、架构与部署入口。
