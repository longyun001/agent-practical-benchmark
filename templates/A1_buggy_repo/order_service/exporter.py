from utils import format_currency


def export_order_summary(order_id: str, total: float) -> str:
    return f"Order[{order_id}] Total: {format_currency(total)}"
