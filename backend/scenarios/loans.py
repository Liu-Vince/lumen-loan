from a2ui.builder import SurfaceBuilder
from mock_data import MOCK_LOANS


async def render():
    sb = SurfaceBuilder("loan_list")

    title = sb.text("我的借据", variant="h1")

    cards = []
    for loan in MOCK_LOANS:
        loan_no_t = sb.text(f"借据号：{loan['loan_no']}", variant="h2")
        product_t = sb.text(f"产品：{loan['product']}", variant="body")
        principal_t = sb.text(f"借款本金：{loan['principal']:,.0f} 元", variant="body")
        remaining_t = sb.text(f"剩余本金：{loan['remaining']:,.0f} 元", variant="body")
        next_date_t = sb.text(f"下次还款日：{loan['next_date']}", variant="body")
        next_amt_t = sb.text(f"下次还款额：{loan['next_amount']:,.2f} 元", variant="body")
        detail_btn = sb.button(
            "查看详情",
            action_name=f"view_repayment:{loan['loan_no']}",
        )

        col = sb.column([loan_no_t, product_t, principal_t, remaining_t, next_date_t, next_amt_t, detail_btn])
        card = sb.card(col)
        cards.append(card)

    list_id = sb.list_(cards)
    root = sb.column([title, list_id])
    sb.set_root(root)

    for msg in sb.emit():
        yield msg
