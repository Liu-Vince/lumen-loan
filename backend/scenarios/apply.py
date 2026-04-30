import uuid
from a2ui.builder import SurfaceBuilder


async def render(product_id: str = "consumer"):
    """Step 1: Basic info form."""
    sb = SurfaceBuilder("apply_form")

    title = sb.text("贷款申请 — 第1步：基本信息", variant="h1")
    subtitle = sb.text("请填写您的基本信息", variant="body")

    name_f = sb.text_field("姓名", "/applicant/name")
    id_f = sb.text_field("身份证号", "/applicant/id_no")
    phone_f = sb.text_field("手机号", "/applicant/phone")
    amount_f = sb.text_field("申请额度（元）", "/applicant/amount", variant="number")
    term_f = sb.text_field("申请期限（月）", "/applicant/term", variant="number")

    next_btn = sb.button(
        "下一步",
        action_name="apply_step2",
        variant="primary",
        action_context={
            "product_id": product_id,
            "name": {"path": "/applicant/name"},
            "id_no": {"path": "/applicant/id_no"},
            "phone": {"path": "/applicant/phone"},
            "amount": {"path": "/applicant/amount"},
            "term": {"path": "/applicant/term"},
        },
    )

    form_col = sb.column([title, subtitle, name_f, id_f, phone_f, amount_f, term_f, next_btn])
    sb.set_root(form_col)
    sb.set_data({"applicant": {"name": "", "id_no": "", "phone": "", "amount": "", "term": ""}})

    for msg in sb.emit():
        yield msg


async def render_step2(context: dict):
    """Step 2: Income info form."""
    sb = SurfaceBuilder("apply_form")

    title = sb.text("贷款申请 — 第2步：收入情况", variant="h1")

    income_f = sb.text_field("月收入（元）", "/income/monthly", variant="number")
    company_f = sb.text_field("工作单位", "/income/company")
    position_f = sb.text_field("职位", "/income/position")
    years_f = sb.text_field("工作年限", "/income/years", variant="number")

    next_btn = sb.button(
        "下一步",
        action_name="apply_step3",
        variant="primary",
        action_context={
            **{k: v for k, v in context.items()},
            "monthly_income": {"path": "/income/monthly"},
            "company": {"path": "/income/company"},
            "position": {"path": "/income/position"},
            "years": {"path": "/income/years"},
        },
    )

    form_col = sb.column([title, income_f, company_f, position_f, years_f, next_btn])
    sb.set_root(form_col)
    sb.set_data({"income": {"monthly": "", "company": "", "position": "", "years": ""}})

    for msg in sb.emit():
        yield msg


async def render_step3(context: dict):
    """Step 3: Confirmation page."""
    sb = SurfaceBuilder("apply_form")

    title = sb.text("贷款申请 — 第3步：确认提交", variant="h1")

    name_val = str(context.get("name", ""))
    amount_val = str(context.get("amount", ""))
    term_val = str(context.get("term", ""))
    income_val = str(context.get("monthly_income", ""))

    info_name = sb.text(f"姓名：{name_val}", variant="body")
    info_amount = sb.text(f"申请额度：{amount_val} 元", variant="body")
    info_term = sb.text(f"申请期限：{term_val} 个月", variant="body")
    info_income = sb.text(f"月收入：{income_val} 元", variant="body")

    divider = sb.divider()
    agree_cb = sb.checkbox("我已阅读并同意《贷款申请协议》", "/agree")

    submit_btn = sb.button(
        "提交申请",
        action_name="submit_application",
        variant="primary",
        action_context={**{k: v for k, v in context.items()}, "agree": {"path": "/agree"}},
    )

    summary_col = sb.column([title, info_name, info_amount, info_term, info_income, divider, agree_cb, submit_btn])
    sb.set_root(summary_col)
    sb.set_data({"agree": False})

    for msg in sb.emit():
        yield msg


async def render_result(context: dict):
    """Application submitted — result card."""
    sb = SurfaceBuilder("apply_result")

    app_no = f"APP{uuid.uuid4().hex[:8].upper()}"

    title = sb.text("申请已提交", variant="h1")
    no_text = sb.text(f"申请编号：{app_no}", variant="h2")
    status = sb.text("预审状态：已受理，3 个工作日内审核", variant="body")
    tip = sb.text("审核结果将通过短信告知，请保持手机畅通。", variant="caption")
    query_btn = sb.button("查看我的借据", action_name="query_loans")

    result_col = sb.column([title, no_text, status, tip, query_btn])
    result_card = sb.card(result_col)
    sb.set_root(result_card)

    for msg in sb.emit():
        yield msg
