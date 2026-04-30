from a2ui.builder import SurfaceBuilder
from mock_data import MOCK_LOANS
from datetime import date, timedelta


def _gen_schedule(loan: dict, n: int = 6) -> list[dict]:
    monthly_rate = loan["rate"] / 100 / 12
    remaining = float(loan["remaining"])
    result = []
    base = date.fromisoformat(loan["next_date"])
    for i in range(n):
        interest = remaining * monthly_rate
        principal_payment = loan["next_amount"] - interest
        result.append({
            "period": i + 1,
            "date": (base.replace(day=1) + timedelta(days=32 * i)).replace(day=base.day).isoformat(),
            "amount": round(loan["next_amount"], 2),
            "principal": round(principal_payment, 2),
            "interest": round(interest, 2),
            "remaining": round(remaining - principal_payment, 2),
        })
        remaining -= principal_payment
    return result


async def render(loan_no: str):
    loan = next((l for l in MOCK_LOANS if l["loan_no"] == loan_no), None)
    if loan is None:
        sb = SurfaceBuilder("repayment_plan")
        msg_t = sb.text(f"未找到借据 {loan_no}", variant="body")
        sb.set_root(msg_t)
        for msg in sb.emit():
            yield msg
        return

    sb = SurfaceBuilder("repayment_plan")

    title = sb.text(f"还款计划 — {loan['product']} ({loan_no})", variant="h1")
    schedule = _gen_schedule(loan)

    period_cards = []
    for row in schedule:
        period_t = sb.text(f"第 {row['period']} 期 · {row['date']}", variant="h3")
        amount_t = sb.text(f"还款额：{row['amount']:,.2f} 元", variant="body")
        principal_t = sb.text(f"本金：{row['principal']:,.2f} | 利息：{row['interest']:,.2f}", variant="caption")
        remaining_t = sb.text(f"剩余本金：{row['remaining']:,.2f} 元", variant="caption")
        col = sb.column([period_t, amount_t, principal_t, remaining_t])
        card = sb.card(col)
        period_cards.append(card)

    plan_list = sb.list_(period_cards)

    # Prepayment modal
    prepay_btn_trigger = sb.button("提前还款", action_name="open_prepay", variant="primary")
    amount_field = sb.text_field("提前还款金额（元）", "/prepay/amount", variant="number")
    confirm_btn = sb.button(
        "确认提前还款",
        action_name=f"confirm_prepay:{loan_no}",
        variant="primary",
        action_context={"loan_no": loan_no, "amount": {"path": "/prepay/amount"}},
    )
    modal_col = sb.column([amount_field, confirm_btn])
    modal_id = sb.modal(prepay_btn_trigger, modal_col)

    root = sb.column([title, plan_list, modal_id])
    sb.set_root(root)
    sb.set_data({"prepay": {"amount": ""}})

    for msg in sb.emit():
        yield msg
