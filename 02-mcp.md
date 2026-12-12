# 02　MCP 调用成功，为什么还读不到数量？

[服务端](./mcp_stock.py)　·　[客户端](./mcp_check.py)　·　[下一课](./03-evals.md)

## 复现

在项目根目录创建独立环境，示例使用 Python 3.12 和 MCP Python SDK 1.28.1。安装依赖需要网络，后面的实验只走本机标准输入输出。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python mcp_check.py
```

Windows PowerShell 可用以下命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe mcp_check.py
```

客户端会启动一个新的 Python 子进程，初始化会话，列出工具，依次请求三个 SKU 和一个非法值。脚本退出时关闭会话，不需要手工启动常驻服务。

## 本次踩到的坑

第一版服务函数使用裸 `dict` 返回注解。客户端成功发现工具，但读取 A-01 时，`result.structuredContent` 是 `None`。如果只看「调用完成」，这一步就会漏掉。

修复时把返回类型改为 `Evidence`，包含 `sku`、`status`、`quantity` 和 `source`，并显式开启 `structured_output=True`。现在客户端逐字段比较预期值。这个现象来自本次固定版本实验，其他 SDK 版本需分别验证。

```text
Discovered lookup_stock
A-01 的样例库存为 18 件。
B-02 的样例库存为 0 件。
C-03 未查到记录，库存未知。
Rejected invalid SKU
```

**练习**　把客户端里 A-01 的期望数量改成 17。观察失败信息，再改回来。这样可以确认测试确实检查业务结果。

[上游 SDK](https://github.com/modelcontextprotocol/python-sdk)　·　[返回目录](./README.md)
