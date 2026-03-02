# 运营商套餐智能助手

[切换到英文版](README.md)

这是一个端到端的运营商客服支持应用，包含：
- FastAPI 后端
- React + Vite 前端
- 基于大模型的智能助手（覆盖套餐、用量、权益、投诉、续费提醒等流程）

## 目录
- 项目概览
- 核心功能
- 图表
- 开源版 README
- 技术栈
- 项目结构
- 环境要求
- 配置说明
- 快速开始
- 常用命令
- API 分组
- Agent 场景
- 开发文档
- 故障排查

## 项目概览
本项目用于帮助运营商和开发者验证 AI 辅助客服流程，包括：
- 聊天咨询
- 手机号管理
- 套餐管理与绑定
- 权益领取
- 用量查询
- 投诉处理与升级

## 核心功能
- AI 聊天助手（意图路由）：
  - 套餐 / 用量 / 权益 / 变更 / 投诉 / 续费提醒
- 套餐管理：
  - 新增、更新、删除、分页查询、详情查询
- 手机号管理：
  - 新增、更新、删除、分页查询
- 用户套餐关系管理：
  - 按用户 ID 绑定/切换套餐
  - 按时间有效期识别当前套餐
  - 套餐历史分页查询
- 首页看板：
  - 当前套餐、用量汇总、权益汇总、用量趋势

## 图表

### 功能业务流程图（Mermaid）

```mermaid
flowchart TD
    OP[运营人员] --> U1[手机号管理]
    OP --> P1[套餐管理]
    U1 --> DBU[(用户表)]
    P1 --> DBP[(套餐表)]

    OP --> BIND[绑定手机号与套餐]
    BIND --> REL[(用户套餐关系表)]
    REL --> VALID{有效期判断<br/>start_date <= now < end_date}

    CUST[终端用户] --> CHAT[网页聊天入口]
    CHAT --> INTENT{意图路由}

    INTENT --> I1[套餐查询与推荐]
    INTENT --> I2[用量查询/预警/加油包]
    INTENT --> I3[权益查询与领取]
    INTENT --> I4[套餐变更]
    INTENT --> I5[投诉与转人工]
    INTENT --> I6[续费提醒]

    I1 --> DBP
    I1 --> REL
    I2 --> DBU
    I3 --> DBU
    I4 --> REL
    I5 --> DBC[(投诉工单表)]
    I6 --> REL

    CHAT --> RESP[结构化回复与建议]
```

### 系统架构流程图（Mermaid）

```mermaid
flowchart LR
    subgraph 客户端
        BROWSER[浏览器]
        FE[React + Vite 前端]
    end

    subgraph 接口层
        FASTAPI[FastAPI 应用]
        ROUTER[API 路由<br/>users/packages/benefits/usage/chat]
    end

    subgraph 智能体层
        CHATAPI[聊天接口]
        AGENT[TelecomAgent]
        ROUTE[全局意图路由]
        HANDLERS[领域处理器<br/>package/usage/benefit/change/complaint/reminder]
        TOOLS[LangChain 工具集]
    end

    subgraph 数据层
        MYSQL[(MySQL)]
        REDIS[(Redis)]
    end

    subgraph 模型层
        OPENAI[兼容 OpenAI 的大模型服务]
    end

    BROWSER --> FE
    FE --> FASTAPI
    FASTAPI --> ROUTER

    ROUTER --> MYSQL
    ROUTER --> CHATAPI
    CHATAPI --> AGENT
    AGENT --> ROUTE
    ROUTE --> HANDLERS
    AGENT --> TOOLS
    HANDLERS --> MYSQL
    TOOLS --> MYSQL
    AGENT <--> REDIS
    AGENT --> OPENAI

    FASTAPI --> FE
```

## 开源版 README
如果你需要面向外部开源场景的说明（包含业务和架构图），请查看：
- [README.opensource.md](README.opensource.md)

## 技术栈
- 后端：
  - Python、FastAPI、SQLAlchemy、Alembic、Redis、LangChain
- 前端：
  - React 18、TypeScript、Vite 5、Tailwind CSS、Ant Design、Axios
- 数据库：
  - MySQL

## 项目结构
```text
telecom-package-agent/
├── backend/
│   ├── app/
│   │   ├── api/               # REST 接口
│   │   ├── agent/             # 智能体、工具、提示词、意图处理器
│   │   ├── core/              # 配置
│   │   ├── models/            # SQLAlchemy 模型
│   │   ├── schemas/           # Pydantic 模型
│   │   └── services/          # 业务逻辑
│   ├── requirements.txt
│   ├── start                  # 后端进程管理脚本（推荐）
│   └── start.sh               # 兼容包装脚本 -> ./start
├── frontend/
│   ├── src/
│   └── package.json
├── migrations/                # Alembic 迁移
├── scripts/
│   ├── init_db.sql
│   └── test_llm_connectivity.py
└── docs/
    ├── backend-dev.md
    ├── frontend-dev.md
    └── agent-scenarios.md
```

## 环境要求
- Python 3.10+（推荐 3.11+）
- Node.js 18+
- Yarn 1.22+
- MySQL 5.7+ / 8.0+
- Redis 5.0+（推荐，用于聊天记忆/历史）

## 配置说明
在项目根目录（或 `backend/.env`）创建 `.env` 文件。

```env
# 后端
SQLALCHEMY_DATABASE_URI=mysql+pymysql://<user>:<password>@localhost:3306/telecom_package_agent?charset=utf8mb4
REDIS_URL=redis://localhost:6379/0
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-xxxx
# 可选（覆盖厂商默认地址）
# LLM_BASE_URL=https://your-openai-compatible-host/v1

# 可选后端元信息
APP_NAME=telecom-package-agent
API_V1_PREFIX=/api/v1

# 前端
VITE_API_BASE_URL=http://localhost:8005
```

说明：
- `LLM_PROVIDER` 支持的 OpenAI 兼容厂商：
  - `openai`、`deepseek`、`kimi`、`zhipu`、`bailian`、`volcengine`、`openrouter`、`groq`、`together`、`fireworks`
- API Key 解析优先级：
  - `LLM_API_KEY` -> 厂商专属 Key -> `OPENAI_API_KEY`
- Base URL 解析优先级：
  - `LLM_BASE_URL` -> `OPENAI_BASE_URL` -> 厂商默认地址
- 兼容性说明：
  - 旧变量 `OPENAI_API_KEY` / `OPENAI_BASE_URL` 仍可继续使用。

## 快速开始

### 1）初始化后端环境
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2）初始化数据库
在项目根目录执行：
```bash
mysql -u root -p < scripts/init_db.sql
PYTHONPATH=backend backend/.venv/bin/python -m alembic upgrade head
```

### 3）启动后端
```bash
cd backend
chmod +x start
./start start
```

后端默认地址：
- `http://localhost:8005`
- 健康检查：`http://localhost:8005/health`
- Swagger 文档：`http://localhost:8005/docs`

### 4）启动前端
在项目根目录执行：
```bash
cd frontend
yarn install
yarn dev
```

前端默认地址：
- `http://localhost:5173`

## 常用命令

### 后端进程管理
```bash
cd backend
./start start
./start status
./start restart
./start stop
```

### 前端命令
```bash
cd frontend
yarn dev
yarn build
yarn preview
```

### LLM 连通性测试
在项目根目录执行：
```bash
python3 scripts/test_llm_connectivity.py
python3 scripts/test_llm_connectivity.py --model deepseek-chat
```

## API 分组
主要 API 前缀：`/api/v1`

- 用户 / 手机号：
  - `/users`（分页列表 + CRUD）
- 套餐：
  - `/packages`（列表 + CRUD + 推荐 + 分页）
- 用户套餐关系：
  - `/users/{user_id}/packages/current`
  - `/users/{user_id}/packages/history`
  - `/users/{user_id}/packages/assign`
- 权益：
  - `/benefits/pending/{user_id}`
  - `/benefits/claim`
- 用量：
  - `/usage/current/{user_id}`
  - `/usage/history/{user_id}`
- 聊天：
  - `/chat`
  - `/chat/transfer-human`
  - `/chat/history/{session_id}`

## Agent 场景
完整场景矩阵和示例在：
- [docs/agent-scenarios.md](docs/agent-scenarios.md)

## 开发文档
- 后端开发：
  - [docs/backend-dev.md](docs/backend-dev.md)
- 前端开发：
  - [docs/frontend-dev.md](docs/frontend-dev.md)

## 故障排查
- 后端提示 `Address already in use`：
  - 执行 `./backend/start stop` 后重试
- 聊天接口调用失败：
  - 检查 `LLM_PROVIDER`、`LLM_MODEL`、`LLM_API_KEY`（或厂商专属 Key）和 `LLM_BASE_URL`
  - 执行 `python3 scripts/test_llm_connectivity.py`
- 前端无法连接后端：
  - 检查 `VITE_API_BASE_URL`（默认应为 `8005`）
  - 确认后端已启动
- Python 类型报错：
  - 确保后端虚拟环境使用 Python 3.10+
