LOAN_PRODUCTS = [
    {
        "id": "consumer",
        "name": "个人消费贷",
        "rate": 4.35,
        "min_amount": "1万",
        "max_amount": "30万",
        "term": "12-36 个月",
    },
    {
        "id": "mortgage",
        "name": "房屋抵押贷",
        "rate": 3.85,
        "min_amount": "50万",
        "max_amount": "500万",
        "term": "1-30 年",
    },
    {
        "id": "business",
        "name": "经营贷",
        "rate": 4.10,
        "min_amount": "10万",
        "max_amount": "200万",
        "term": "1-5 年",
    },
]

MOCK_LOANS = [
    {
        "loan_no": "DJ20260301001",
        "product": "个人消费贷",
        "principal": 100000,
        "remaining": 65000,
        "next_date": "2026-05-15",
        "next_amount": 4583.33,
        "rate": 4.35,
    },
    {
        "loan_no": "DJ20251108002",
        "product": "房屋抵押贷",
        "principal": 1500000,
        "remaining": 1380000,
        "next_date": "2026-05-10",
        "next_amount": 8421.50,
        "rate": 3.85,
    },
]
