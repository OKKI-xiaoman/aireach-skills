
## 🔌 AiReach 获客能力插件集(AiReach-Skills)

Skill Lab 是将 AiReach 验证成熟的专业获客能力，逐步开放为单点 Skill 的实验室。通用 Agent 通常只能抓取公开网站信息，而通过 Skill Lab，可以在通用 Agent 框架中灵活调用 AiReach 的深层数据与校验能力，实现更精准的潜客开发，目前 Skill Lab 能力仅 AiReach 付费商家可使用。

## 🛠 已上线 Skill 列表

| Skill 名称 | 能力描述 | 使用场景举例 | 状态 |
| :--- | :--- | :--- | :--- |
| **[已挖掘潜客查询](skills/okki-aireach-discovered-prospects-query/)** | 用自然语言检索 AiReach 已挖掘的潜客，支持按时间、国家、分层、建档/触达状态、主营品类等条件定向查询。 | "帮我查看最近 3个月 AiReach 挖掘到的潜客。" | ✅ 已上线 |
| **[进出口贸易数据查询](skills/okki-aireach-import-export-query/)** | 检索进出口贸易数据，定位品类采购机会，输出可直接用于外贸调研的结论摘要。 | "查询  FLEXTRONICS 这家公司的进出口记录。" | ✅ 已上线 |
| **[理想潜客画像调优](skills/okki-aireach-maintain-ideal-buyer-profile/)** | 通过自然语言的形式将客户表达提炼为统一、清晰、可复用的客户开发标准，作为 AiReach 潜客挖掘和推荐的参考依据。 | “欧洲、北美都是我的重点开发目标，我不接受贸易商、中间商、工程商” | ✅ 已上线 |
| **[邮箱有效性验真](skills/okki-aireach-email-validity-check/)** | 基于 AiReach 独有数据库与历史触达记录，判断邮箱是否有效，评估邮箱质量。 | “帮我验证下这个邮箱还有效吗？” | ✅ 已上线 |
| **FB 账号验真** | 基于 AiReach 社媒获客能力与数据库，交叉验证 Facebook 账号与潜客的归属关系。 | "帮我确认下这个 Facebook 账号是不是属于 XXX？" | 📅 规划中 |
| **LinkedIn 账号验真** | 基于 AiReach 社媒获客能力与数据库，交叉验证 LinkedIn 账号与潜客的身份关系。 | "帮我确认下这个 LinkedIn 地址是不是 XXX 本人的？" | 📅 规划中 |

## 💻 支持平台

支持主流通用 Agent 平台，包括但不限于：
*   **Accio Work**
*   **WorkBuddy**
*   **QoderWork**
*   **Codex** (注：海外产品可能对邮箱、联系方式等敏感信息有风控限制，影响部分效果)

## 🚀 安装与使用

### 1. Accio Work 平台
请直接在插件市场安装最新版的 **OKKI AiReach** 插件。登录 OKKI 账号后即可在智能体中直接调用上述 Skill。

> **操作路径：** 智能体 -> 插件 -> 市场 -> 搜索 "OKKI AiReach" -> 安装并授权。

### 2. 其他通用 Agent 平台
在支持本地脚本的客户端中，安装任意一个完整的 Skill 目录即可。需要 Python 3.8 或更新版本和网络访问权限，无需另装命令行工具或第三方 Python 包。已有用户请用新版完整目录替换旧版。

WorkBuddy 用户可在 Skill Lab 下载对应 ZIP 后直接导入。支持从 GitHub 安装的客户端可使用上表中的技能目录链接，安装时请保留 `scripts/` 和目录内的其他资源。首次查询时，在同一台电脑的浏览器中打开授权链接并完成登录。同一系统用户的 4 个 Skill 共享授权状态。

<details>
<summary>维护者打包说明</summary>

公共客户端以 `skills/okki-aireach-import-export-query/scripts/` 为准。更新客户端或任一技能说明后，在仓库根目录执行 `python3 tools/package_skills.py`，同步运行文件并生成 4 个下载包。可用 `--runtime` 指定新版通用客户端目录。发布时提交完整技能目录，将生成在 `downloads/` 的 ZIP 上传至 Skill Lab 下载入口。

</details>

## 💰 收费方式

*   **限时优惠：** 当前阶段提供一定次数的限时免费使用。
*   **后续计划：** 后续将根据能力的复杂度，依据消耗的“工时”点数进行计费。
*   **具体标准：** 最终收费起始时间及消耗标准请以 Skill Lab 后台实时显示为准。

---
*Powered by OKKI AiReach*
