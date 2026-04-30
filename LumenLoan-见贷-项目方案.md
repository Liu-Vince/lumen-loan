# LumenLoan（见贷）— 银行贷款 A2UI Demo 项目方案

> **项目代号**：LumenLoan / 见贷
> **一句话描述**：基于 A2UI 协议的智慧银行贷款助手 Demo，让 AI Agent 用自然语言对话动态生成贷款申请、借据查询等可视化界面。
> **目标受众**：公司 AI 创新马拉松 Demo 演示
> **本文档用途**：直接喂给 Claude Code，让其按文档实现完整项目

---

## 一、项目目标

搭建一个银行贷款业务的演示程序，用 **A2UI 协议 v0.9** 作为 Agent 与前端通信的格式。

用户通过自然语言对话（"我想申请一笔贷款"、"查一下我的借据"），后端 Agent 动态生成结构化 UI（表单、卡片、列表），前端用预注册组件原生渲染——既安全（不执行任意代码）又表达力强（远超纯文本聊天）。

## 二、技术栈

| 层 | 选型 |
|---|---|
| 后端 Agent | Python 3.11 + FastAPI + SSE |
| LLM | Anthropic Claude API（`claude-sonnet-4-5`），用 `anthropic` SDK |
| 前端 | React 18 + Vite + TypeScript |
| A2UI 渲染器 | `@a2ui/react`（官方 React renderer）+ `@a2ui/web-lib` |
| 数据 | Mock 数据写在内存里，不接数据库 |
| 传输 | SSE（`text/event-stream`），消息体为 A2UI v0.9 JSONL |

## 三、业务场景（4 个核心功能）

### 场景 1：贷款产品咨询

**用户输入**："有什么贷款产品？" / "我想了解贷款"

**Agent 输出**：一个**卡片列表**，每张卡展示产品名、利率、额度范围、期限、"立即申请"按钮。

**Mock 产品数据**（写死 3 个）：

| 产品名 | 年化利率 | 额度范围 | 期限 |
|---|---|---|---|
| 个人消费贷 | 4.35% | 1-30 万 | 12-36 个月 |
| 房屋抵押贷 | 3.85% | 50-500 万 | 1-30 年 |
| 经营贷 | 4.10% | 10-200 万 | 1-5 年 |

### 场景 2：贷款申请

用户点击"立即申请" → Agent 生成**多步表单**：

- **第 1 步**：基本信息（姓名、身份证号、手机号、申请额度、期限）
- **第 2 步**：收入情况（月收入、单位、职位、工作年限）
- **第 3 步**：确认页（汇总展示 + 同意条款 Checkbox + 提交按钮）

提交后 Agent 返回一张**结果卡片**：申请编号（随机生成）、预审状态（"已受理，3 个工作日内审核"）、查询入口按钮。

### 场景 3：借据查询

**用户输入**："查我的借据" / "我有几笔贷款"

**Agent 输出**：**借据列表**（Mock 2-3 笔），每条包含借据号、产品名、本金、剩余本金、下次还款日、下次还款金额、"查看详情"按钮。

**Mock 借据数据**：

```python
[
  {"loan_no": "DJ20260301001", "product": "个人消费贷", "principal": 100000,
   "remaining": 65000, "next_date": "2026-05-15", "next_amount": 4583.33, "rate": 4.35},
  {"loan_no": "DJ20251108002", "product": "房屋抵押贷", "principal": 1500000,
   "remaining": 1380000, "next_date": "2026-05-10", "next_amount": 8421.50, "rate": 3.85}
]
```

### 场景 4：还款计划查看

点击借据"查看详情" → Agent 生成**还款计划列表**（用 List + Card 组合渲染未来 6 期），加一个"提前还款"按钮。点击"提前还款"出 **Modal 弹窗**，里面是金额输入 + 确认按钮。

---

## 四、A2UI 协议要点（必读，避免实现错）

### 4.1 消息类型（v0.9）

只有 4 种 server → client 消息，每条一行 JSON（JSONL）：

```json
{"version":"v0.9","createSurface":{"surfaceId":"loan_products","catalogId":"https://a2ui.org/specification/v0_9/basic_catalog.json"}}
{"version":"v0.9","updateComponents":{"surfaceId":"loan_products","components":[...]}}
{"version":"v0.9","updateDataModel":{"surfaceId":"loan_products","contents":[...]}}
{"version":"v0.9","deleteSurface":{"surfaceId":"loan_products"}}
```

### 4.2 组件采用邻接表（不是嵌套）

❌ **错误（嵌套）**：

```json
{"Card": {"child": {"Column": {"children": [{"Text":...}]}}}}
```

✅ **正确（扁平 + ID 引用）**：

```json
{"components": [
  {"id": "card_root", "component": {"Card": {"child": "col_1"}}},
  {"id": "col_1",     "component": {"Column": {"children": ["t1","t2"]}}},
  {"id": "t1",        "component": {"Text": {"text":{"literalString":"标题"}, "usageHint":"h2"}}},
  {"id": "t2",        "component": {"Text": {"text":{"literalString":"副标题"}}}}
]}
```

### 4.3 数据绑定用 JSON Pointer

组件取数据写 `{"path": "/applicant/name"}`，对应 dataModel 里：

```json
{"updateDataModel":{"surfaceId":"apply","contents":[
  {"key":"applicant","valueMap":[
    {"key":"name","valueString":"张三"},
    {"key":"amount","valueNumber":100000}
  ]}
]}}
```

### 4.4 用户事件回传

按钮 action：`{"Button":{"child":"btn_text","action":{"name":"submit_loan_application"}}}`

前端点击后 POST 到 `/api/action`，body：

```json
{
  "surfaceId":"apply_form",
  "action":"submit_loan_application",
  "context":{"data_model":{...当前画布数据...}}
}
```

### 4.5 标准组件清单（Basic Catalog，用这些就够）

`Text`（usageHint: h1/h2/h3/body/caption）、`Image`、`Icon`、`Button`（primary: bool）、`TextField`（label, textFieldType: shortText/number/date/obscured）、`CheckBox`、`DateTimeInput`、`Card`、`Row`、`Column`、`List`、`Divider`、`Modal`、`Tabs`

---

## 五、项目结构

```
lumen-loan/
├── README.md
├── backend/
│   ├── main.py                  # FastAPI 入口，SSE + action endpoint
│   ├── agent.py                 # Claude Agent 调用 + 意图分类
│   ├── a2ui/
│   │   ├── __init__.py
│   │   ├── builder.py           # A2UI 消息构造工具类（核心！）
│   │   ├── schema.py            # Pydantic 模型，校验输出
│   │   └── catalog.py           # 组件目录定义
│   ├── scenarios/
│   │   ├── __init__.py
│   │   ├── products.py          # 场景1：返回产品列表 A2UI
│   │   ├── apply.py             # 场景2：申请表单
│   │   ├── loans.py             # 场景3：借据列表
│   │   └── repayment.py         # 场景4：还款计划
│   ├── mock_data.py             # Mock 数据
│   ├── requirements.txt
│   └── .env.example             # ANTHROPIC_API_KEY=
└── frontend/
    ├── src/
    │   ├── App.tsx              # 主入口：聊天框 + A2UI 渲染区
    │   ├── components/
    │   │   ├── ChatInput.tsx
    │   │   ├── A2UIStage.tsx    # 用 @a2ui/react 渲染
    │   │   └── DevPanel.tsx     # 开发者模式：实时显示 JSONL 流（演示加分项）
    │   ├── hooks/
    │   │   └── useA2UIStream.ts # SSE 客户端，解析 JSONL
    │   ├── api.ts               # POST /api/chat, /api/action
    │   ├── styles.css
    │   └── main.tsx
    ├── package.json
    ├── vite.config.ts
    ├── tsconfig.json
    └── index.html
```

---

## 六、关键实现细节

### 6.1 后端 - SSE 端点

```python
# main.py
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="LumenLoan Backend")

class ChatRequest(BaseModel):
    message: str
    session_id: str

@app.post("/api/chat")
async def chat(req: ChatRequest):
    async def stream():
        async for a2ui_msg in agent.run(req.message, req.session_id):
            yield f"data: {a2ui_msg}\n\n"
    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"}
    )

@app.post("/api/action")
async def action(req: ActionRequest):
    # 处理用户点击事件，可能触发新一轮 A2UI 流
    ...
```

### 6.2 后端 - Agent 决策逻辑（核心架构原则）

> **重要：这是 Demo，不要让 LLM 裸生成 A2UI JSON**——LLM 容易出格式错。
> 采用"**LLM 选场景 + 代码模板生成 UI**"的混合模式：

```python
# agent.py
async def run(user_message, session_id):
    # 1. 让 Claude 判断意图，输出 JSON: {"intent":"query_loans","params":{...}}
    intent = await classify_intent(user_message)

    # 2. 根据 intent 路由到对应场景，由代码（不是 LLM）生成 A2UI 消息
    match intent["intent"]:
        case "list_products":
            async for msg in scenarios.products.render(): yield msg
        case "apply_loan":
            async for msg in scenarios.apply.render(intent["params"]): yield msg
        case "query_loans":
            async for msg in scenarios.loans.render(session_id): yield msg
        case "view_repayment":
            async for msg in scenarios.repayment.render(intent["params"]["loan_no"]): yield msg
        case _:
            # 兜底：让 Claude 用自然语言回答，包成 Text 组件
            async for msg in fallback_text_response(user_message): yield msg
```

**这种模式的好处**：
- UI 100% 合规、可预测
- LLM 只做意图识别和文本兜底，错了也不会让前端崩
- Demo 演示稳定，不会因模型抽风翻车

### 6.3 后端 - A2UI Builder 工具类（重点写好这个）

```python
# a2ui/builder.py
import json
import uuid
from typing import Any

class SurfaceBuilder:
    def __init__(self, surface_id: str):
        self.surface_id = surface_id
        self.components = []
        self.data_model = {}
        self.root_id = None

    def text(self, content: str, hint: str = "body", id: str = None) -> str:
        cid = id or f"t_{uuid.uuid4().hex[:8]}"
        self.components.append({
            "id": cid,
            "component": {"Text": {
                "text": {"literalString": content},
                "usageHint": hint
            }}
        })
        return cid

    def button(self, label: str, action: str, primary: bool = False, id: str = None) -> str:
        cid = id or f"btn_{uuid.uuid4().hex[:8]}"
        label_id = self.text(label)
        self.components.append({
            "id": cid,
            "component": {"Button": {
                "child": label_id,
                "action": {"name": action},
                "primary": primary
            }}
        })
        return cid

    def text_field(self, label: str, path: str, field_type: str = "shortText", id: str = None) -> str:
        cid = id or f"tf_{uuid.uuid4().hex[:8]}"
        self.components.append({
            "id": cid,
            "component": {"TextField": {
                "label": label,
                "text": {"path": path},
                "textFieldType": field_type
            }}
        })
        return cid

    def card(self, child_id: str, id: str = None) -> str:
        cid = id or f"card_{uuid.uuid4().hex[:8]}"
        self.components.append({"id": cid, "component": {"Card": {"child": child_id}}})
        return cid

    def column(self, children: list[str], id: str = None) -> str:
        cid = id or f"col_{uuid.uuid4().hex[:8]}"
        self.components.append({"id": cid, "component": {"Column": {"children": children}}})
        return cid

    def row(self, children: list[str], id: str = None) -> str:
        cid = id or f"row_{uuid.uuid4().hex[:8]}"
        self.components.append({"id": cid, "component": {"Row": {"children": children}}})
        return cid

    def list_(self, children: list[str], id: str = None) -> str:
        cid = id or f"list_{uuid.uuid4().hex[:8]}"
        self.components.append({
            "id": cid,
            "component": {"List": {"children": children, "direction": "vertical"}}
        })
        return cid

    def checkbox(self, label: str, path: str, id: str = None) -> str:
        cid = id or f"cb_{uuid.uuid4().hex[:8]}"
        self.components.append({
            "id": cid,
            "component": {"CheckBox": {"label": label, "value": {"path": path}}}
        })
        return cid

    def modal(self, entry_id: str, content_id: str, id: str = None) -> str:
        cid = id or f"modal_{uuid.uuid4().hex[:8]}"
        self.components.append({
            "id": cid,
            "component": {"Modal": {
                "entryPointChild": entry_id,
                "contentChild": content_id
            }}
        })
        return cid

    def set_root(self, root_id: str):
        self.root_id = root_id

    def set_data(self, data: dict):
        self.data_model = data

    def emit(self) -> list[str]:
        """生成 A2UI v0.9 JSONL 消息流"""
        msgs = []
        # 1. createSurface
        msgs.append(json.dumps({
            "version": "v0.9",
            "createSurface": {
                "surfaceId": self.surface_id,
                "catalogId": "https://a2ui.org/specification/v0_9/basic_catalog.json",
                "root": self.root_id
            }
        }, ensure_ascii=False))
        # 2. updateComponents
        msgs.append(json.dumps({
            "version": "v0.9",
            "updateComponents": {
                "surfaceId": self.surface_id,
                "components": self.components
            }
        }, ensure_ascii=False))
        # 3. updateDataModel（如有）
        if self.data_model:
            msgs.append(json.dumps({
                "version": "v0.9",
                "updateDataModel": {
                    "surfaceId": self.surface_id,
                    "contents": self._dict_to_a2ui_data(self.data_model)
                }
            }, ensure_ascii=False))
        return msgs

    def _dict_to_a2ui_data(self, d: dict) -> list:
        """把 Python dict 转成 A2UI 的 valueMap 格式"""
        result = []
        for k, v in d.items():
            entry = {"key": k}
            if isinstance(v, str):
                entry["valueString"] = v
            elif isinstance(v, bool):
                entry["valueBoolean"] = v
            elif isinstance(v, (int, float)):
                entry["valueNumber"] = v
            elif isinstance(v, dict):
                entry["valueMap"] = self._dict_to_a2ui_data(v)
            elif isinstance(v, list):
                # 简化处理：列表元素若是 dict 则递归
                entry["valueList"] = [
                    {"valueMap": self._dict_to_a2ui_data(item)} if isinstance(item, dict)
                    else {"valueString": str(item)}
                    for item in v
                ]
            result.append(entry)
        return result
```

### 6.4 后端 - 场景示例（产品列表）

```python
# scenarios/products.py
from a2ui.builder import SurfaceBuilder
from mock_data import LOAN_PRODUCTS

async def render():
    sb = SurfaceBuilder("loan_products")

    title = sb.text("可申请的贷款产品", hint="h1")

    cards = []
    for p in LOAN_PRODUCTS:
        name   = sb.text(p["name"], hint="h2")
        rate   = sb.text(f"年化利率 {p['rate']}%", hint="caption")
        amount = sb.text(f"额度 {p['min_amount']}-{p['max_amount']} 元", hint="body")
        term   = sb.text(f"期限 {p['term']}", hint="body")
        btn    = sb.button("立即申请", action=f"apply_product:{p['id']}", primary=True)
        col    = sb.column([name, rate, amount, term, btn])
        card   = sb.card(col)
        cards.append(card)

    list_id = sb.list_(cards)
    root    = sb.column([title, list_id])
    sb.set_root(root)

    for msg in sb.emit():
        yield msg
```

### 6.5 前端 - SSE 接收

```typescript
// hooks/useA2UIStream.ts
import { useState, useCallback } from 'react';
import { MessageProcessor } from '@a2ui/web-lib/v0_9';

export function useA2UIStream() {
  const [processor] = useState(() => new MessageProcessor());
  const [surfaces, setSurfaces] = useState<Record<string, any>>({});
  const [rawMessages, setRawMessages] = useState<string[]>([]); // 给 DevPanel 用

  const sendMessage = useCallback(async (text: string) => {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({message: text, session_id: 'demo'})
    });

    const reader = res.body!.getReader();
    const decoder = new TextDecoder();
    let buf = '';

    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      buf += decoder.decode(value, {stream: true});

      const lines = buf.split('\n\n');
      buf = lines.pop() || '';
      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const json = line.slice(6);
        setRawMessages(prev => [...prev, json]);
        const msg = JSON.parse(json);
        processor.process(msg);
        setSurfaces({...processor.surfaces});
      }
    }
  }, [processor]);

  return { surfaces, rawMessages, sendMessage };
}
```

### 6.6 前端 - 主界面

```tsx
// App.tsx
import { useState } from 'react';
import { A2UIRenderer } from '@a2ui/react';
import { useA2UIStream } from './hooks/useA2UIStream';
import { DevPanel } from './components/DevPanel';

export default function App() {
  const { surfaces, rawMessages, sendMessage } = useA2UIStream();
  const [input, setInput] = useState('');
  const [showDev, setShowDev] = useState(true);

  const handleAction = async (action: string, context: any) => {
    await fetch('/api/action', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({action, context})
    });
  };

  return (
    <div className="app">
      <header>
        <h1>🏦 见贷 LumenLoan</h1>
        <span className="subtitle">智慧银行贷款助手 · A2UI Demo</span>
        <button onClick={() => setShowDev(!showDev)}>
          {showDev ? '隐藏' : '显示'} 开发者面板
        </button>
      </header>

      <main className={showDev ? 'with-dev' : ''}>
        <section className="stage">
          {Object.entries(surfaces).map(([id, surface]) => (
            <A2UIRenderer key={id} surface={surface} onAction={handleAction} />
          ))}
        </section>

        {showDev && <DevPanel messages={rawMessages} />}
      </main>

      <footer>
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && sendMessage(input) && setInput('')}
          placeholder="试试：'有什么贷款产品'、'查我的借据'、'我想申请贷款'"
        />
        <button onClick={() => { sendMessage(input); setInput(''); }}>发送</button>
      </footer>
    </div>
  );
}
```

---

## 七、运行方式

```bash
# 后端
cd backend
pip install -r requirements.txt
cp .env.example .env  # 填入 ANTHROPIC_API_KEY
uvicorn main:app --reload --port 8000

# 前端（另一个终端）
cd frontend
npm install
npm run dev  # http://localhost:5173
```

`backend/requirements.txt`：

```
fastapi==0.115.0
uvicorn[standard]==0.32.0
anthropic>=0.40.0
pydantic>=2.0
python-dotenv
```

`frontend/package.json` 关键依赖：

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@a2ui/react": "latest",
    "@a2ui/web-lib": "latest"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.0.0",
    "typescript": "^5.0.0",
    "vite": "^5.0.0"
  }
}
```

`vite.config.ts` 加代理：

```typescript
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': 'http://localhost:8000' }
  }
});
```

---

## 八、验收标准

- [ ] 输入"有什么贷款产品" → 渲染出 3 张产品卡片，含"立即申请"按钮
- [ ] 点击某产品的"立即申请" → 渲染多步申请表单，能填写、能提交
- [ ] 提交后渲染结果卡片（带申请编号）
- [ ] 输入"查我的借据" → 渲染 2 笔借据列表
- [ ] 点击借据"查看详情" → 渲染还款计划表 + 提前还款按钮
- [ ] 点击"提前还款" → 弹出 Modal 输入框
- [ ] 整个交互过程后端日志能看到完整的 A2UI JSONL 流
- [ ] 前端"开发者面板"能实时显示后端推过来的 JSONL（演示加分项）
- [ ] 前端不直接执行任何 Agent 生成的代码，只渲染白名单组件

---

## 九、不需要做的（明确划清范围）

- ❌ 真实身份认证、登录注册（Mock 一个固定用户即可）
- ❌ 数据库（内存存储）
- ❌ 真实风控、审批逻辑
- ❌ 短信/人脸核身（核身环节可后续接入）
- ❌ 部署、Docker（本地跑就行）
- ❌ 单元测试覆盖率（关键 builder 写 1-2 个 smoke test 即可）

---

## 十、扩展点（如果还有时间）

1. **场景 5**：远程视频核身（用 A2UI 渲染分步骤指引 UI + 嵌入视频组件）
2. **多模型对比**：把 LLM 换成 Gemini / GPT，同一个 prompt 看哪个意图分类更稳
3. **国企风样式**：用 CSS variables 定制 A2UI 渲染主题，调成银行红/蓝主色
4. **录屏脚本**：写一个 `demo.sh`，自动按顺序发送场景 1-4 的消息，方便录视频

---

## 十一、给 Claude Code 的执行指令

请根据上述文档实现这个 Demo。要求：

1. **先搭骨架**：后端 FastAPI + 一个 SSE 端点跑通 hello world；前端 React + 一个能显示标题的页面
2. **再写 Builder**：把 `a2ui/builder.py` 写完，并写 1-2 个 smoke test（构造一个简单 surface，断言输出 JSON 合法、组件 ID 唯一）
3. **逐场景实现**：按场景 1 → 2 → 3 → 4 顺序实现，每个场景跑通后再做下一个，不要一次性堆完
4. **最后接 Claude API**：意图分类用 `claude-sonnet-4-5`，prompt 简洁清晰，要求输出严格 JSON
5. 每完成一个里程碑就告诉我跑起来的方式，让我手动验证后再继续

**踩坑提醒**：

- A2UI 现在是 v0.9，`@a2ui/react` 和 `@a2ui/web-lib` 这两个 npm 包还在频繁迭代。如果实现时遇到 API 对不上的情况，**优先去查 https://a2ui.org/ 和 https://github.com/google/A2UI 最新代码，不要靠记忆瞎猜参数名**。
- v0.9 消息名和 v0.8 不一样（`createSurface` vs `beginRendering` 等），网上很多教程还是 v0.8 的，注意分辨。
- `MessageProcessor` 的导入路径以实际 npm 包为准，文档中的 `@a2ui/web-lib/v0_9` 仅供参考。
- 如果 `@a2ui/react` 包尚未稳定发布，可以先用 `@a2ui/lit` 或社区包 `@a2ui-sdk/react` 替代，自行评估。

开始吧，期待看到一个能演示的 LumenLoan！🚀
