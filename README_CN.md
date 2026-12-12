<p align="center">
  <img src="docs/assets/agentport-social-preview.png" alt="AgentPort social preview" width="820" />
</p>

<h1 align="center">AgentPort</h1>

<p align="center">
  面向长期协作 AI 工作伙伴的可迁移上下文治理系统。
</p>

<p align="center">
  <a href="https://github.com/User-XU/agentport"><img alt="status" src="https://img.shields.io/badge/status-alpha-2563eb?style=flat-square&labelColor=0b1020"></a>
  <a href="https://github.com/User-XU/agentport/blob/main/LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-14b8a6?style=flat-square&labelColor=0b1020"></a>
  <img alt="python" src="https://img.shields.io/badge/python-3.10%2B-60a5fa?style=flat-square&labelColor=0b1020">
  <img alt="dependencies" src="https://img.shields.io/badge/deps-stdlib%20only-f8fafc?style=flat-square&labelColor=0b1020">
  <a href="https://github.com/User-XU/agentport/commits/main"><img alt="last commit" src="https://img.shields.io/github/last-commit/User-XU/agentport?style=flat-square&labelColor=0b1020&color=22c55e"></a>
</p>

<p align="center">
  <a href="README.md">English</a> · 中文
</p>

<p align="center">
  <a href="#概览">概览</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#架构">架构</a> ·
  <a href="docs/usage-recipes.md">使用配方</a> ·
  <a href="docs/comparison-with-openviking.md">OpenViking 对比</a> ·
  <a href="ROADMAP.md">路线图</a>
</p>

---

## 概览

AgentPort 是一个 file-first 的上下文治理系统，用来让你的 AI 工作伙伴在不同机器、不同仓库、不同 agent 客户端之间保持连续性。

多数 agent memory 系统从“存储”出发。AgentPort 从“治理”出发：规则应该放在哪里，记忆应该放在哪里，哪些内容可以同步，哪些内容必须保持私有，以及一个新 agent 如何在没有旧聊天记录的情况下快速进入状态。

AgentPort 提供一套小而清晰、适合 Git 管理的结构，用于：

- **agent entry**：Codex、Claude、Hermes 等 agent 共用的启动入口
- **memory evolution**：判断什么内容值得沉淀为长期记忆的规则
- **project context**：项目级规则、记忆、日志和私有边界
- **context audit**：检查必需文件和潜在敏感信息泄漏
- **portable bootstrap**：新机器和新项目的可重复初始化流程

AgentPort 不是向量数据库，也不只是一个 prompt 模板。它是围绕 AI 工作伙伴建立的上下文契约。

## 为什么需要 AgentPort

| 常见问题 | AgentPort 的处理方式 |
| --- | --- |
| 换机器后，一个已经训练顺手的 agent 又像新人一样 | `agent-entry/` 携带共享启动规则和记忆模块 |
| 全局偏好、项目规则、临时总结混在一起 | 用 `global`、`public`、`project`、`private` 做作用域分层 |
| 聊天总结被误当成长期记忆 | 用 memory write gate 和 routing policy 先判断再沉淀 |
| token、路径、私有状态不小心进了同步目录 | 私有边界 + audit 扫描 |
| 每个项目都重新发明一套 agent 说明 | 提供可复用项目模板：`AGENTS.md`、`CLAUDE.md`、`HERMES.md` |

## 快速开始

克隆仓库：

```bash
git clone https://github.com/User-XU/agentport.git
cd agentport
```

初始化机器级上下文：

```bash
/opt/anaconda3/bin/python scripts/agentport.py init-machine --target ~/AgentContext
```

在项目中初始化 agent context：

```bash
/opt/anaconda3/bin/python scripts/agentport.py init-project --target /path/to/project
```

审计上下文放置是否合理：

```bash
/opt/anaconda3/bin/python scripts/agentport.py audit --target /path/to/project --json
```

在写入记忆前，对候选内容进行路由判断：

```bash
/opt/anaconda3/bin/python scripts/agentport.py route \
  --text "For this project, always run make verify before claiming completion."
```

验证本仓库：

```bash
make verify
```

## 0.4 版 · 核对接续状态

指定项目和任务后用 `pack --review`，传入旧版本 `--prior` 可识别当天变化。支持离线比较提交号。历史交接不授予提交或推送权限。[查看使用示例](docs/continuity.md)。

## 0.3 版 · 一份个人上下文，所有项目继承

[个人上下文与项目接续](docs/personal-context.md) · 在任意目录运行 `context --public <公共目录>`，只读提取经过明确标记的偏好与规则。要加入任务，另行指定一个项目和完整任务名。已有项目继续遵守自己的入口、隐私和验证约定。工具不会修改客户端。

## 0.2 版新增跨 Agent 接续

[快速试用与验收](docs/continuity.md) · [六行交接示例](examples/ranking-demo.md)

| 命令 | 用法 |
| --- | --- |
| `pack` | 指定项目和完整任务名，导出 ChatGPT、Work、Codex、Claude 或 Hermes 交接 |
| `record` | 预览并按版本追加交接，旧版本无法覆盖较新的进展 |
| `search` | 显式选择一个或多个项目，按关键词查找可核对的出处 |

继续沿用已有目录和日志，无须迁移。敏感内容和空候选禁止写入收件箱。所有命令只在本地处理，不会自动上传。

## 架构

同一个助手就能完成五层工作。个人约定跨项目沿用，进度和原始证据留在所属项目。详见[架构与验收方法](docs/architecture.md)。

```mermaid
flowchart TD
    A["1 · 确认目标与权限"] --> B["2 · 读取个人约定和当前项目规则"]
    B --> C{"需要接续任务吗？"}
    C -->|需要| D["核对指定任务和最新证据"]
    C -->|新问题| E["3 · 当前助手执行"]
    D --> E
    E --> F{"4 · 按项目标准验收"}
    F -->|未通过| G["定位原因并修正"]
    G --> E
    F -->|缺少证据| H["标明未核实项"]
    F -->|通过| I["5 · 交付已核实的结果"]
    H --> I
    I -->|确有需要且获授权| J["预览交接并按版本追加"]
```

### 上下文作用域

| 作用域 | 用途 | 同步策略 |
| --- | --- | --- |
| `global` | 用户级基础偏好和少量默认约束 | 用户自行控制 |
| `public` | 多 agent 共用规则和稳定记忆 | 分享前核对范围 |
| `project` | 仓库级规则、记忆和日志 | 提交和推送分别按明确要求执行 |
| `private` | 凭证、机器状态、敏感路径 | 仅本地保存 |

### 仓库结构

```text
agentport/
  agent-entry/                  # 机器级 agent 启动入口
  templates/project-context/    # 项目级上下文模板
  scripts/agentport.py          # 统一 CLI
  skills/agentport/             # 可选 agent skill 适配器
  docs/                         # 架构、使用配方、对比文档
  tests/                        # 标准库 unittest 测试
```

## CLI

| 命令 | 用途 |
| --- | --- |
| `context` | 读取个人约定，按需叠加项目和指定任务 |
| `pack` | 导出一份交接，按需核对版本和当前证据 |
| `record` | 预览交接，获准后按基准版本追加 |
| `search` | 在明确选择的项目中检索允许的文档 |
| `init-machine` | 将根目录 `agent-entry/` 复制到机器级上下文工作区 |
| `init-project` | 创建项目级 agent context 文件 |
| `audit` | 检查必需文件和潜在敏感信息泄漏 |
| `route` | 在沉淀长期记忆前，对候选上下文进行分类 |

## 与 OpenViking 的关系

AgentPort 和 [OpenViking](https://github.com/volcengine/OpenViking) 关注的是同一个大问题：agent context 分散、难检索、难演化。

OpenViking 更像一个 context database。AgentPort 更像一套可迁移的个人 AI 工作系统：Git-friendly 文件、明确的作用域、共享 agent entry、项目模板和可审计的记忆演化流程。

两者可以互补：AgentPort 定义人可读、可审计的 source of truth；未来也可以接入 OpenViking 风格的后端来做索引和检索。

## 当前状态

AgentPort 目前处于 alpha 阶段，刻意保持 local-first。第一版只依赖 Markdown、Git 和 Python 标准库脚本。

后续可以加入 MCP、索引、可视化检查或更完整的检索后端，但不会替代当前的 file contracts。
