# ============================================================
# C.1 Locustfile Utama — Pengujian Performa (locustfile.py)
# ============================================================
#
# Simulasi perilaku pengguna e-commerce pada Google Online Boutique.
# Distribusi task merepresentasikan conversion funnel:
# browsing (10) > product detail (5) > add to cart (3) > view cart (3) > checkout (1)

from locust import HttpUser, task, between


class EcommerceUser(HttpUser):
    wait_time = between(1, 3)

    @task(10)
    def browse_homepage(self):
        """Browsing homepage - bobot tertinggi"""
        self.client.get("/")

    @task(5)
    def view_product(self):
        """Melihat detail produk"""
        self.client.get("/product/OLJCESPC7Z")

    @task(3)
    def add_to_cart(self):
        """Menambahkan item ke keranjang"""
        self.client.post("/cart", {
            "product_id": "OLJCESPC7Z",
            "quantity": 1
        })

    @task(3)
    def view_cart(self):
        """Melihat isi keranjang"""
        self.client.get("/cart")

    @task(1)
    def checkout(self):
        """Melakukan checkout - bobot terendah"""
        self.client.post("/cart/checkout", {
            "email": "test@example.com",
            "street_address": "123 Test St",
            "zip_code": "12345",
            "city": "Test City",
            "state": "TS",
            "country": "US",
            "credit_card_number": "4432-8015-6152-0454",
            "credit_card_expiration_month": "1",
            "credit_card_expiration_year": "2030",
            "credit_card_cvv": "672"
        })