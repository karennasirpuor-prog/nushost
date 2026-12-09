from django.contrib.auth.models import User
from django.test import TestCase
from .models import Category, Product

class StoreAccessFlowTests(TestCase):
    def test_anonymous_home_starts_at_registration(self):
        response = self.client.get("/")
        self.assertRedirects(response, "/register/")

    def test_registration_requires_rules_before_products(self):
        response = self.client.post("/register/", {
            "full_name": "کاربر آزمایشی",
            "username": "arn_test",
            "password": "Arn-Test-Password-928!",
            "confirm_password": "Arn-Test-Password-928!",
        })
        self.assertRedirects(response, "/rules/")
        response = self.client.get("/products/")
        self.assertRedirects(response, "/rules/")
        response = self.client.post("/rules/", {"accept": "yes"})
        self.assertRedirects(response, "/products/")
        self.assertEqual(self.client.get("/products/").status_code, 200)

    def test_login_requires_rules_again(self):
        User.objects.create_user(username="customer", password="Arn-Test-Password-928!")
        self.client.post("/login/", {"username": "customer", "password": "Arn-Test-Password-928!"})
        self.assertRedirects(self.client.get("/products/"), "/rules/")

    def test_product_list_is_visible_after_accepting_rules(self):
        user = User.objects.create_user(username="customer2", password="Arn-Test-Password-928!")
        self.client.force_login(user)
        session = self.client.session
        session["arn_rules_accepted"] = True
        session.save()
        category = Category.objects.create(title="دیجیتال", slug="digital")
        Product.objects.create(category=category, title="محصول آزمایشی", slug="sample-item", price=125000, stock=4)
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "محصول آزمایشی")

    def test_manager_api_does_not_shadow_storefront(self):
        response = self.client.get("/products/")
        self.assertNotEqual(response.status_code, 401)
