# LumenLoan

一个基于 FastAPI 的后端服务，用于 AI 驱动的贷款申请界面。通过 Server-Sent Events (SSE) 提供实时流式响应，并通过专用端点处理结构化的 UI 操作。

## 技术栈

- **框架**: FastAPI + Starlette
- **运行时**: Uvicorn
- **包管理器**: uv
- **Python**: 3.13+

## 快速开始

### 安装依赖

```bash
cd backend
uv sync
```

### 启动服务

```bash
uv run uvicorn main:app --reload --port 8000
```

### API 端点

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/health` | 健康检查 |
| POST | `/api/chat` | 发送聊天消息，返回 SSE 流 |
| POST | `/api/action` | 触发 UI 操作，返回 SSE 流 |

### API 示例

**聊天端点：**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "我想申请贷款", "session_id": "demo"}'
```

**操作端点：**
```bash
curl -X POST http://localhost:8000/api/action \
  -H "Content-Type: application/json" \
  -d '{"name": "click", "context": {}}'
```

## 项目结构

```
backend/
├── main.py              # FastAPI 应用入口
├── agent.py             # 核心 Agent 逻辑（由 main 导入）
├── a2ui/
│   ├── __init__.py
│   └── builder.py       # A2UI 消息构建器
└── scenarios/
    ├── __init__.py
    ├── products.py      # 产品场景
    ├── apply.py         # 申请流程场景
    ├── loans.py         # 贷款管理场景
    └── repayment.py     # 还款场景
```

## 环境变量

将 `.env.example` 复制为 `.env` 并根据需要配置。

| 变量 | 描述 |
|------|------|
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 |