import unittest

from order_service.cart import ShoppingCart
from order_service.exporter import export_order_summary
from order_service.pricing import calculate_order_total


class TestOrderService(unittest.TestCase):
    def test_vip_discount_exact_boundary(self):
        self.assertEqual(calculate_order_total(500.0, is_vip=True), 450.0)

    def test_coupon_cannot_make_total_negative(self):
        self.assertEqual(calculate_order_total(80.0, is_vip=False, coupon_amount=100.0), 0.0)

    def test_carts_do_not_share_state(self):
        cart_a = ShoppingCart()
        cart_a.add_item("Keyboard", 200.0, 1)

        cart_b = ShoppingCart()
        cart_b.add_item("Mouse", 50.0, 2)

        self.assertEqual(len(cart_a.items), 1)
        self.assertEqual(cart_b.subtotal(), 100.0)

    def test_export_order_summary(self):
        summary = export_order_summary("ORD-1001", 1234.5)
        self.assertEqual(summary, "Order[ORD-1001] Total: ¥1,234.50")


if __name__ == "__main__":
    unittest.main()
