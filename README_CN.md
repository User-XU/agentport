<p align="center">
  <img src="docs/assets/agentport-social-preview.png" alt="AgentPort social preview" width="820" />
</p>

<h1 align="center">AgentPort</h1>

<p align="center">
  换个助手，接着做同一个项目。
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

昨晚你在比较两套重排策略。关掉窗口前，发现两组数据对“有效曝光”的定义可能不同。今天换了个助手，说一句“继续看昨天的快滑率”，它应该从哪里查起？

[这个例子里的交接](examples/ranking-demo.md)只有六行。最有用的一行是“待核实”。新助手一看就知道，得先核对两组分母和停留时长的缺失率，这时候还下不了哪套策略更好的结论。

AgentPort 用 Markdown 保存这样的项目记录。你可以把写作偏好带到下一个项目，把这次分析留在原来的仓库。交接前，命令行工具会检查任务名、版本和常见的敏感信息。导出结果由你决定是否分享。

## 快速开始

需要 Python 3.10 或更高版本。克隆后可以先看 0.5 的默认策略，无需配置账号或初始化项目。

```bash
git clone https://github.com/User-XU/agentport.git
cd agentport
python3 scripts/agentport.py policy --example
```

### 试一次交接

按[本地示例](docs/continuity.md)将 `ranking-demo` 写入临时项目后，在同一个终端运行下面的命令。`$p` 指向示例中的临时目录。

```bash
python3 scripts/agentport.py pack --target "$p" --task ranking-demo --host codex --review
```

检查输出中的 `fields` 和 `revision`。前者告诉你上次查到了哪里，后者标识这份记录。下次加上 `--prior` 和这个版本号，就能发现交接是否被改过。即使版本相同，原始数据也可能已经更新。

### 把哪些内容带给另一个助手

只想带走通用偏好，可以按[个人上下文说明](docs/personal-context.md)标记允许分享的段落。把下面的目录换成自己的公共目录。第二条命令要求目录中已有符合规范的 `instructions/policy.json`。

```bash
python3 scripts/agentport.py context --public /path/to/public
python3 scripts/agentport.py context --public /path/to/public --require-policy
```

只在需要接续时加上 `--project` 和 `--task`。普通文件夹可以直接使用。确实要为项目创建入口和日志，可以先预览它准备写入哪些文件。

```bash
python3 scripts/agentport.py init-project --target /path/to/project --dry-run
```

去掉 `--dry-run` 才写入。已有文件默认保留。新机器配置见[安装说明](docs/quickstart.md)。修改工具后，在仓库根目录运行 `make verify`。

## 架构

在快滑率的例子里，项目记录能告诉助手分母有疑问，却不能替它决定该查哪条查询语句。助手可以先看筛选条件，也可以先抽查一组曝光。最后，报告里要给出两组实际用了什么分母，说明差异会不会改变结论。

```mermaid
flowchart TD
    A["用户与项目上下文"] -->|偏好、问题和已有证据| B["助手选择查证方法"]
    B -->|候选结论| C["核对原始数据和项目要求"]
    C -->|依据不足| B
    C -->|能说明差异| D["交付分析，按需交接"]
    E["授权与隐私限制"] -->|限定可用资料和动作| B
```

[架构说明](docs/architecture.md)介绍了交接版本、权限和验收分别能证明什么。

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
| `init-project` | 为明确指定的 `--target` 创建项目文件 |
| `policy` | 查看标准策略或检查指定公共目录 |
| `audit` | 检查必需文件和潜在敏感信息泄漏 |
| `route` | 在沉淀长期记忆前，对候选上下文进行分类 |

## 与 OpenViking 的关系

本工具直接读取选定目录中的文件。如果你也在考虑引入检索服务，可以参考[与 OpenViking 的比较](docs/comparison-with-openviking.md)。

## 当前状态

AgentPort 0.5 仍处于 alpha 阶段。命令默认在本地运行，使用 Python 标准库。日志追加使用 POSIX 文件锁，跨设备编辑需要另行核对冲突。
