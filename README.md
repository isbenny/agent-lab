# Agent Lab　·　Benny 的学习笔记

**查不到库存，Agent 能回答「没货」吗？**

用一个小实验，拆开工具调用、MCP 通信和结果评测。全部使用虚构商品，已接入本机 Qwen3 4B，可离线复核四组结果。

Small, reproducible experiments in tool calling, MCP and agent evaluation. Start with the offline Python demo. No API key is needed.

[下载练习](https://github.com/isbenny/agent-lab/archive/refs/heads/main.zip)　·　[学习日志](./LEARNING.md)　·　[下一篇模板](./TEMPLATE.md)

## 最近在学

| 主题 | 实验与记录 | 目前验证到哪一步 |
| --- | --- | --- |
| Agent 开发 | [01 · 从请求到工具调用](./01-tool-calling.md) | 模拟模型发出请求，校验工具名和参数，再根据结果回答 |
| MCP | [02 · 为什么读取不到结构化结果](./02-mcp.md) | 本地客户端启动服务端，发现并调用工具，验证错误分支 |
| Agent Evals | [03 · 不知道与零的区别](./03-evals.md) | 7 项单元测试，另有 [PaceProof](https://github.com/isbenny/paceproof) 的 12 道合成评测题 |
| 本地模型 | [04 · 缺少商品编号时，模型会猜吗？](./04-routing.md) | Qwen3 4B 四组实测，保留失败样本和[逐题记录](./results-2026-12-13.json) |
| 内容工具 | [05 · 数字一样，内容就对了吗？](05-content-checks.md) | 浏览器和 Agent 共用校对逻辑，保留一个不会被发现的反例 |
| 企业 AI 试点 | [06 · 流程省人工，就该买服务器吗？](06-pilot.md) | 用虚构工单验证人工复核，再把流程收益与算力替代分开计算 |

## 复核库存实验

在项目目录运行 `python3 replay.py`，使用保存的合成题和决策记录重新评分，无需联网、模型或密钥。使用 Python 3.10 及以上版本。要运行模型，请看[第四课](./04-routing.md)。

## 先跑第一课

解压后在项目目录中打开终端，运行以下两条命令。推荐 Python 3.12，Windows 可将 `python3` 换成 `py`。

```sh
python3 lab.py
python3 -m unittest -v
```

| 合成输入 | 工具返回 | 可以告诉用户 |
| --- | --- | --- |
| A-01 | `found / 18` | 样例库存为 18 件 |
| B-02 | `found / 0` | 样例库存为 0 件 |
| C-03 | `not_found / null` | 未查到记录，库存未知 |

第一课在进程内调用函数。第二课使用真实 MCP 通信。两课都没有调用大模型或连接生产 ERP。

## 从这里继续

- [DeskBits](https://github.com/isbenny/deskbits) 把工具调用放回办公场景，比较两份报价或核对序列号。
- [PaceProof 在线三题](https://github.com/isbenny/paceproof#three-quick-cases) 可以直接在 GitHub 上练习证据判断。
- [学习日志](./LEARNING.md) 记录每次实验的现象、改动和下一步。建议以能运行的例子为单位更新。

[MIT License](./LICENSE)
