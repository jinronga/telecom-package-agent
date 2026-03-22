# telecom-package-agent 技术讲解文档

面向读者：

- 有前端或后端开发经验
- 刚接触 AI Agent
- 需要快速理解 Agent 如何进入 telecom 业务系统并稳定工作

本文聚焦三件事：

1. Agent 在系统里到底扮演什么角色
2. Agent 如何理解 telecom 业务对象并查询真实数据
3. 当前仓库里哪些能力已经闭环，哪些还是演示级或占位实现

---

## 1. 项目整体介绍

### 1.1 项目目标

`telecom-package-agent` 是一个面向运营商客服场景的端到端示例系统，包含：

- FastAPI 后端
- React + Vite 前端
- 一个面向 telecom 场景的智能客服 Agent

它希望覆盖的业务主题包括：

- 套餐查询与推荐
- 用量查询与预警
- 权益查询与领取
- 套餐变更
- 投诉处理与转人工
- 续费提醒

对应代码入口可以先看：

- `telecom-package-agent/backend/app/api/api_v1/endpoints/chat.py`
- `telecom-package-agent/backend/app/agent/agent.py`
- `telecom-package-agent/backend/app/agent/functions/`
- `telecom-package-agent/backend/app/services/`

### 1.2 为什么需要 AI Agent

传统 telecom 系统通常有两个问题：

- 用户意图入口是固定菜单或固定表单，表达不自然
- 业务规则散落在多个服务和系统里，需要人工坐席自己判断下一步该查什么、解释什么、办什么

引入 Agent 后，系统多了一个“自然语言入口 + 业务编排层”：

- 用户可以直接说“我还有多少流量”“帮我看看要不要换套餐”
- Agent 负责理解用户意图
- Agent 决定去哪个业务域执行
- Agent 把数据库结果翻译成用户能理解的话

### 1.3 Agent 在本项目中的定位

这个项目里的 Agent 不是数据库，也不是业务规则本身。它更像一层“智能编排器”：

- 对上连接 LLM，负责语义理解
- 对下连接 telecom 业务函数、服务层、数据库
- 对外通过 `/api/v1/chat` 提供统一对话入口

一句话概括：

> Agent 是 LLM 和 telecom 业务系统之间的解释器、路由器和编排器。

---

## 2. 传统 telecom 系统 vs Agent 系统

| 对比项 | 传统 telecom 系统 | Agent 系统 |
| --- | --- | --- |
| 用户入口 | 菜单、表单、固定页面 | 自然语言对话 |
| 意图识别 | 人工坐席或固定按钮判断 | LLM 做语义识别 |
| 业务执行 | 人工点击多个后台系统 | Agent 调函数/服务/工具 |
| 结果解释 | 人工组织话术 | Agent 自动整理成自然语言 |
| 复杂问题处理 | 需要有经验的客服 | Agent 先路由，复杂问题再转人工 |
| 风险控制 | 依赖人工经验 | 通过确定性函数、真实数据查询、Prompt 限制降低风险 |

需要注意的是：

- 本项目不是“完全自由发挥”的 autonomous agent
- 它更接近“Routing-First”的工程化 Agent
- 高频业务路径走确定性代码，长尾问题才走通用 LLM 兜底

---

## 3. 系统架构

### 3.1 分层说明

本项目可以拆成 5 个核心层，再加一个很薄的前端展示层。

1. API 层
2. Agent 层
3. Tool 层
4. Telecom 业务服务层
5. 数据层
6. 前端层（简单说明）

### 3.2 各层职责

#### API 层

作用：

- 暴露 REST API
- 校验输入
- 创建 DB Session
- 将聊天请求送入 Agent

关键文件：

- `telecom-package-agent/backend/app/main.py`
- `telecom-package-agent/backend/app/api/api_v1/router.py`
- `telecom-package-agent/backend/app/api/api_v1/endpoints/chat.py`

#### Agent 层

作用：

- 理解用户问题
- 识别业务域和意图
- 决定走哪个业务处理器
- 在必要时调用 LLM 兜底回答
- 使用 Redis 保存会话上下文

关键文件：

- `telecom-package-agent/backend/app/agent/agent.py`
- `telecom-package-agent/backend/app/agent/prompts/system_prompt.py`
- `telecom-package-agent/backend/app/agent/memory/conversation_memory.py`

#### Tool 层

作用：

- 用 LangChain `BaseTool` 形式封装业务能力
- 为后续标准化 tool calling 做准备

关键文件：

- `telecom-package-agent/backend/app/agent/tools/usage_tool.py`
- `telecom-package-agent/backend/app/agent/tools/package_tool.py`
- `telecom-package-agent/backend/app/agent/tools/benefit_tool.py`
- `telecom-package-agent/backend/app/agent/tools/complaint_tool.py`
- `telecom-package-agent/backend/app/agent/tools/billing_tool.py`

#### Telecom 业务服务层

作用：

- 真正访问数据库
- 计算套餐、用量、权益、用户价值等业务规则
- 作为 Agent 和数据模型之间的业务封装层

关键文件：

- `telecom-package-agent/backend/app/services/`
- `telecom-package-agent/backend/app/agent/functions/`

#### 数据层

作用：

- MySQL 存放业务数据
- Redis 存放会话记忆和部分缓存

关键文件：

- `telecom-package-agent/backend/app/models/`
- `telecom-package-agent/backend/app/database.py`
- `telecom-package-agent/migrations/versions/001_init.py`

#### 前端层

前端只做轻量说明：

- React 页面提供 Chat、Dashboard、Packages、Benefits、Users 入口
- Chat 页面调用 `/api/v1/chat`
- 当前前端不是 Agent 逻辑中心，只是 UI 和请求承载层

关键文件：

- `telecom-package-agent/frontend/src/App.tsx`
- `telecom-package-agent/frontend/src/pages/Chat/hooks/useChat.ts`
- `telecom-package-agent/frontend/src/services/api.ts`

### 3.3 系统架构图

```mermaid
flowchart LR
    U[用户]
    FE[React 前端]
    API[FastAPI API 层]
    CHAT[/POST /api/v1/chat/]
    AGENT[TelecomAgent]
    ROUTER[全局意图识别]
    HANDLER[领域 Handler]
    TOOLS[LangChain Tools]
    FUNC[Agent Functions]
    SVC[Telecom Services]
    DB[(MySQL)]
    REDIS[(Redis)]
    LLM[OpenAI Compatible LLM]

    U --> FE
    FE --> API
    API --> CHAT
    CHAT --> AGENT
    AGENT --> ROUTER
    ROUTER --> HANDLER
    HANDLER --> FUNC
    FUNC --> SVC
    TOOLS --> SVC
    SVC --> DB
    AGENT --> REDIS
    AGENT --> LLM
    API --> DB
```

### 3.4 架构重点

这个图里最关键的不是前端，也不是数据库，而是中间那层 `TelecomAgent`：

- 它接住自然语言请求
- 它用 LLM 把问题翻译成业务域和意图
- 它把用户问题映射到 telecom 业务能力
- 它从服务层拿到真实结果后，再转成人能看懂的话

所以：

> Agent 是 LLM 和业务系统之间的连接层，不是替代业务系统的“万能大脑”。

---

## 4. AI Agent 架构解析

### 4.1 Agent 由哪些部分组成

#### Prompt

文件：

- `telecom-package-agent/backend/app/agent/prompts/system_prompt.py`

作用：

- 规定 Agent 的角色是“运营商官方客服智能助理”
- 规定对话风格、合规边界、敏感操作确认要求
- 明确“不确定时不要编造”

它主要服务于通用 LLM 兜底对话，而不是每条业务函数调用。

#### Memory

文件：

- `telecom-package-agent/backend/app/agent/memory/conversation_memory.py`

作用：

- 基于 Redis 保存最近会话消息
- 默认保留最近 10 条用于上下文
- TTL 默认 1 小时

这属于“会话记忆”，不是长期用户画像系统。

#### Tools

文件：

- `telecom-package-agent/backend/app/agent/tools/*.py`

作用：

- 把业务能力包装成 `BaseTool`
- 统一参数 schema
- 为将来的真实 tool calling 铺路

当前仓库里已有的工具包括：

| Tool | 作用 |
| --- | --- |
| `query_usage` | 查询用户实时用量 |
| `recommend_package` | 推荐套餐 |
| `get_pending_benefits` | 查询待领权益 |
| `claim_benefit` | 领取权益 |
| `handle_complaint` | 创建投诉工单 |
| `check_network_status` | 网络状态说明 |
| `query_realtime_balance` | 查询余额，当前未挂载 |
| `process_refund` | 退款申请，当前未挂载 |

#### LLM

文件：

- `telecom-package-agent/backend/app/agent/agent.py`
- `telecom-package-agent/backend/app/core/config.py`

作用：

- 识别全局意图
- 识别投诉类别
- 对长尾问题做兜底回答

特点：

- 意图识别类任务温度用 `0.0`
- 通用聊天 LLM 温度用 `0.7`
- 支持多个 OpenAI-compatible provider

#### Planner / Reasoning

这部分在当前项目里是“轻量版 planner”，不是复杂多步推理引擎。

它主要体现在：

- `_detect_global_intent()` 用 LLM 输出 `domain + intent`
- `chat()` 用 `if/elif` 把请求分发到具体 handler
- handler 内部按业务规则继续执行

也就是说，当前项目的 reasoning 更像：

- 先分类
- 再路由
- 再执行

而不是：

- LLM 自主思考多步计划
- 自主反复调用多个工具
- 动态迭代直到完成任务

### 4.2 Agent 工作流程

```mermaid
flowchart TD
    Q[用户问题] --> I[Agent 接收消息]
    I --> R[LLM 识别 domain 和 intent]
    R --> D{是否命中业务域}
    D -->|是| H[调用对应业务 Handler]
    H --> F[调用 telecom functions / services]
    F --> DB[(查询 MySQL / Redis)]
    DB --> A[整理业务结果]
    A --> M[写入会话记忆]
    M --> O[返回用户]
    D -->|否| G[走通用 LLM 兜底对话]
    G --> M
```

### 4.3 实际代码中的主流程

主链路入口：

1. `POST /api/v1/chat`
2. 校验 `user_id`
3. 创建 `TelecomAgent(user_id, session_id)`
4. 调用 `agent.chat(message)`

`agent.chat(message)` 内部做的事情：

1. `_detect_global_intent(message)`
2. 根据 `domain` 分发到 `handle_package_query` / `handle_usage_query` / `handle_benefit_query` / `handle_change_query` / `handle_complaint` / `handle_reminder_query`
3. 如果命中业务 handler，直接返回结果
4. 如果没命中，再调用通用 LLM
5. 把 `human/ai` 消息写入 Redis

这就是当前项目的核心 Agent 设计。

---

## 5. Agent 如何与 telecom 业务结合

### 5.1 核心业务对象

当前项目的 telecom 业务模型可以理解为下面这些对象：

| 业务对象 | 对应模型 | 说明 |
| --- | --- | --- |
| 用户 | `User` | 手机号用户 |
| 套餐 | `Package` | 套餐名称、月费、流量额度、有效期 |
| 套餐资源 | `Package` + `Benefit` | 流量额度在 `Package`；权益在 `Benefit`；语音/短信目前未完整建模 |
| 用户订阅 | `UserPackage` | 用户和套餐的关系，带生效时间、失效时间、自动续费 |
| 使用记录 | `UsageRecord` | 用户的历史使用量 |
| 用户权益 | `UserBenefit` | 用户已领取的权益 |
| 投诉工单 | `Complaint` | 用户投诉记录 |

### 5.2 业务关系说明

如果渲染器不支持 Mermaid，可以直接看下表和文字说明。

```mermaid
flowchart TD
    U[User]
    PKG[Package]
    UP[UserPackage]
    UR[UsageRecord]
    B[Benefit]
    UB[UserBenefit]
    C[Complaint]

    U --> UP
    PKG --> UP
    U --> UR
    PKG --> UR
    PKG --> B
    U --> UB
    B --> UB
    U --> C
```

关键理解：

- `UserPackage` 决定“当前用户在用哪个套餐”
- `UsageRecord` 决定“已经用了多少”
- `Package` 决定“总额度是多少”
- `Benefit` / `UserBenefit` 决定“有哪些权益、领没领”

### 5.3 Agent 如何理解业务对象

以“我还有多少流量？”为例，Agent 不能只做语义理解，还要完成业务上的对象拼装：

1. 识别这是 `usage` 域问题
2. 明白要查询的是当前用户
3. 找到当前生效套餐
4. 取出套餐总流量额度
5. 汇总用户当前被系统认定的已用流量
6. 算出剩余流量
7. 用客服话术返回

换句话说，Agent 对 telecom 业务的理解，不是靠大模型“猜”，而是靠：

- 意图识别
- 业务对象映射
- 真实数据查询
- 规则计算

---

## 6. Tool 机制设计

### 6.1 当前项目里的 Tool 是什么

当前仓库已经有一层标准化 Tool 包装，但要准确理解它的“当前状态”：

- Tool 类已经存在
- Agent 初始化时也挂载了一部分 Tool
- 但是主聊天流程并没有真正让 LLM 进行动态 tool calling

更准确地说：

> 当前项目主要靠“领域 handler 直接调用函数和服务”完成业务，不是靠 LLM 动态选择 Tool 完成业务。

### 6.2 Tool 机制的设计价值

虽然当前主路径没完全用上 Tool Calling，但 Tool 层仍有价值：

- 统一能力边界
- 统一参数 schema
- 为未来接入 `bind_tools()` 或 function calling 做准备
- 让业务能力可被标准化复用

### 6.3 Tool Calling、参数生成、结果返回

从设计上看，一次标准的 Tool 调用应该包括：

1. LLM 判断需要什么工具
2. LLM 生成参数
3. Tool 调服务层
4. Tool 返回结构化结果
5. Agent 把结果翻译成用户答案

当前项目里的实际情况是：

#### Tool 选择

- 理想状态：LLM 自主选择 Tool
- 当前实现：代码先做 domain 路由，再由 handler 调函数；不是 LLM 自主决定 Tool

#### 参数生成

- 用户 `user_id` 来自 API 请求
- `target_package`、`benefit_name`、`need_gb` 等参数来自 `_detect_global_intent()` 的 JSON 抽取
- Tool 自身也定义了 `args_schema`

#### 结果返回

- Tool 通常返回字符串
- functions / services 更多返回 `dict` 或 ORM 查询结果
- handler 再把它们转成客服回复

### 6.4 Tool 与函数层的关系

当前项目更像下面这种结构：

```text
用户问题
-> Agent 路由
-> 领域 Handler
-> Agent Functions
-> Services
-> DB
-> 结果转自然语言
```

而不是：

```text
用户问题
-> LLM 自主推理
-> 动态调用多个 Tool
-> 汇总 Tool 结果
-> 最终回答
```

这也是本文后面解释 hallucination 控制时必须强调的地方。

---

## 7. 数据流程

### 7.1 总体数据流程

```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as Chat API
    participant AG as TelecomAgent
    participant FN as Functions/Services
    participant DB as MySQL/Redis
    participant LLM as LLM

    U->>FE: 输入问题
    FE->>API: POST /api/v1/chat
    API->>AG: agent.chat(message)
    AG->>LLM: 识别 domain + intent
    AG->>FN: 按业务域调用函数
    FN->>DB: 查询真实业务数据
    DB-->>FN: 返回查询结果
    FN-->>AG: 返回结构化业务结果
    AG->>DB: 写 Redis 会话记忆
    AG-->>API: 生成自然语言回复
    API-->>FE: 返回 response / suggestions
    FE-->>U: 展示结果
```

### 7.2 “查询真实业务数据”到底发生在哪

以下是几个关键查询路径：

#### 当前套餐

路径：

- `TelecomAgent.handle_package_query()`
- `agent/functions/package_functions.py:get_current_package()`
- `services/user_package_service.py:get_current_user_package()`

数据库依据：

- `user_package` 表里当前 active 且时间窗口有效的记录
- 关联 `package` 表得到套餐信息

#### 当前流量用量

路径：

- `TelecomAgent.handle_usage_query()`
- `agent/functions/usage_functions.py:get_realtime_usage()`
- `services/usage_service.py:get_current_usage()`

数据库依据：

- `usage_record` 表累加 `used_mb`
- `package.data_quota_gb` 提供总流量额度

说明：

- 当前实现中的 `usage_service.get_current_usage()` 是对 `usage_record.used_mb` 做总量聚合
- 它还没有严格按账期或自然月过滤
- 因此现在更适合演示“Agent 如何接 telecom 数据链路”，如果要生产化，需要把用量统计收敛到真实账期

#### 待领权益

路径：

- `TelecomAgent.handle_benefit_query()`
- `agent/functions/benefit_functions.py:get_pending_benefits()`
- `services/benefit_service.py:get_pending_benefits()`

数据库依据：

- 所有 active 的 `benefit`
- 减去用户已在 `user_benefit` 中领取过的记录

#### 投诉工单

路径：

- `TelecomAgent.handle_complaint()`
- `agent/functions/complaint_functions.py:create_complaint_ticket()`

数据库依据：

- 向 `complaint` 表新增记录

### 7.3 Redis 的角色

Redis 在这个项目里不是主业务数据库，而是两个辅助角色：

- 会话记忆
- 部分用量缓存

具体包括：

- `ConversationMemory` 存最近对话
- `get_realtime_usage()` 对计算结果做 5 分钟缓存
- `usage_service.get_current_usage()` 可支持 MB 总量缓存

---

## 8. 案例解析：用户套餐修改

### 8.1 业务场景

假设用户原来使用：

- 套餐 A
- 30GB 流量
- 200 分钟通话

后来改为：

- 套餐 B
- 80GB 流量
- 500 分钟通话

然后用户提问：

> 我的流量还有多少？

### 8.2 业务上应该发生什么

从业务视角，这个问题背后其实是 4 个对象联动：

1. 当前生效订阅变了没有
2. 当前套餐总流量是多少
3. 用户已用流量是多少
4. 最终剩余量是多少

业务公式是：

```text
剩余流量 = 当前生效套餐总流量 - 当前系统统计到的已用流量
```

如果套餐 B 已经生效，且本月已用 22GB，那么结果应该是：

- 当前套餐：套餐 B
- 总流量：80GB
- 已用：22GB
- 剩余：58GB

### 8.3 仓库里哪部分负责这个变化

这里要分“真实已落库变更”与“聊天中模拟变更”两种情况。

#### 情况 A：真实套餐切换

真实落库路径在 REST 层：

- `POST /api/v1/users/{user_id}/packages/assign`
- `user_package_service.assign_package_to_user()`

这个方法会：

- 将旧的 active `UserPackage` 置为 inactive
- 截断旧套餐的生效时间
- 创建新的 active `UserPackage`

一旦这一步完成，后续 Agent 再查“当前套餐”时，就会查到新的套餐 B。

#### 情况 B：聊天中“确认变更”

聊天中的 `confirm_change` 走的是：

- `handle_change_query()`
- `submit_change_request()`

当前代码里这个流程是示例实现：

- 会生成变更结果
- 会返回 change_id、支付金额、生效时间
- 但不会真正写入用户套餐关系表

这意味着：

> 当前聊天里的“套餐变更”更像业务说明和模拟申请，不是完整落库闭环。

### 8.4 Agent 在这个案例中的实际工作流

如果系统已经通过真实 API 完成套餐切换，那么用户问“我的流量还有多少？”时，代码链路是：

1. `/api/v1/chat` 接收消息
2. `TelecomAgent._detect_global_intent()` 识别为 `usage.query_remain`
3. `handle_usage_query()` 调 `get_realtime_usage()`
4. `get_realtime_usage()` 查询：
   - `UsageRecord` 累计已用量
   - 当前 active 的 `UserPackage`
   - 当前 `Package.data_quota_gb`
5. 计算 `remaining`
6. 返回自然语言答案

补充说明：

- 当前代码里的“已用量”是聚合 `UsageRecord` 的累计值
- 这对演示 Agent 查询真实数据已经足够
- 但如果要精确回答“本月还剩多少”，应该把 `UsageRecord` 按账单周期过滤

### 8.5 为什么它不会轻易回答错

在“真实套餐切换已落库”的前提下，它不容易答错的原因是：

- 当前套餐不是靠模型猜，而是查 `user_package`
- 总流量不是靠模型猜，而是查 `package`
- 已用流量不是靠模型猜，而是累加 `usage_record`
- 剩余量是代码计算，不是 LLM 自由生成

### 8.6 这个案例的真实边界

必须诚实说明，当前仓库还有两点限制：

1. `voice_minutes` 和 `sms_count` 没有完整的数据模型，部分地方仍是占位值
2. 聊天里的套餐变更没有真正写入订阅关系

所以如果要把“套餐修改”做成完全生产可用的闭环，还需要：

- 让 `submit_change_request()` 真的写变更记录
- 在确认支付后真正切换 `UserPackage`
- 把语音、短信等套餐资源建成真实数据模型

---

## 9. 如何避免 AI 幻觉

### 9.1 当前项目采用的主要策略

#### 策略一：关键业务先路由到确定性代码

最核心的防幻觉手段不是 Prompt，而是架构：

- 套餐、用量、权益、变更、投诉、提醒这些高频场景
- 先被分类到具体业务域
- 再走 Python handler 和 service

这让模型不需要“凭空编套餐、编用量、编账单”。

#### 策略二：真实数据来自业务系统

Agent 对关键结果的生成依赖：

- MySQL 中的真实数据
- Redis 中的真实会话上下文
- service 层的确定性计算

只要数据是准的，回答就有基础可信度。

#### 策略三：意图识别温度设为 0

`_detect_global_intent()` 和 `classify_complaint()` 使用：

- `temperature=0.0`

这不是绝对防错，但能降低模型输出随机性。

#### 策略四：Prompt 明确要求“不确定时不要编造”

系统提示词里明确写了：

- 不确定就说明不确定
- 敏感操作要二次确认
- 必要信息不足时先索取

#### 策略五：用代码做计算，不让 LLM 编结果

例如剩余流量、差价、权益补偿策略：

- 由函数和服务计算
- LLM 主要做语言解释

### 9.2 当前项目的 hallucination 风险点

尽管做了上面的约束，当前仓库仍有几个真实风险：

#### 风险一：兜底分支没有真实 Tool Calling

`TelecomAgent` 虽然初始化了 tools，但通用 LLM 分支没有 `bind_tools()`。

这意味着：

- 长尾问题进入兜底对话时
- 仍然可能基于 Prompt 和历史消息自由生成
- 无法强制它先查再答

#### 风险二：部分业务能力仍是示例实现

例如：

- `billing_service` 的余额和退款是 placeholder
- 网络诊断含随机示例逻辑
- 套餐变更提交不落库

这些地方即使“不算 hallucination”，也不属于真实生产数据闭环。

#### 风险三：部分 telecom 资源尚未完整建模

例如：

- `Package` 里有 `data_quota_gb`
- 但语音分钟数、短信数没有完整结构化建模
- Agent 某些地方使用了占位值或文案兜底

### 9.3 如果要进一步降低 hallucination，建议这么做

1. 把兜底 LLM 改成强制 tool-first 模式。
2. 所有高价值回答都要求附带数据来源字段。
3. 为变更、账单、投诉等高风险流程增加结构化结果校验。
4. 建立场景回放集，持续验证路由准确率和回复稳定性。

---

## 10. Agent 如何应对业务变化

### 10.1 业务变化的本质

在 telecom 系统里，业务变化最常见的不是 Prompt 变了，而是：

- 套餐变了
- 套餐资源变了
- 权益规则变了
- 补偿规则变了
- 续费策略变了

### 10.2 当前架构为什么能承接这类变化

因为业务规则主要不写在 Prompt 里，而是写在：

- `agent/functions/*`
- `services/*`
- `models/*`

这意味着大部分业务变化只需要改：

- 数据模型
- service 查询逻辑
- functions 业务规则

而不一定要大改 Agent 主流程。

### 10.3 以“套餐修改”为例

如果套餐从 A 改到 B，Agent 本身不需要知道“历史上发生了什么故事”。

它只需要在查询时看到：

- 当前 active `UserPackage` 已经指向 B
- B 的流量额度是 80GB
- `UsageRecord` 里本期已用 22GB

那么它自然就会得出 58GB 的剩余量。

这就是 Agent 系统的一个重要思想：

> Agent 不是记住业务变化，而是每次查询时重新从业务事实中推导答案。

---

## 11. 模块职责矩阵

| 模块/目录 | 主要职责 | 上游入口 | 下游依赖 | 关键文件/接口 | 判断依据 | 备注/风险 |
| --- | --- | --- | --- | --- | --- | --- |
| `backend/app/api/api_v1/endpoints/chat.py` | 对话 API 入口、用户校验、session 生成、调用 Agent | 前端 Chat 页 | `TelecomAgent`、`user_service`、`Complaint` | `/api/v1/chat` | 代码直接创建 Agent 并返回结构化响应 | 是对话主入口 |
| `backend/app/agent/agent.py` | Agent 主流程、意图路由、handler 分发、兜底 LLM、会话记忆 | chat endpoint | functions、tools、LLM、Redis | `TelecomAgent.chat()` | 代码中直接实现 domain routing | 系统核心 |
| `backend/app/agent/prompts/` | 兜底对话的系统提示词 | Agent fallback | LLM | `system_prompt.py` | `SYSTEM_PROMPT` 被 `agent.py` 引用 | 主要影响兜底回答 |
| `backend/app/agent/functions/` | telecom 场景规则与解释型逻辑 | Agent handlers | services、DB | package/usage/benefit/change/complaint/reminder | handler 直接调用这些函数 | 当前主业务执行层 |
| `backend/app/agent/tools/` | LangChain Tool 封装 | Agent 初始化 | services | `QueryUsageTool` 等 | `_init_tools()` 挂载工具 | 已挂载但未真正接入动态 tool calling |
| `backend/app/services/` | 业务查询和数据访问逻辑 | functions、部分 REST API | SQLAlchemy models | user/package/usage/benefit/... | 函数内部直接查库 | 核心真实数据层 |
| `backend/app/models/` | 业务实体模型定义 | services、migrations | MySQL | `User`、`Package`、`UserPackage` 等 | ORM 模型关系 | 语音/短信资源建模仍不完整 |
| `frontend/src/pages/Chat/` | 发送对话请求、展示响应、支持转人工 | 用户浏览器 | `/api/v1/chat` | `useChat.ts` | 发送 chat request 并展示结果 | 前端较薄，不是 Agent 核心 |

---

## 12. 开发者阅读指南

### 12.1 推荐阅读顺序

#### 1. Agent 入口

先看：

- `telecom-package-agent/backend/app/api/api_v1/endpoints/chat.py`

目的：

- 理解请求从哪里进入
- 理解 session 如何生成
- 理解 Agent 是如何被实例化的

#### 2. Agent 主流程

再看：

- `telecom-package-agent/backend/app/agent/agent.py`

目的：

- 看懂意图识别
- 看懂 domain 路由
- 看懂 fallback LLM

#### 3. Prompt 与 Memory

再看：

- `telecom-package-agent/backend/app/agent/prompts/system_prompt.py`
- `telecom-package-agent/backend/app/agent/memory/conversation_memory.py`

目的：

- 理解 Agent 的话术边界
- 理解多轮对话是如何保持上下文的

#### 4. Tool 实现

再看：

- `telecom-package-agent/backend/app/agent/tools/`

目的：

- 理解未来标准化 tool calling 会长什么样
- 理解当前有哪些工具能力已经封装

#### 5. telecom 业务函数

重点看：

- `package_functions.py`
- `usage_functions.py`
- `benefit_functions.py`
- `change_functions.py`
- `complaint_functions.py`
- `reminder_functions.py`

目的：

- 这是当前 Agent 真正“懂业务”的地方

#### 6. 服务层和模型层

最后看：

- `telecom-package-agent/backend/app/services/`
- `telecom-package-agent/backend/app/models/`

目的：

- 追到真实数据从哪里来
- 追到业务对象怎么建模

### 12.2 新开发者上手 checklist

- [ ] 阅读 `README.md`、`docs/agent-principles-knowledge-sharing.md`、`docs/agent-scenarios.md`
- [ ] 从 `backend/app/api/api_v1/endpoints/chat.py` 开始读主链路
- [ ] 跟到 `backend/app/agent/agent.py`，确认 domain 路由和 fallback 流程
- [ ] 阅读 `backend/app/agent/functions/usage_functions.py` 和 `package_functions.py`，先打通“套餐 + 用量”两条主业务链
- [ ] 阅读 `backend/app/services/user_package_service.py`，理解当前套餐是如何判定为 active 的
- [ ] 阅读 `backend/app/models/` 和 `migrations/versions/001_init.py`，确认业务对象和表结构
- [ ] 在本地准备 MySQL、Redis、LLM 配置，并执行 `alembic upgrade head`
- [ ] 先用 REST API 跑通用户、套餐、绑定关系，再测 `/api/v1/chat`
- [ ] 特别标记 `change_functions.py`、`billing_service.py`、`complaint_functions.py` 中的示例/占位逻辑

---

## 13. 系统优势与挑战

### 13.1 优势

- 业务主链路清晰，Agent 不是黑盒
- 高频场景由代码控制，稳定性比纯自由对话更好
- 数据查询链路明确，容易做审计和追踪
- Tool、functions、services 分层相对清楚，方便后续扩展

### 13.2 挑战

- Tool 层和主聊天流程尚未真正打通
- 套餐变更、账单退款、网络诊断部分仍偏示例
- telecom 资源模型还不够完整
- 缺少在线评估指标，如路由准确率、工具命中率、人工转接率

---

## 14. 建议的下一步演进

### P0

- 让高风险问题强制走工具或函数查询，不允许直接兜底生成
- 打通 `submit_change_request()` 与真实订阅变更落库
- 为账单、退款、投诉接入真实业务系统

### P1

- 将通用 LLM fallback 升级为真正的 tool calling 模式
- 建立路由回放集和线上可观测指标
- 给关键回答附带“数据来源”

### P2

- 引入长期用户画像和跨会话记忆
- 把 telecom 规则配置化
- 为多轮复杂办理引入更完整的 planner

---

## 15. 一页总结

如果你只记住一句话，请记住：

> 这个项目的核心不是“让 LLM 自己想”，而是“让 LLM 负责理解，让代码负责执行，让业务数据负责定真相”。

站在架构角度，它是一套：

- 以对话为入口
- 以 Agent 为编排层
- 以 telecom 业务函数和服务为执行层
- 以 MySQL/Redis 为事实来源

的工程化 Agent 系统。
