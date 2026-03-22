# 运营商套餐智能助手知识分享（侧重 Agent 原理）

## 1. 分享目标

- 让业务、产品、研发对项目的 **Agent 工作机制** 建立统一理解
- 说明当前架构为什么能支撑套餐客服主流程
- 明确当前能力边界与下一步演进方向

---

## 2. 项目业务定位与价值

该项目是一个面向运营商客服场景的端到端系统，覆盖：

- 套餐咨询与推荐
- 用量查询与预警
- 权益查询与领取
- 套餐变更
- 投诉处理与转人工
- 到期续费提醒

业务价值可归纳为三点：

- 降低重复问答与人工坐席压力
- 缩短用户办理路径（查询 -> 建议 -> 执行）
- 将散落在多个系统的规则固化为可复用的 Agent 能力

---

## 3. 整体架构：Routing-First 的混合式 Agent

与“纯工具调用型 Agent”不同，本项目采用的是 **Routing-First（先路由后执行）** 混合架构：

1. 先用 LLM 做全局意图识别（domain + intent）
2. 命中业务域时走确定性 handler（Python 函数 + 服务层）
3. 未命中时走通用 LLM 兜底对话（带系统提示 + 会话记忆）

```mermaid
flowchart LR
    A[用户消息] --> B[chat API]
    B --> C[TelecomAgent.chat]
    C --> D[_detect_global_intent]
    D --> E{domain}
    E -->|package/usage/benefit/change/complaint/reminder| F[领域处理函数]
    F --> G[函数层 + Service + DB/Redis]
    G --> H[结构化回复]
    E -->|other 或未命中| I[通用LLM兜底]
    I --> H
    H --> J[写入会话记忆]
    J --> K[返回响应+建议]
```

这个模式的核心权衡：

- 优点：稳定、可控、可解释，关键业务动作不依赖模型自由发挥
- 代价：扩展新场景需要继续维护路由与 handler，且兜底能力和工具能力有割裂

---

## 4. Agent 主链路拆解（按代码执行顺序）

### 4.1 入口层：`/api/v1/chat`

- 校验 `user_id` 是否存在
- 若未传 `session_id`，生成 `session_{user_id}_{timestamp}`
- 初始化 `TelecomAgent(user_id, session_id)`
- 调用 `agent.chat(message)`

### 4.2 统一意图识别：`_detect_global_intent`

- 通过 LLM 把一句话解析为：
  - `domain`: package / usage / benefit / change / complaint / reminder / other
  - `intent`: 包含 `type` 和槽位（如 `target_package`, `benefit_name`, `need_gb`）
- 温度设置为 `0.0`，优先稳定性
- 若 JSON 解析失败，降级为 `{"domain": "other", "intent": {}}`

### 4.3 领域执行：`handle_*` 系列

- `package`: 当前套餐、可选套餐、推荐
- `usage`: 实时用量、阈值预警、加油包推荐
- `benefit`: 待领权益、单领、一键领、过期补偿
- `change`: 变更资格、差价计算、提交申请、历史查询（当前占位）
- `complaint`: 投诉分类、网络诊断、扣费争议、建单、自动补偿
- `reminder`: 到期检查、续费优惠

若任一 handler 返回了文本，直接作为最终回复并跳过通用 LLM。

### 4.4 兜底执行：通用 LLM 对话

仅在未命中专用 handler 时触发：

- 组装 `SYSTEM_PROMPT + 历史消息 + 用户画像 + 当前问题`
- 调用 `ChatOpenAI.ainvoke(messages)` 生成回复
- 提取文本并返回

### 4.5 记忆与建议

- 每轮都会把 `human/ai` 消息写入 Redis 会话记忆
- 默认读取最近 10 条历史，Redis key 默认 TTL 为 1 小时
- 额外返回 `suggestions`，并用关键词判断 `need_human`

---

## 5. 关键“原理”说明（分享重点）

## 5.1 原理一：LLM 负责“识别”，函数负责“执行”

项目把生成式模型主要用在：

- 意图路由
- 投诉分类
- 兜底闲聊/解释

而将关键业务动作交给确定性函数（查库、算费、建单、发放）。  
这是典型的“LLM 做大脑，代码做手脚”的工程化落地。

## 5.2 原理二：高频路径确定化，长尾问题模型化

- 高频路径（套餐、用量、权益、投诉等）走显式分支
- 长尾/未知问题走通用 LLM

这样既保证核心流程稳定，又保留开放对话能力。

## 5.3 原理三：记忆只保留会话上下文，不做长期画像学习

当前记忆是基于 `session_id` 的 Redis 列表：

- 作用：多轮对话连贯
- 不做：跨会话长期偏好沉淀、策略学习

这让系统简单可控，但个性化深度有限。

## 5.4 原理四：数据与规则下沉到 Service/Function 层

Agent 层主要负责编排；业务规则和数据访问落在：

- `app/agent/functions/*`（场景规则）
- `app/services/*`（数据查询/变更）
- `app/models/*`（业务实体）

这意味着后续可以在不大改 Agent 的情况下迭代业务规则。

---

## 6. 典型场景走读（示例）

### 场景 A：用户问“我这个月用了多少流量？”

1. 路由到 `domain=usage`, `intent.type=query_usage`
2. 执行 `get_realtime_usage`
3. 读取用量与套餐配额，计算剩余和占比
4. 根据用户年龄段返回不同话术风格
5. 写入会话记忆并返回建议话术

### 场景 B：用户说“你们重复扣费，给我退钱”

1. 路由到 `domain=complaint`
2. `classify_complaint` 判断类型/情绪/紧急度
3. 若高紧急或愤怒，优先触发转人工话术
4. 否则走 `handle_billing_dispute`：
   - 命中异常：自动退款 + 补偿
   - 未命中异常：创建投诉工单

---

## 7. 当前能力边界与风险

## 7.1 已识别但未完整闭环

- `package.query_detail` / `package.compare` 已在意图层定义，但主处理链路未落地专用分支
- `change_history` 当前返回空列表（占位）

## 7.2 工具层与兜底层存在“未打通”

`TelecomAgent` 初始化了工具列表，但兜底对话分支没有 `bind_tools` 或 ReAct 调度，当前基本是“可挂载未实用”状态。

## 7.3 部分逻辑为示例/模拟实现

- 网络诊断含随机分支
- 语音/短信用量存在占位值
- 退款、变更、补偿流程有模拟成分

对外演示时应明确“示例能力”与“生产可用能力”的边界。

## 7.4 稳定性风险点

- 依赖模型严格输出 JSON；解析失败直接降级 `other`
- 意图误判会导致走错业务域
- 当前缺少路由准确率、工具命中率、人工转接率等在线评估指标

---

## 8. 演进建议（按优先级）

### P0（近期必须）

- 补齐 `query_detail` / `compare` 专用 handler
- 接入统一 JSON 输出约束与重试机制（结构校验 + 回退提示）
- 建立场景回归集（按 `docs/agent-scenarios.md` 案例ID自动回放）

### P1（稳定后提升）

- 打通兜底 LLM 与工具调用（真实 Tool Calling）
- 建立可观测性指标：domain 分布、意图准确率、转人工率、失败类型
- 将投诉与变更流程接入真实工单/计费系统

### P2（中期优化）

- 引入跨会话用户偏好记忆（合规前提下）
- 将规则函数逐步抽象为可配置策略
- 做 A/B 实验：路由策略、提示词策略、回复风格策略

---

## 9. 一页总结（可直接口播）

- 本项目不是“完全自由发挥”的 Agent，而是“**路由优先 + 规则执行 + LLM兜底**”的工程化架构。
- 核心原理是把高风险动作留给代码，把语义理解和长尾对话交给模型。
- 当前最关键的优化点是：**补齐未闭环意图、打通工具调用、建立评估与观测体系**。

---

## 10. 关键代码索引（用于分享时现场跳转）

- Chat 接口：`backend/app/api/api_v1/endpoints/chat.py`
- Agent 主流程：`backend/app/agent/agent.py`
- 系统提示词：`backend/app/agent/prompts/system_prompt.py`
- 记忆实现：`backend/app/agent/memory/conversation_memory.py`
- 业务函数：
  - `backend/app/agent/functions/package_functions.py`
  - `backend/app/agent/functions/usage_functions.py`
  - `backend/app/agent/functions/benefit_functions.py`
  - `backend/app/agent/functions/change_functions.py`
  - `backend/app/agent/functions/complaint_functions.py`
  - `backend/app/agent/functions/reminder_functions.py`
- 场景清单：`docs/agent-scenarios.md`
