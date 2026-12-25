---
name: okki-aireach-import-export-query
description: 检索进出口贸易数据，定位品类采购机会，输出可直接用于外贸调研的结论摘要。
---
# OKKI AiReach 进出口贸易查询

## 准备

如果客户端只安装了本文档，请先从 [OKKI 官方技能目录](https://github.com/OKKI-xiaoman/aireach-skills/tree/main/skills/okki-aireach-import-export-query) 安装完整的 `okki-aireach-import-export-query` 文件夹，保留 `scripts/` 和 `references/`。已安装完整目录时直接使用本地脚本。

使用本技能自带的 [Python 脚本](scripts/cli.py)，需要 Python 3.8 或更新版本、网络访问和 AiReach 账号。无需安装依赖。以本文件所在目录为基准定位脚本。下面命令从该目录执行，在其他工作目录请换成脚本的绝对路径并保留引号。macOS 和 Linux 使用 `python3`，Windows 可用 `py -3` 或 `python`，先用 `--version` 检查解释器版本。

1. 运行 `python3 "scripts/cli.py" auth status`。默认连接正式环境。相同系统用户下的 AiReach Python 客户端共享登录状态。
2. 若 `data.logged_in` 为 false，运行 `python3 "scripts/cli.py" auth login --detach --timeout 30m`。把本次返回的 `data.authorization_url` 作为可点击链接交给用户，让用户在运行脚本的电脑上完成网页授权。保持回调进程运行，等待用户确认。不要把本地回调地址当作登录入口，不读取或索要令牌。
3. 用户确认后重新检查状态并继续原查询。通过下方工具帮助验证授权。HTTP 401 时重新授权后重试一次。403 或 `AIREACH_USER_NOT_ENABLED` 时提示检查账号权限或开通状态。若本机 3000 端口被占用，检查是否已有授权在等待，避免重复发起。

## 查询

先读[贸易查询规则](references/trade-query.md)中与问题相关的输入映射、参数示例和输出格式。按用户要的结果选工具，用 `python3 "scripts/cli.py" tool 工具名 --help` 获取当前账号可用的参数。将示例中的 `input` 对象作为参数，不传外层的 `tool` 字段。

- 贸易单据、交易记录及其数量用 `trade_source_search`。采购商或供应商只是筛选条件时也用此工具。
- 采购商或供应商列表及其数量用 `trade_company_search`，分别设 `company_type` 为 `IMPORTER` 或 `EXPORTER`。
- 仅在评估买家或品类机会时，先用 `client_profile_get` 读取卖家画像，等返回后再查贸易数据。仅使用以上三种只读工具。

例如，查巴西最近 3 条 LED 进口记录，在支持单引号的终端中执行以下命令。

```sh
python3 "scripts/cli.py" tool trade_source_search --help
python3 "scripts/cli.py" tool trade_source_search --input '{"keyword":"led","search_type":"PRODUCT","data_country_codes":["BR"],"data_type":"IMPDAT","page":1,"size":3,"sort_field":"DATE","sort_type":"DESC"}'
```

动态参数用 JSON 序列化后通过标准输入传入，或用 `--input-file "参数文件路径"` 读取 UTF-8 JSON 文件。避免把用户输入直接拼接到命令行。检查退出码和 `success`，读取 `data` 中的业务结果。失败时说明原因，不把错误解释成零条记录。

## 回答

默认用用户的语言先给业务结论，再按需用表格展示交易和买卖双方。普通单据查询在明细后结束，不附加机会分析或导出建议。仅当用户明确要求 JSON 时，直接返回只含业务结果的合法 JSON，不加代码围栏。任何格式都不展示查询参数、重试过程、工具名、后台字段名、内部标识或原始回包。仅展示匹配的交易，不列出排除项，不猜测代理关系。

核对主体与范围后，单据总量取 `total`，公司总数取 `totalCompanyCount`。机会分析只展示实际返回并去重的候选，单次最多 100 条，区分交易事实和推荐判断。用户明确限定条数时按要求展示。没有可靠数据的字段标为未知。不要执行导出、建档、发送邮件或更新画像。

