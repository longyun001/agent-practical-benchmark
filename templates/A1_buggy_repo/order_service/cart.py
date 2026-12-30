from typing import Dict, List


class ShoppingCart:
    def __init__(self, items: List[Dict[str, float]] = []):
        self.items = items

    def add_item(self, name: str, price: float, qty: int = 1) -> None:
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        self.items.append({"name": name, "price": price, "qty": qty})

    def subtotal(self) -> float:
        return round(sum(item["price"] * item["qty"] for item in self.items), 2)
