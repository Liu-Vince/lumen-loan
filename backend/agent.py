import json
import os
from anthropic import AsyncAnthropic

from scenarios import products, apply, loans, repayment
from a2ui.builder import SurfaceBuilder

_client = AsyncAnthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
    base_url=os.environ.get("ANTHROPIC_BASE_URL") or None,
)
_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")

_INTENT_PROMPT = """\
你是银行贷款系统的意图分类器。根据用户消息，输出以下 JSON 之一（只输出 JSON，不要解释）：

{"intent":"list_products"}                          # 询问贷款产品
{"intent":"apply_loan","params":{"product_id":"consumer"}}  # 申请贷款（默认consumer）
{"intent":"query_loans"}                            # 查询借据/我的贷款
{"intent":"view_repayment","params":{"loan_no":"DJ20260301001"}}  # 查看还款计划
{"intent":"other"}                                  # 其他

示例：
用户："有什么贷款" -> {"intent":"list_products"}
用户："我想申请房屋抵押贷" -> {"intent":"apply_loan","params":{"product_id":"mortgage"}}
用户："查我的借据" -> {"intent":"query_loans"}
用户："你好" -> {"intent":"other"}
"""


async def classify_intent(message: str) -> dict:
    resp = await _client.messages.create(
        model=_MODEL,
        max_tokens=128,
        system=_INTENT_PROMPT,
        messages=[{"role": "user", "content": message}],
    )
    raw = next(
        (block.text for block in resp.content if hasattr(block, "text")),
        ""
    ).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"intent": "other"}


async def fallback_response(message: str):
    """Let Claude answer in natural language, wrapped in a Text component."""
    sb = SurfaceBuilder("chat_response")
    thinking_t = sb.text("正在思考中…", variant="body")
    sb.set_root(thinking_t)
    for msg in sb.emit():
        yield msg

    full = ""
    async with _client.messages.stream(
        model=_MODEL,
        max_tokens=512,
        system="你是见贷银行贷款助手，用中文简洁回答用户关于贷款的问题。",
        messages=[{"role": "user", "content": message}],
    ) as stream:
        async for chunk in stream.text_stream:
            full += chunk

    sb2 = SurfaceBuilder("chat_response")
    reply_t = sb2.text(full, variant="body")
    sb2.set_root(reply_t)
    for msg in sb2.emit():
        yield msg


async def run(message: str, session_id: str):
    intent_data = await classify_intent(message)
    intent = intent_data.get("intent", "other")
    params = intent_data.get("params", {})

    match intent:
        case "list_products":
            async for msg in products.render():
                yield msg
        case "apply_loan":
            async for msg in apply.render(product_id=params.get("product_id", "consumer")):
                yield msg
        case "query_loans":
            async for msg in loans.render():
                yield msg
        case "view_repayment":
            loan_no = params.get("loan_no", "DJ20260301001")
            async for msg in repayment.render(loan_no):
                yield msg
        case _:
            async for msg in fallback_response(message):
                yield msg


async def handle_action(action_name: str, context: dict):
    """Route button click actions to the right scenario."""
    if action_name.startswith("apply_product:"):
        product_id = action_name.split(":", 1)[1]
        async for msg in apply.render(product_id=product_id):
            yield msg

    elif action_name == "apply_step2":
        async for msg in apply.render_step2(context):
            yield msg

    elif action_name == "apply_step3":
        async for msg in apply.render_step3(context):
            yield msg

    elif action_name == "submit_application":
        async for msg in apply.render_result(context):
            yield msg

    elif action_name == "query_loans":
        async for msg in loans.render():
            yield msg

    elif action_name.startswith("view_repayment:"):
        loan_no = action_name.split(":", 1)[1]
        async for msg in repayment.render(loan_no):
            yield msg

    elif action_name.startswith("confirm_prepay:"):
        loan_no = action_name.split(":", 1)[1]
        amount = context.get("amount", "")
        sb = SurfaceBuilder("prepay_result")
        t = sb.text(f"借据 {loan_no} 提前还款 {amount} 元，申请已受理。", variant="h2")
        sb.set_root(t)
        for msg in sb.emit():
            yield msg
    else:
        pass
