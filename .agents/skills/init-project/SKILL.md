---
name: init-project
description: "当基于 ai-project-template 新建项目、首次落地具体技术栈、目录布局与验证入口时使用；通过 1–2 轮简短追问确认项目定位、源码与共享契约布局及测试/Lint/构建/生成命令，替换模板占位项并生成局部 AGENTS.md、CI 与验证入口。"
---

# init-project：新项目技术栈落地引导

本技能用于把语言无关的模板骨架落地为具体项目的协作入口与验证体系。开始前先读 [AGENTS.md](../../../AGENTS.md) 与 [Agent 工程工作流](../../../docs/standards/project/agent-workflow.md)，并确认当前工作区已按 [Git 开发流程规范](../../../docs/standards/project/git-workflow.md) 处于任务 worktree 中。

## 适用时机

- 基于 `ai-project-template` 创建新项目后，首次接入具体技术栈、目录布局与验证命令；
- 模板中的占位项（`{项目源码目录}`、`<项目单元测试命令>` 等）尚未替换；
- 需要为源码/契约目录补充局部 `AGENTS.md` 并接入根入口启动路由表。

## 核心流程

### 1. 1–2 轮简短追问确认

只问会改变落地产物的问题，用户已明确的内容不重复确认；每轮聚焦 2–4 个问题，尽量一轮问完：

1. **项目名称与一句话定位**：项目叫什么、解决什么问题、面向谁？
2. **技术栈与包管理器**：语言、框架、包管理器与运行时版本（如 Python + `uv`、TypeScript + `pnpm`、Rust + `cargo`）。
3. **源码与共享契约目录布局**：主要源码目录、测试目录、共享契约/接口定义目录（如 API/IDL、Schema、事件、数据库迁移）；若项目无独立契约目录，请用户确认并显式注明“无独立契约目录”，改用公共接口所在模块作为事实源。
4. **本地验证入口**：单元测试、Lint/静态检查、构建、集成/端到端测试与代码/契约生成命令（若适用；无生成步骤则显式注明不适用）。
5. **初始化完成后是否移除 `init-project` 技能**：保留或删除 `.agents/skills/init-project/`。

用户无法回答或暂未确定时，把合理假设写入对应文档并标注为待确认项，不自行编造未确认存在的路径或命令。

### 2. 按清单替换模板占位项

按追问结论逐项更新，确保同一事实只在一处定义，跨文档只引用不复制：

| 文件 | 需要替换或补充的内容 |
| --- | --- |
| `AGENTS.md` | 项目名称/定位、源码目录与共享契约目录的启动路由占位行（无契约目录时显式说明并指向公共接口模块）、生成命令适用性 |
| `CLAUDE.md` | 核心红线中的生成命令与契约目录表述，与 `AGENTS.md` 保持一致 |
| `README.md` | 项目名称、定位、技术栈、目录导览、本地验证命令与 `init-project` 是否保留 |
| `docs/standards/project/agent-workflow.md` | 验证入口占位表（单元测试、Lint、集成/端到端、构建、代码生成）与生成步骤说明 |
| `docs/rfcs/TEMPLATE.md` | 契约与架构影响索引、Phase 1 冻结清单中的契约目录、迁移路径与生成命令占位 |
| `.github/PULL_REQUEST_TEMPLATE.md` | 验证证据占位与项目自检项（若该文件已存在，按需替换；模板仓库后续任务会补齐） |

约束：

- 严格使用已确认存在的目录与命令，禁止在通用文档中留下未确认的路径或语言专属假设。
- 生成物不得手改；若项目有代码/契约生成步骤，明确“修改契约或生成输入后运行生成命令并检查差异”。
- 不创建 `docs/superpowers/specs/`、`docs/superpowers/plans/` 或 `openspec/`。

### 3. 局部 `AGENTS.md` 与护栏扩展

- 为主要源码目录、共享契约目录（若有）、测试或部署目录按需创建局部 `AGENTS.md`：只写局部约束、事实来源、生成物禁忌、验证命令与禁忌操作，不复制根 `AGENTS.md` 全文。
- 在根 `AGENTS.md` 启动路由表中接入这些局部入口，确保每行指向真实存在的路径。
- 按需更新 `.github/workflows/ci.yml`（若该文件已存在）：在基础护栏步骤后追加项目实际的测试、Lint、构建与生成物漂移检查；模板仓库后续任务会补齐该文件。
- 按需扩展 `scripts/check.py`：将新增必选入口加入 `REQUIRED`，或在 `collect_failures` 末尾的扩展检查点追加技术栈边界、生成物一致性或目录约束检查，并为新增检查补充 `scripts/check_test.py` 用例。

### 4. 按选择移除 `init-project`

若用户选择移除：

1. 删除 `.agents/skills/init-project/` 目录；
2. 同步移除 `AGENTS.md`、`docs/standards/project/agent-workflow.md`、`README.md` 与 `docs/agent-index.md` 中对 `init-project` 的引用或将其改为历史说明；
3. 确认 `scripts/check.py` 不将 `init-project` 列入 `REQUIRED`，移除后仍可通过检查。

### 5. 验收

依次运行并读取真实输出：

```bash
python3 scripts/check.py
python3 -m unittest discover -s scripts -p '*_test.py' -v
```

再运行项目新增的单元测试、Lint、构建与生成物差异检查命令（若适用）。确认所有相对链接有效、无模板占位残留、无本机绝对路径，且 `git diff` 仅包含初始化相关变更。

## 完成前检查

- [ ] 已通过 1–2 轮追问确认项目定位、技术栈、源码与契约布局、验证命令与技能去留；
- [ ] `AGENTS.md`、`CLAUDE.md`、`README.md`、`docs/standards/project/agent-workflow.md`、`docs/rfcs/TEMPLATE.md` 中的占位项已替换为项目真实信息；
- [ ] 局部 `AGENTS.md` 已按需创建并接入根启动路由表；
- [ ] 无独立共享契约目录时已在文档中显式说明；
- [ ] `python3 scripts/check.py` 与护栏单元测试通过，项目新增验证命令已运行并读取输出；
- [ ] 按用户选择保留或移除了 `init-project` 技能，且相关引用保持一致。
