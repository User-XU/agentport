# AgentPort 0.4 · 跨 Agent 任务交接

以一个正在排查推荐效果的任务为例。开发端只把已知结果、证据和下一步留在项目日志。研究端接手时能看到这六行，无须复制整个会话。以下命令在 AgentPort 仓库根目录运行，样本为虚构数据。

## 开始一个任务

```bash
p="$(mktemp -d)"
python3 scripts/agentport.py init-project --target "$p"
python3 scripts/agentport.py record --target "$p" --task ranking-demo --file examples/ranking-demo.md
python3 scripts/agentport.py record --target "$p" --task ranking-demo --file examples/ranking-demo.md --write --base new
```

第一条 record 只预览。核对内容、项目和授权后才使用第二条。对于现有项目，可直接使用已初始化的项目根目录。knowledge 类型的库沿用原来的 log.md，不运行 init-project。两套目录同时存在时用 --layout 指明。

## 接手时区分历史与现状

```bash
python3 scripts/agentport.py pack --target "$p" --task ranking-demo --host work --review
```

首次核对只返回交接版本和可验证的结论。第二次加 --prior 和同项目同任务上一次的 20 位版本号。即使是当天写入，版本改变也会返回 changed。核对 Git 时，--expected-head 接收目标提交号，--remote-head 只接收本次独立查询得到的分支顶端完整提交号。只读本机 HEAD，不主动联网。不同的提交号不能推断合并状态。host_loaded 保留为 unknown，需要真实新会话证明。历史交接不会授权提交或推送。纯 Markdown 沿用原六字段，无需转换日志。

## 换一个 Agent

```bash
python3 scripts/agentport.py pack --target "$p" --task ranking-demo --host claude
python3 scripts/agentport.py pack --target "$p" --task ranking-demo --host chatgpt --format markdown
python3 scripts/agentport.py search --target "$p" --target . --query 'memory context' --limit 3 --budget 1500
```

- 本机用 JSON 包中的 check_first 找到入口，按项目规则复核证据。只在字段发生变化时追加新交接。
- 云端用 Markdown。分享前人工核对是否包含业务敏感信息。这个命令只输出到终端，不访问网络。接收方没有本地文件时应保留“待核实”。
- 收到更新的 Markdown 后，先用 record 预览。写入时用交接开始时看到的 revision 替代 new。如果日志已变，重新比较两份证据，不能直接用最新版本号强行写回。写入采用 POSIX 文件锁，其他程序直接编辑及跨设备并发需要另外协调。
- 检索结果中的 project 为 --target 的顺序编号。按命中词数排序，用空格划分检索词。相同分数保留项目和文件原顺序。只查指定的规则、项目记忆与目录文档。日志必须用明确任务名读取，原始资料、私有目录和未审核收件箱不参与搜索。

## 验收

- 换用 codex、claude、hermes 或 chatgpt，比较 JSON 的 revision 和 fields。相同内容应得到相同版本。
- 将 --budget 设为 50。整条交接放不下时命令会失败，不能截掉证据或未完成项。检索可减少返回条数，比较 total 和 hits 长度。
- 更改交接中的一行，再拿旧版本尝试写入。确认旧写入被拒绝，原记录仍能读取。
- history、权限和资料可能过期。每次接手查看日期、版本和当前授权。记录的摘要不代表自动获批，哈希也不能证明消息来源。

## 本地接续和隐私

已确认用户要继续、尚未拿到任务名时，可用 pack --only-task。只有一个不同的任务标识时才返回最后一条记录。多任务时需指定 --task，不自动列出其他任务。交接数据不能授予权限。新问题不读取历史。

交接、候选收件箱和检索结果会检查常见凭据、联系方式、私有路径与带签名链接。命中时拒绝交接或过滤检索项，错误消息不包含原始匹配值。审计报告会隐藏私有路径。此检查无法识别所有个人信息。例如没有标签的姓名、内部业务描述和组合后才敏感的数据仍需在分享前人工复核。
