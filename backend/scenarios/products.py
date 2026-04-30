from a2ui.builder import SurfaceBuilder
from mock_data import LOAN_PRODUCTS


async def render():
    sb = SurfaceBuilder("loan_products")

    title = sb.text("可申请的贷款产品", variant="h1")

    cards = []
    for p in LOAN_PRODUCTS:
        name = sb.text(p["name"], variant="h2")
        rate = sb.text(f"年化利率 {p['rate']}%", variant="caption")
        amount = sb.text(f"额度 {p['min_amount']} - {p['max_amount']}", variant="body")
        term = sb.text(f"期限 {p['term']}", variant="body")
        btn = sb.button("立即申请", action_name=f"apply_product:{p['id']}", variant="primary")
        col = sb.column([name, rate, amount, term, btn])
        card = sb.card(col)
        cards.append(card)

    list_id = sb.list_(cards)
    root = sb.column([title, list_id])
    sb.set_root(root)

    for msg in sb.emit():
        yield msg
