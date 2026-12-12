# 所有项目共用个人上下文

个人协作习惯、隐私要求和交接方式在每个项目都适用。项目本身的入口、目录、验证方法和权限边界继续生效。普通会话也可以只使用个人层。

## 三种读取范围

下列示例从 AgentPort 根目录运行。把示例目录换成自己的资料位置。脚本只输出到终端，不访问外部服务。

```bash
python3 scripts/agentport.py context --public /path/to/public
python3 scripts/agentport.py context --public /path/to/public --project /path/to/project
python3 scripts/agentport.py context --public /path/to/public --project /path/to/project --task ranking-demo
```

| 输入 | 可携带内容 | 不会自动读取的内容 |
|---|---|---|
| 个人目录 | 两份个人正文中标记的通用片段 | 所有项目与历史日志 |
| 加入项目 | 上述内容和当前项目标记的约定 | 任务进度和其他项目 |
| 再给任务名 | 上述内容和该项目同名任务的最新有效交接 | 其他任务、旧版本和原始证据 |

本地助手继续遵守完整个人与项目约定。可携带片段供无法直接访问原文的会话使用。标记不授予额外权限。已有项目无须重新初始化。普通文件夹同样继承个人层，不会生成项目文件。没有已识别的任务日志时，需单独提供核对过的交接。

## 标记可携带片段

在个人目录下的 instructions/README.md 和 memory/MEMORY.md 各保留一个明确界定的片段，每份文件需要带更新日期。下例只说明格式。

```markdown
---
updated: 2026-12-13
---
<!-- agentport:portable:start -->
使用简体中文，先给结论和证据。
<!-- agentport:portable:end -->
```

项目可在自己的项目规则中选择一段补充说明。没有这对标记时，只提醒核对本地约定，不自动输出整份规则。

```markdown
<!-- agentport:project:start -->
交付前核对当前项目的验收指标。
<!-- agentport:project:end -->
```

每次读取重新计算通用文字的版本。使用 `--format json` 对比两个项目的 personal.revision，使用 `--budget` 限制输出字节。资料缺失、标记冲突、敏感检查失败或空间不足时，命令不会回退到全文，也不会输出半条交接。

## 客户端边界

同一段 Markdown 可提供给 ChatGPT、Work、Codex、Claude、Hermes 和其他助手。可读本地文件的会话按授权读取。其余会话仅使用明确提供的内容。没有账号同步、客户端启动或设置变更。跨项目比较需要逐个选择项目并区分证据来源。
