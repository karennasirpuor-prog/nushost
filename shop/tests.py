from django.contrib.auth.models import User
from django.test import TestCase
from .models import Category, Product, Vendor, Order, OrderLine
from .marketplace_models import Wallet, WalletTransaction


class StoreAccessFlowTests(TestCase):
    def test_anonymous_home_and_products_are_public(self):
        self.assertRedirects(self.client.get("/"), "/products/")
        self.assertEqual(self.client.get("/products/").status_code, 200)

    def test_customer_login_page_is_not_manager_api(self):
        response = self.client.get("/login/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ورود به حساب")
        self.assertNotContains(response, "توکن مدیریت نامعتبر است")

    def test_manager_api_requires_token_but_does_not_block_storefront(self):
        api_response = self.client.get("/api/manager/dashboard/")
        self.assertEqual(api_response.status_code, 401)
        self.assertEqual(api_response.json().get("error"), "توکن مدیریت نامعتبر است.")
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/products/").status_code, 200)
        self.assertEqual(self.client.get("/login/").status_code, 200)

    def test_registration_still_requires_rules_for_checkout_not_browsing(self):
        response = self.client.post("/register/", {
            "full_name": "کاربر آزمایشی",
            "username": "arn_test",
            "password": "Arn-Test-Password-928!",
            "confirm_password": "Arn-Test-Password-928!",
        })
        self.assertRedirects(response, "/rules/")
        self.assertEqual(self.client.get("/products/").status_code, 200)
        self.assertRedirects(self.client.get("/checkout/"), "/rules/")
        response = self.client.post("/rules/", {"accept": "yes"})
        self.assertRedirects(response, "/products/")
        self.assertEqual(self.client.get("/checkout/").status_code, 200)

    def test_login_requires_rules_before_checkout(self):
        User.objects.create_user(username="customer", password="Arn-Test-Password-928!")
        self.client.post("/login/", {
            "username": "customer",
            "password": "Arn-Test-Password-928!",
        })
        self.assertRedirects(self.client.get("/checkout/"), "/rules/")

    def test_product_list_is_visible_without_login(self):
        category = Category.objects.create(title="دیجیتال", slug="digital")
        Product.objects.create(
            category=category, title="محصول آزمایشی",
            slug="sample-item", price=125000, stock=4,
        )
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "محصول آزمایشی")


class MarketplaceSettlementTests(TestCase):
    def test_seller_receives_net_after_five_percent_only_once(self):
        seller = User.objects.create_user(username="seller")
        vendor = Vendor.objects.create(
            user=seller, store_name="فروشگاه",
            phone="09120000000", approved=True,
        )
        category = Category.objects.create(title="کالا", slug="goods")
        product = Product.objects.create(
            category=category, vendor=vendor, title="کالا",
            slug="good", price=1000, stock=5,
        )
        buyer = User.objects.create_user(username="buyer")
        order = Order.objects.create(
            user=buyer, name="خریدار", mobile="09120000001",
            address="نشانی", total=1000,
        )
        OrderLine.objects.create(
            order=order, product=product, vendor=vendor,
            product_name=product.title, unit_price=1000, quantity=1,
        )
        from .marketplace_views import record_successful_sale
        record_successful_sale(order)
        record_successful_sale(order)
        wallet = Wallet.objects.get(user=seller)
        self.assertEqual(wallet.balance, 950)
        self.assertEqual(
            WalletTransaction.objects.filter(wallet=wallet, order=order, kind="sale").count(),
            1,
        )
        self.assertEqual(
            WalletTransaction.objects.filter(wallet=wallet, order=order, kind="commission").count(),
            1,
        )
